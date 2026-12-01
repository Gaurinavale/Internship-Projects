
import os
import uuid
import re
from docx import Document


def replace_text_in_paragraph(paragraph, old_text, new_text):
    """Replace text in a paragraph, including text split across runs."""

    paragraph_text = paragraph.text

    if old_text not in paragraph_text:
        return False

    updated_text = paragraph_text.replace(old_text, new_text)

    if paragraph.runs:
        paragraph.runs[0].text = updated_text

        for run in paragraph.runs[1:]:
            run.text = ""
    else:
        paragraph.add_run(updated_text)

    return True


def replace_text_in_document(document, old_text, new_text):
    """Replace text in paragraphs and tables."""

    replaced = False

    # Check normal paragraphs
    for paragraph in document.paragraphs:
        if replace_text_in_paragraph(paragraph, old_text, new_text):
            replaced = True

    # Check tables
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    if replace_text_in_paragraph(
                        paragraph, old_text, new_text
                    ):
                        replaced = True

    return replaced


def edit_word_file(file_path, instruction):
    """Edit a Word document based on the user's instruction."""

    if not os.path.exists(file_path):
        raise FileNotFoundError("Word document not found.")

    document = Document(file_path)

    # DEBUG: Print document text in terminal
    print("\n========== DOCUMENT TEXT ==========")

    for paragraph in document.paragraphs:
        print(repr(paragraph.text))

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    print(repr(paragraph.text))

    print("===================================\n")

    instruction_lower = instruction.lower().strip()

    # 1. Replace existing text
    replace_match = re.match(
        r"^replace\s+(.+?)\s+with\s+(.+)$",
        instruction,
        re.IGNORECASE
    )

    if replace_match:

        old_text = replace_match.group(1).strip().strip('"').strip("'")
        new_text = replace_match.group(2).strip().strip('"').strip("'")

        replaced = replace_text_in_document(
            document,
            old_text,
            new_text
        )

        if not replaced:
            raise ValueError(
                f"Text '{old_text}' was not found in the document. "
                "Check the DOCUMENT TEXT printed in the terminal."
            )

    # 2. Change heading
    elif instruction_lower.startswith("change heading to "):

        new_heading = re.sub(
            r"^change heading to\s+",
            "",
            instruction,
            flags=re.IGNORECASE
        ).strip().strip('"').strip("'")

        if not new_heading:
            raise ValueError("Please provide the new heading.")

        heading = None

        for paragraph in document.paragraphs:
            if paragraph.style.name.startswith("Heading"):
                heading = paragraph
                break

        if heading is None:
            for paragraph in document.paragraphs:
                if paragraph.text.strip():
                    heading = paragraph
                    break

        if heading is None:
            heading = document.add_paragraph()

        heading.text = new_heading
        heading.style = "Heading 1"

    # 3. Add a paragraph
    elif instruction_lower.startswith("add paragraph:"):

        paragraph_text = re.sub(
            r"^add paragraph:\s*",
            "",
            instruction,
            flags=re.IGNORECASE
        ).strip()

        if not paragraph_text:
            raise ValueError("Please provide paragraph text.")

        document.add_paragraph(paragraph_text)

    # 4. Add a bold headline
    elif re.match(
        r"^(write|add|insert|create)\s+(the\s+)?(headline|heading|title)",
        instruction_lower
    ) and "bold" in instruction_lower:

        parts = re.split(
            r"\b(headline|heading|title)\b",
            instruction,
            maxsplit=1,
            flags=re.IGNORECASE
        )

        if len(parts) < 3:
            raise ValueError("Please provide the heading text.")

        headline_text = re.sub(
            r"\s+in\s+bold\s*$",
            "",
            parts[2].strip(),
            flags=re.IGNORECASE
        ).strip().strip('"').strip("'")

        if not headline_text:
            raise ValueError("Please provide the heading text.")

        heading = document.add_paragraph()
        run = heading.add_run(headline_text)
        run.bold = True

    else:
        raise ValueError(
            "Unsupported instruction. Try: "
            "'Replace old text with new text', "
            "'Change heading to New Heading', "
            "'Add paragraph: Your text', or "
            "'Write the headline Your Text in bold'."
        )

    # 5. Save edited document
    output_filename = f"edited_{uuid.uuid4().hex}.docx"

    output_path = os.path.join(
        os.path.dirname(file_path),
        output_filename
    )

    document.save(output_path)

    print("Edited document saved:", output_path)

    return output_path

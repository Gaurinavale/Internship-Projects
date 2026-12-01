
import os
import re
import uuid
from pptx import Presentation


def replace_text(presentation, old_text, new_text):
    replaced = False

    for slide in presentation.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                for paragraph in shape.text_frame.paragraphs:
                    if old_text in paragraph.text:
                        paragraph.text = paragraph.text.replace(
                            old_text, new_text
                        )
                        replaced = True

            if shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        if old_text in cell.text:
                            cell.text = cell.text.replace(
                                old_text, new_text
                            )
                            replaced = True

    return replaced


def edit_powerpoint_file(file_path, instruction):

    if not os.path.exists(file_path):
        raise FileNotFoundError("PowerPoint file not found.")

    presentation = Presentation(file_path)
    text = instruction.strip()
    lower_text = text.lower()

    # Replace text
    match = re.match(
        r"^replace\s+(.+?)\s+with\s+(.+)$",
        text,
        re.IGNORECASE
    )

    if match:
        old_text = match.group(1).strip().strip('"').strip("'")
        new_text = match.group(2).strip().strip('"').strip("'")

        if not replace_text(presentation, old_text, new_text):
            raise ValueError(
                f"Text '{old_text}' was not found in the presentation."
            )

    # Add a new slide
    elif lower_text.startswith("add slide:"):

        content = text.split(":", 1)[1].strip()

        if not content:
            raise ValueError("Please provide slide content.")

        parts = content.split("|", 1)
        title = parts[0].strip()
        body = parts[1].strip() if len(parts) > 1 else ""

        layout = presentation.slide_layouts[1]
        slide = presentation.slides.add_slide(layout)

        slide.shapes.title.text = title

        if slide.placeholders and len(slide.placeholders) > 1:
            slide.placeholders[1].text = body

    # Add text to an existing slide
    elif lower_text.startswith("add text to slide"):

        match = re.match(
            r"^add text to slide\s+(\d+)\s*:\s*(.+)$",
            text,
            re.IGNORECASE
        )

        if not match:
            raise ValueError(
                "Use: Add text to slide 1: Your text"
            )

        slide_number = int(match.group(1))
        new_text = match.group(2).strip()

        if slide_number < 1 or slide_number > len(presentation.slides):
            raise ValueError("Invalid slide number.")

        slide = presentation.slides[slide_number - 1]

        textbox = slide.shapes.add_textbox(
            500000, 500000, 7000000, 500000
        )

        textbox.text_frame.text = new_text

    else:
        raise ValueError(
            "Supported commands:\n"
            "1. Replace old text with new text\n"
            "2. Add slide: Title | Slide content\n"
            "3. Add text to slide 1: Your text"
        )

    output_filename = f"edited_{uuid.uuid4().hex}.pptx"

    output_path = os.path.join(
        os.path.dirname(file_path),
        output_filename
    )

    presentation.save(output_path)

    return output_path

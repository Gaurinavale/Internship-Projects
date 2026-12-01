
import os
import uuid
import shutil

from openpyxl import load_workbook


OUTPUT_DIR = "generated_documents"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def edit_excel_file(file_path: str, instruction: str):

    workbook = load_workbook(file_path)

    sheet = workbook.active

    instruction_lower = instruction.lower()

    # Change worksheet title
    if "sheet name" in instruction_lower or "rename sheet" in instruction_lower:

        new_name = instruction.split("to")[-1].strip().strip('"')

        sheet.title = new_name

    # Change cell value
    elif "change cell" in instruction_lower:

        parts = instruction_lower.split("to")

        cell_reference = parts[0].split()[-1].upper()
        new_value = instruction.split("to", 1)[1].strip()

        sheet[cell_reference] = new_value

    # Add a new row
    elif "add" in instruction_lower and "row" in instruction_lower:

        values = instruction.split(":", 1)[-1].split(",")

        sheet.append([value.strip() for value in values])

    else:
        raise ValueError(
            "Instruction not supported yet. Try: "
            "'change cell A1 to Sales Report' or "
            "'add row: Product A, 100, 5000'."
        )

    filename = str(uuid.uuid4()) + ".xlsx"

    output_path = os.path.join(OUTPUT_DIR, filename)

    workbook.save(output_path)

    return output_path

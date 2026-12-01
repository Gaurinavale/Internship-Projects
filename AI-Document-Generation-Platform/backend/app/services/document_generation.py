
import os
import uuid

from docx import Document
from openpyxl import Workbook
from pptx import Presentation

OUTPUT_DIR = "generated_documents"

os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_docx(content: str):

    document = Document()

    document.add_heading("AI Generated Document", 0)

    for paragraph in content.split("\n"):
        if paragraph.strip():
            document.add_paragraph(paragraph)

    filename = str(uuid.uuid4()) + ".docx"

    file_path = os.path.join(OUTPUT_DIR, filename)

    document.save(file_path)

    return file_path


def generate_xlsx(content: str):

    workbook = Workbook()

    sheet = workbook.active
    sheet.title = "Generated Data"

    for row_index, line in enumerate(content.split("\n"), start=1):

        values = line.split(",")

        for column_index, value in enumerate(values, start=1):
            sheet.cell(
                row=row_index,
                column=column_index,
                value=value.strip()
            )

    filename = str(uuid.uuid4()) + ".xlsx"

    file_path = os.path.join(OUTPUT_DIR, filename)

    workbook.save(file_path)

    return file_path


def generate_pptx(content: str):

    presentation = Presentation()

    for line in content.split("\n"):

        if line.strip():

            slide = presentation.slides.add_slide(
                presentation.slide_layouts[1]
            )

            slide.shapes.title.text = "AI Generated Content"

            slide.placeholders[1].text = line

    filename = str(uuid.uuid4()) + ".pptx"

    file_path = os.path.join(OUTPUT_DIR, filename)

    presentation.save(file_path)

    return file_path

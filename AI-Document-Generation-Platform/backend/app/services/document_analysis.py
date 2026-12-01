
from docx.oxml.ns import qn
from docx import Document
from PIL import Image
from io import BytesIO


def analyze_docx(file_path: str):

    document = Document(file_path)

    # --------------------------------------------------
    # 1. EXTRACT IMAGE INFORMATION
    # --------------------------------------------------

    images = []

    for paragraph_index, paragraph in enumerate(document.paragraphs):

        for run in paragraph.runs:

            drawing_elements = run._element.findall(
                ".//" + qn("w:drawing")
            )

            for drawing in drawing_elements:

                blips = drawing.findall(".//" + qn("a:blip"))

                for blip in blips:

                    relationship_id = blip.get(qn("r:embed"))

                    if relationship_id:

                        image_part = document.part.related_parts[relationship_id]
                        image_data = image_part.blob
                        image = Image.open(BytesIO(image_data))

                        extent = drawing.find(".//" + qn("wp:extent"))

                        width = None
                        height = None

                        if extent is not None:
                            width = int(extent.get("cx")) / 914400
                            height = int(extent.get("cy")) / 914400

                        inline = drawing.find(".//" + qn("wp:inline"))
                        anchor = drawing.find(".//" + qn("wp:anchor"))

                        position_type = None
                        horizontal_position = None
                        vertical_position = None

                        if inline is not None:
                            position_type = "inline"

                        elif anchor is not None:
                            position_type = "floating"

                            position_h = anchor.find(
                                ".//" + qn("wp:positionH")
                            )

                            position_v = anchor.find(
                                ".//" + qn("wp:positionV")
                            )

                            if position_h is not None:
                                offset = position_h.find(qn("wp:posOffset"))

                                if offset is not None:
                                    horizontal_position = int(offset.text) / 914400

                            if position_v is not None:
                                offset = position_v.find(qn("wp:posOffset"))

                                if offset is not None:
                                    vertical_position = int(offset.text) / 914400

                        images.append({
                            "image_name": str(image_part.partname),
                            "content_type": image_part.content_type,
                            "width_pixels": image.width,
                            "height_pixels": image.height,
                            "width_inches": width,
                            "height_inches": height,
                            "position_type": position_type,
                            "horizontal_position_inches": horizontal_position,
                            "vertical_position_inches": vertical_position,
                            "paragraph_index": paragraph_index,
                            "format": image.format,
                            "size_bytes": len(image_data)
                        })

    # --------------------------------------------------
    # 2. EXTRACT PAGE LAYOUT
    # --------------------------------------------------

    sections = []

    for section in document.sections:

        sections.append({
            "page_width": section.page_width.inches,
            "page_height": section.page_height.inches,
            "orientation": str(section.orientation),
            "top_margin": section.top_margin.inches,
            "bottom_margin": section.bottom_margin.inches,
            "left_margin": section.left_margin.inches,
            "right_margin": section.right_margin.inches,
            "start_type": str(section.start_type)
        })

    # --------------------------------------------------
    # 3. EXTRACT HEADERS AND FOOTERS
    # --------------------------------------------------

    headers_footers = []

    for section_index, section in enumerate(document.sections):

        headers_footers.append({
            "section_index": section_index,
            "header": [p.text for p in section.header.paragraphs],
            "footer": [p.text for p in section.footer.paragraphs],
            "different_first_page_header_footer": section.different_first_page_header_footer
        })

    # --------------------------------------------------
    # 4. EXTRACT PARAGRAPH AND FONT FORMATTING
    # --------------------------------------------------

    paragraphs = []

    for paragraph_index, paragraph in enumerate(document.paragraphs):

        if paragraph.text.strip():

            runs = []

            for run in paragraph.runs:

                # Direct font formatting
                font_name = run.font.name
                font_size = run.font.size.pt if run.font.size else None
                bold = run.bold
                italic = run.italic
                underline = run.underline

                # Inherited paragraph-style formatting
                style_font = paragraph.style.font

                if font_name is None:
                    font_name = style_font.name

                if font_size is None and style_font.size:
                    font_size = style_font.size.pt

                if bold is None:
                    bold = style_font.bold

                if italic is None:
                    italic = style_font.italic

                if underline is None:
                    underline = style_font.underline

                # Font color
                font_color = None

                if run.font.color and run.font.color.rgb:
                    font_color = str(run.font.color.rgb)

                elif style_font.color and style_font.color.rgb:
                    font_color = str(style_font.color.rgb)

                # Store run formatting
                runs.append({
                    "text": run.text,
                    "font_name": font_name,
                    "font_size": font_size,
                    "bold": bold,
                    "italic": italic,
                    "underline": underline,
                    "font_color": font_color,
                    "highlight": str(run.font.highlight_color)
                    if run.font.highlight_color else None
                })

            # Identify heading level
            heading_level = None

            if paragraph.style.name.startswith("Heading "):

                try:
                    heading_level = int(
                        paragraph.style.name.replace("Heading ", "")
                    )
                except ValueError:
                    heading_level = None

            # Paragraph formatting
            paragraphs.append({
                "paragraph_index": paragraph_index,
                "text": paragraph.text,
                "style": paragraph.style.name,
                "heading_level": heading_level,
                "alignment": str(paragraph.alignment),
                "left_indent": paragraph.paragraph_format.left_indent.inches
                if paragraph.paragraph_format.left_indent else None,
                "right_indent": paragraph.paragraph_format.right_indent.inches
                if paragraph.paragraph_format.right_indent else None,
                "space_before": paragraph.paragraph_format.space_before.pt
                if paragraph.paragraph_format.space_before else None,
                "space_after": paragraph.paragraph_format.space_after.pt
                if paragraph.paragraph_format.space_after else None,
                "line_spacing": paragraph.paragraph_format.line_spacing,
                "runs": runs
            })

    # --------------------------------------------------
    # 5. EXTRACT PAGE BREAKS AND SECTION BREAKS
    # --------------------------------------------------

    page_breaks = []
    section_breaks = []

    for paragraph_index, paragraph in enumerate(document.paragraphs):

        # Find explicit page breaks
        for run in paragraph.runs:

            breaks = run._element.findall(".//" + qn("w:br"))

            for page_break in breaks:

                if page_break.get(qn("w:type")) == "page":

                    page_breaks.append({
                        "paragraph_index": paragraph_index,
                        "break_type": "page"
                    })

            # Find page breaks inserted by Word during layout
            rendered_breaks = run._element.findall(
                ".//" + qn("w:lastRenderedPageBreak")
            )

            for rendered_break in rendered_breaks:

                page_breaks.append({
                    "paragraph_index": paragraph_index,
                    "break_type": "rendered_page_break"
                })

        # Find section breaks
        paragraph_properties = paragraph._p.pPr

        if paragraph_properties is not None:

            section_properties = paragraph_properties.find(
                qn("w:sectPr")
            )

            if section_properties is not None:

                section_breaks.append({
                    "paragraph_index": paragraph_index,
                    "break_type": "section"
                })

    # --------------------------------------------------
    # 6. EXTRACT TABLE INFORMATION AND FORMATTING
    # --------------------------------------------------

    tables = []

    for table_index, table in enumerate(document.tables):

        table_data = []

        for row_index, row in enumerate(table.rows):

            row_data = []

            for cell_index, cell in enumerate(row.cells):

                # Extract cell background color
                shading = cell._tc.find(
                    ".//" + qn("w:shd")
                )

                background_color = None

                if shading is not None:
                    background_color = shading.get(qn("w:fill"))

                # Extract cell borders
                borders = {}

                tc_pr = cell._tc.tcPr

                if tc_pr is not None:

                    borders_element = tc_pr.find(qn("w:tcBorders"))

                    if borders_element is not None:

                        for border in borders_element:

                            borders[border.tag.split("}")[-1]] = {
                                "style": border.get(qn("w:val")),
                                "color": border.get(qn("w:color")),
                                "size": border.get(qn("w:sz"))
                            }

                row_data.append({
                    "cell_index": cell_index,
                    "text": cell.text,
                    "background_color": background_color,
                    "vertical_alignment": str(cell.vertical_alignment),
                    "borders": borders,
                    "paragraphs": [
                        {
                            "text": p.text,
                            "style": p.style.name,
                            "alignment": str(p.alignment)
                        }
                        for p in cell.paragraphs
                    ]
                })

            table_data.append({
                "row_index": row_index,
                "cells": row_data
            })

        tables.append({
            "table_index": table_index,
            "table_style": table.style.name if table.style else None,
            "rows": len(table.rows),
            "columns": len(table.columns),
            "data": table_data
        })

    # --------------------------------------------------
    # 7. RETURN COMPLETE DOCUMENT ANALYSIS
    # --------------------------------------------------

    return {
        "sections": sections,
        "headers_footers": headers_footers,
        "images": images,
        "paragraphs": paragraphs,
        "page_breaks": page_breaks,
        "section_breaks": section_breaks,
        "tables": tables
    }


# --------------------------------------------------
# 8. TEST DOCUMENT ANALYSIS
# --------------------------------------------------

if __name__ == "__main__":

    file_path = "uploads/91a20d2f-ac47-4a5f-936b-43cf94218dfb.docx"

    result = analyze_docx(file_path)

    print("\nDOCUMENT PAGE LAYOUT:")
    print(result["sections"])

    print("\nDOCUMENT HEADERS AND FOOTERS:")
    print(result["headers_footers"])

    print("\nDOCUMENT IMAGES:")
    print(result["images"])

    print("\nDOCUMENT PARAGRAPH AND FONT FORMATTING:")

    for paragraph in result["paragraphs"]:
        print(paragraph)

    print("\nDOCUMENT PAGE BREAKS:")
    print(result["page_breaks"])

    print("\nDOCUMENT SECTION BREAKS:")
    print(result["section_breaks"])

    print("\nDOCUMENT TABLES:")
    print(result["tables"])

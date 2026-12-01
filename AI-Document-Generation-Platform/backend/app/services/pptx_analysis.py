
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.dml import MSO_FILL


# --------------------------------------------------
# 1. EXTRACT COLOR
# --------------------------------------------------

def get_color(color_object):

    try:
        if color_object.type is not None:

            if color_object.rgb:
                return str(color_object.rgb)

            if color_object.theme_color:
                return str(color_object.theme_color)

    except (AttributeError, TypeError, ValueError):
        pass

    return None


# --------------------------------------------------
# 2. EXTRACT FILL COLOR
# --------------------------------------------------

def get_fill_color(fill):

    try:
        if fill.type == MSO_FILL.SOLID:
            return get_color(fill.fore_color)

    except (AttributeError, TypeError, ValueError):
        pass

    return None


# --------------------------------------------------
# 3. EXTRACT SHAPE BORDER
# --------------------------------------------------

def get_shape_border(shape):

    try:
        line = shape.line

        return {
            "color": get_color(line.color),
            "width": line.width.pt if line.width else None,
            "style": str(line.dash_style) if line.dash_style else None
        }

    except (AttributeError, TypeError, ValueError):
        return None


# --------------------------------------------------
# 4. ANALYZE SLIDE MASTERS AND LAYOUTS
# --------------------------------------------------

def analyze_slide_masters(presentation):

    masters = []

    for master_index, master in enumerate(presentation.slide_masters):

        master_data = {
            "master_index": master_index,
            "name": master.name,
            "layouts": [],
            "shapes": []
        }

        for layout in master.slide_layouts:

            layout_data = {
                "layout_name": layout.name,
                "placeholders": []
            }

            for placeholder in layout.placeholders:

                layout_data["placeholders"].append({
                    "name": placeholder.name,
                    "placeholder_type": str(
                        placeholder.placeholder_format.type
                    ),
                    "left": placeholder.left.inches,
                    "top": placeholder.top.inches,
                    "width": placeholder.width.inches,
                    "height": placeholder.height.inches
                })

            master_data["layouts"].append(layout_data)

        for shape in master.shapes:

            master_data["shapes"].append({
                "name": shape.name,
                "shape_type": str(shape.shape_type),
                "left": shape.left.inches,
                "top": shape.top.inches,
                "width": shape.width.inches,
                "height": shape.height.inches,
                "text": shape.text if shape.has_text_frame else None
            })

        masters.append(master_data)

    return masters


# --------------------------------------------------
# 5. ANALYZE PRESENTATION THEME
# --------------------------------------------------

def analyze_theme(presentation):

    themes = []

    for master in presentation.slide_masters:

        theme_data = {
            "master_name": master.name,
            "theme_available": False,
            "theme_xml_available": False
        }

        try:
            theme_part = next(
                (
                    part for part in master.part.package.iter_parts()
                    if "theme" in str(part.content_type).lower()
                ),
                None
            )

            if theme_part is not None:
                theme_data["theme_available"] = True
                theme_data["theme_xml_available"] = True

        except (AttributeError, TypeError, ValueError):
            pass

        themes.append(theme_data)

    return themes


# --------------------------------------------------
# 6. MAIN POWERPOINT ANALYSIS
# --------------------------------------------------

def analyze_pptx(file_path: str):

    presentation = Presentation(file_path)

    slide_width = presentation.slide_width.inches
    slide_height = presentation.slide_height.inches

    slides = []

    # Analyze slide masters and theme
    slide_masters = analyze_slide_masters(presentation)
    themes = analyze_theme(presentation)

    # Loop through slides
    for slide_index, slide in enumerate(presentation.slides):

        slide_data = {
            "slide_number": slide_index + 1,
            "layout_name": slide.slide_layout.name,
            "title": None,
            "background_color": None,
            "shapes": [],
            "tables": [],
            "images": []
        }

        # Slide title
        if slide.shapes.title is not None:
            slide_data["title"] = slide.shapes.title.text

        # Background color
        try:
            slide_data["background_color"] = get_fill_color(
                slide.background.fill
            )
        except (AttributeError, TypeError, ValueError):
            pass

        # Analyze every shape
        for shape_index, shape in enumerate(slide.shapes):

            shape_data = {
                "shape_index": shape_index,
                "shape_name": shape.name,
                "shape_type": str(shape.shape_type),
                "left": shape.left.inches,
                "top": shape.top.inches,
                "width": shape.width.inches,
                "height": shape.height.inches,
                "rotation": shape.rotation,
                "fill_color": None,
                "border": get_shape_border(shape),
                "text": None,
                "paragraphs": []
            }

            # Shape fill
            try:
                if shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
                    shape_data["fill_color"] = get_fill_color(shape.fill)
            except (AttributeError, TypeError, ValueError):
                pass

            # Text and font formatting
            if shape.has_text_frame:

                shape_data["text"] = shape.text

                for paragraph in shape.text_frame.paragraphs:

                    paragraph_data = {
                        "text": paragraph.text,
                        "level": paragraph.level,
                        "alignment": str(paragraph.alignment),
                        "runs": []
                    }

                    for run in paragraph.runs:

                        font = run.font

                        paragraph_data["runs"].append({
                            "text": run.text,
                            "font_name": font.name,
                            "font_size": font.size.pt
                            if font.size else None,
                            "bold": font.bold,
                            "italic": font.italic,
                            "underline": font.underline,
                            "font_color": get_color(font.color)
                        })

                    shape_data["paragraphs"].append(paragraph_data)

            # Image analysis
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:

                image = shape.image

                slide_data["images"].append({
                    "shape_name": shape.name,
                    "image_name": image.filename,
                    "content_type": image.content_type,
                    "width_pixels": image.size[0],
                    "height_pixels": image.size[1],
                    "width_inches": shape.width.inches,
                    "height_inches": shape.height.inches,
                    "left": shape.left.inches,
                    "top": shape.top.inches,
                    "size_bytes": len(image.blob)
                })

            # Table analysis
            if shape.has_table:

                table = shape.table

                table_data = {
                    "rows": len(table.rows),
                    "columns": len(table.columns),
                    "cells": []
                }

                for row_index, row in enumerate(table.rows):

                    row_data = []

                    for cell_index, cell in enumerate(row.cells):

                        cell_data = {
                            "row": row_index,
                            "column": cell_index,
                            "text": cell.text,
                            "background_color": get_fill_color(cell.fill),
                            "paragraphs": []
                        }

                        for paragraph in cell.text_frame.paragraphs:

                            paragraph_data = {
                                "text": paragraph.text,
                                "runs": []
                            }

                            for run in paragraph.runs:

                                font = run.font

                                paragraph_data["runs"].append({
                                    "text": run.text,
                                    "font_name": font.name,
                                    "font_size": font.size.pt
                                    if font.size else None,
                                    "bold": font.bold,
                                    "italic": font.italic,
                                    "font_color": get_color(font.color)
                                })

                            cell_data["paragraphs"].append(paragraph_data)

                        row_data.append(cell_data)

                    table_data["cells"].append(row_data)

                slide_data["tables"].append(table_data)

            slide_data["shapes"].append(shape_data)

        slides.append(slide_data)

    # Final result
    return {
        "slide_width": slide_width,
        "slide_height": slide_height,
        "total_slides": len(presentation.slides),
        "slide_masters": slide_masters,
        "themes": themes,
        "slides": slides
    }


# --------------------------------------------------
# 7. TEST POWERPOINT ANALYSIS
# --------------------------------------------------

if __name__ == "__main__":

    file_path = "uploads/sample.pptx"

    result = analyze_pptx(file_path)

    print("\nPRESENTATION INFORMATION:")
    print({
        "slide_width": result["slide_width"],
        "slide_height": result["slide_height"],
        "total_slides": result["total_slides"]
    })

    print("\nSLIDE MASTERS:")
    print(result["slide_masters"])

    print("\nTHEMES:")
    print(result["themes"])

    for slide in result["slides"]:

        print("\nSLIDE INFORMATION:")
        print({
            "slide_number": slide["slide_number"],
            "title": slide["title"],
            "layout_name": slide["layout_name"],
            "background_color": slide["background_color"]
        })

        print("\nSHAPES:")
        print(slide["shapes"])

        print("\nIMAGES:")
        print(slide["images"])

        print("\nTABLES:")
        print(slide["tables"])

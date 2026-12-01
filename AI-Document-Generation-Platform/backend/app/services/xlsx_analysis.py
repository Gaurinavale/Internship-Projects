
from openpyxl import load_workbook


# --------------------------------------------------
# 1. EXTRACT COLOR
# --------------------------------------------------

def get_color(color):

    if color is None:
        return None

    try:
        if color.type == "rgb":
            return color.rgb

        elif color.type == "theme":
            return {
                "type": "theme",
                "theme": color.theme,
                "tint": color.tint
            }

        elif color.type == "indexed":
            return {
                "type": "indexed",
                "indexed": color.indexed
            }

    except (AttributeError, TypeError, ValueError):
        pass

    return None


# --------------------------------------------------
# 2. EXTRACT BORDER
# --------------------------------------------------

def get_border(border):

    result = {}

    for side_name in ["left", "right", "top", "bottom"]:

        side = getattr(border, side_name)

        result[side_name] = {
            "style": side.style,
            "color": get_color(side.color)
        }

    return result


# --------------------------------------------------
# 3. EXTRACT IMAGE INFORMATION
# --------------------------------------------------

def analyze_images(sheet):

    images = []

    for image in sheet._images:

        try:
            images.append({
                "format": image.format,
                "width": image.width,
                "height": image.height,
                "anchor": str(image.anchor._from.col + 1) +
                          ":" + str(image.anchor._from.row + 1)
                if hasattr(image.anchor, "_from") else None
            })

        except (AttributeError, TypeError, ValueError):
            images.append({
                "format": None,
                "width": image.width,
                "height": image.height,
                "anchor": None
            })

    return images


# --------------------------------------------------
# 4. EXTRACT CHART INFORMATION
# --------------------------------------------------

def analyze_charts(sheet):

    charts = []

    for chart in sheet._charts:

        charts.append({
            "chart_type": chart.__class__.__name__,
            "title": str(chart.title) if chart.title else None,
            "width": chart.width,
            "height": chart.height,
            "style": chart.style,
            "anchor": str(chart.anchor._from.col + 1) +
                      ":" + str(chart.anchor._from.row + 1)
            if hasattr(chart.anchor, "_from") else None
        })

    return charts


# --------------------------------------------------
# 5. EXTRACT PRINT AND PAGE SETTINGS
# --------------------------------------------------

def analyze_page_settings(sheet):

    return {
        "orientation": sheet.page_setup.orientation,
        "paper_size": sheet.page_setup.paperSize,
        "fit_to_width": sheet.page_setup.fitToWidth,
        "fit_to_height": sheet.page_setup.fitToHeight,
        "scale": sheet.page_setup.scale,
        "print_area": str(sheet.print_area),
        "print_title_rows": sheet.print_title_rows,
        "print_title_columns": sheet.print_title_cols,
        "page_margins": {
            "left": sheet.page_margins.left,
            "right": sheet.page_margins.right,
            "top": sheet.page_margins.top,
            "bottom": sheet.page_margins.bottom,
            "header": sheet.page_margins.header,
            "footer": sheet.page_margins.footer
        }
    }


# --------------------------------------------------
# 6. EXTRACT CONDITIONAL FORMATTING
# --------------------------------------------------

def analyze_conditional_formatting(sheet):

    formatting = []

    for conditional_range in sheet.conditional_formatting:

        formatting.append({
            "range": str(conditional_range),
            "rules": [
                {
                    "type": rule.type,
                    "operator": rule.operator,
                    "formula": rule.formula
                }
                for rule in sheet.conditional_formatting[conditional_range]
            ]
        })

    return formatting


# --------------------------------------------------
# 7. EXTRACT CELL INFORMATION
# --------------------------------------------------

def analyze_cells(sheet):

    cells = []

    for row in sheet.iter_rows():

        for cell in row:

            if cell.value is None and not cell.has_style:
                continue

            cell_data = {
                "cell": cell.coordinate,
                "value": cell.value,
                "data_type": cell.data_type,

                "font": {
                    "name": cell.font.name,
                    "size": cell.font.sz,
                    "bold": cell.font.bold,
                    "italic": cell.font.italic,
                    "underline": cell.font.underline,
                    "color": get_color(cell.font.color)
                },

                "fill": {
                    "fill_type": cell.fill.fill_type,
                    "background_color": get_color(
                        cell.fill.fgColor
                    ),
                    "foreground_color": get_color(
                        cell.fill.fgColor
                    )
                },

                "border": get_border(cell.border),

                "alignment": {
                    "horizontal": cell.alignment.horizontal,
                    "vertical": cell.alignment.vertical,
                    "wrap_text": cell.alignment.wrap_text,
                    "text_rotation": cell.alignment.text_rotation,
                    "shrink_to_fit": cell.alignment.shrink_to_fit,
                    "indent": cell.alignment.indent
                },

                "number_format": cell.number_format,

                "protection": {
                    "locked": cell.protection.locked,
                    "hidden": cell.protection.hidden
                },

                "hyperlink": cell.hyperlink.target
                if cell.hyperlink else None,

                "comment": cell.comment.text
                if cell.comment else None
            }

            cells.append(cell_data)

    return cells


# --------------------------------------------------
# 8. MAIN EXCEL ANALYSIS FUNCTION
# --------------------------------------------------

def analyze_xlsx(file_path: str):

    workbook = load_workbook(
        file_path,
        data_only=False
    )

    worksheets = []

    for sheet in workbook.worksheets:

        sheet_data = {
            "sheet_name": sheet.title,
            "sheet_state": sheet.sheet_state,
            "max_rows": sheet.max_row,
            "max_columns": sheet.max_column,

            "merged_cells": [
                str(cell_range)
                for cell_range in sheet.merged_cells.ranges
            ],

            "freeze_panes": str(sheet.freeze_panes)
            if sheet.freeze_panes else None,

            "column_widths": {},
            "row_heights": {},

            "cells": [],

            "images": [],
            "charts": [],

            "page_settings": {},

            "conditional_formatting": []
        }

        # Column widths
        for column, dimension in sheet.column_dimensions.items():

            sheet_data["column_widths"][column] = {
                "width": dimension.width,
                "hidden": dimension.hidden,
                "best_fit": dimension.bestFit
            }

        # Row heights
        for row, dimension in sheet.row_dimensions.items():

            sheet_data["row_heights"][row] = {
                "height": dimension.height,
                "hidden": dimension.hidden
            }

        # Cells
        sheet_data["cells"] = analyze_cells(sheet)

        # Images
        sheet_data["images"] = analyze_images(sheet)

        # Charts
        sheet_data["charts"] = analyze_charts(sheet)

        # Page settings
        sheet_data["page_settings"] = analyze_page_settings(sheet)

        # Conditional formatting
        sheet_data["conditional_formatting"] = (
            analyze_conditional_formatting(sheet)
        )

        worksheets.append(sheet_data)

    result = {
        "workbook_name": file_path,
        "total_worksheets": len(workbook.worksheets),
        "worksheet_names": workbook.sheetnames,
        "worksheets": worksheets
    }

    workbook.close()

    return result


# --------------------------------------------------
# 9. TEST EXCEL ANALYSIS
# --------------------------------------------------

if __name__ == "__main__":

    file_path = "uploads/sample.xlsx"

    result = analyze_xlsx(file_path)

    print("\nWORKBOOK INFORMATION:")

    print({
        "workbook_name": result["workbook_name"],
        "total_worksheets": result["total_worksheets"],
        "worksheet_names": result["worksheet_names"]
    })

    for sheet in result["worksheets"]:

        print("\nWORKSHEET INFORMATION:")

        print({
            "sheet_name": sheet["sheet_name"],
            "sheet_state": sheet["sheet_state"],
            "max_rows": sheet["max_rows"],
            "max_columns": sheet["max_columns"],
            "merged_cells": sheet["merged_cells"],
            "freeze_panes": sheet["freeze_panes"]
        })

        print("\nCOLUMN WIDTHS:")
        print(sheet["column_widths"])

        print("\nROW HEIGHTS:")
        print(sheet["row_heights"])

        print("\nIMAGES:")
        print(sheet["images"])

        print("\nCHARTS:")
        print(sheet["charts"])

        print("\nPAGE SETTINGS:")
        print(sheet["page_settings"])

        print("\nCONDITIONAL FORMATTING:")
        print(sheet["conditional_formatting"])

        print("\nCELL INFORMATION:")

        for cell in sheet["cells"]:
            print(cell)

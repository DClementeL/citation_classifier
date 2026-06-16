from __future__ import annotations

import re
from collections import Counter

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .models import WorkResult

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(bold=True, color="FFFFFF")
TITLE_FONT = Font(bold=True, size=12)
DETAIL_COLUMNS = ["type", "year", "title", "openalex_id", "shared_authors", "all_authors"]


def safe_sheet_name(title: str, used: set[str]) -> str:
    name = re.sub(r"[\[\]:*?/\\]", " ", title or "work").strip()[:31] or "work"
    base = name
    index = 2
    while name.lower() in used:
        suffix = f" ({index})"
        name = base[: 31 - len(suffix)] + suffix
        index += 1
    used.add(name.lower())
    return name


def autosize(ws, widths: dict[int, int]) -> None:
    for col, width in widths.items():
        ws.column_dimensions[get_column_letter(col)].width = width


def style_header(ws, row: int, columns: int) -> None:
    for column in range(1, columns + 1):
        cell = ws.cell(row=row, column=column)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT


def write_workbook(results: list[WorkResult], grand: Counter, xlsx_path: str) -> None:
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Summary"
    summary["A1"] = "Citation summary"
    summary["A1"].font = TITLE_FONT

    headers = ["#", "DOI", "Original work", "Total", "Type A", "Type B", "self", "Detail sheet"]
    summary.append([])
    summary.append(headers)
    style_header(summary, 3, len(headers))

    used_sheet_names: set[str] = set()
    sheet_names: list[str] = []

    for index, result in enumerate(results, start=1):
        tally = result.tally
        sheet_name = safe_sheet_name(result.title, used_sheet_names)
        sheet_names.append(sheet_name)
        summary.append(
            [
                index,
                result.doi,
                result.title,
                sum(tally.values()),
                tally["A"],
                tally["B"],
                tally["self"],
                sheet_name,
            ]
        )

    grand_row = summary.max_row + 1
    summary.append(["", "", "TOTAL", sum(grand.values()), grand["A"], grand["B"], grand["self"], ""])
    for column in range(1, len(headers) + 1):
        summary.cell(row=grand_row, column=column).font = Font(bold=True)

    summary.freeze_panes = "A4"
    summary.auto_filter.ref = f"A3:H{grand_row - 1}"
    autosize(summary, {1: 5, 2: 30, 3: 60, 4: 8, 5: 8, 6: 8, 7: 7, 8: 32})

    for result, sheet_name in zip(results, sheet_names):
        ws = workbook.create_sheet(title=sheet_name)
        ws["A1"] = result.title
        ws["A1"].font = TITLE_FONT
        ws["A2"] = f"DOI: {result.doi}"
        ws["A2"].font = Font(italic=True, color="555555")
        ws.append([])
        ws.append(DETAIL_COLUMNS)
        style_header(ws, 4, len(DETAIL_COLUMNS))

        for row in sorted(result.rows, key=lambda r: (r["type"], -(r["year"] or 0))):
            ws.append([row[column] for column in DETAIL_COLUMNS])

        last_row = ws.max_row
        ws.freeze_panes = "A5"
        if last_row >= 4:
            ws.auto_filter.ref = f"A4:F{last_row}"
        ws.cell(row=1, column=1).alignment = Alignment(wrap_text=False)
        autosize(ws, {1: 10, 2: 7, 3: 60, 4: 14, 5: 28, 6: 70})

    workbook.save(xlsx_path)

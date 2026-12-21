"""Renders a parsed Table back to Markdown text, with every column
padded to the width of its widest cell (header included) and aligned
according to its separator-row alignment - the visually "tidy" table
layout, as opposed to the loosely-spaced table a hand-written one
typically starts as.
"""

from __future__ import annotations

from .parser import Table

__all__ = ["format_table", "reformat"]


def _column_widths(table: Table) -> list[int]:
    # Widths are measured on the *escaped* form of each cell - a cell
    # containing a literal pipe renders one character wider ("\|" vs
    # "|"), and measuring the raw, unescaped length here would leave
    # that column one character too narrow once escaping is applied.
    widths = [len(_escape_cell(cell)) for cell in table.header]
    for row in table.rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(_escape_cell(cell)))
    # Every column needs room for at least the minimum separator
    # marker ("---" is 3 characters, or 4-5 with alignment colons) -
    # a one-character-wide header like "x" would otherwise render a
    # separator cell too narrow to show its own alignment markers.
    return [max(width, 3) for width in widths]


def _pad_cell(text: str, width: int, alignment: str) -> str:
    if alignment == "right":
        return text.rjust(width)
    if alignment == "center":
        total_padding = width - len(text)
        left_padding = total_padding // 2
        right_padding = total_padding - left_padding
        return " " * left_padding + text + " " * right_padding
    return text.ljust(width)


def _separator_cell(width: int, alignment: str) -> str:
    if alignment == "center":
        return ":" + "-" * (width - 2) + ":"
    if alignment == "right":
        return "-" * (width - 1) + ":"
    return "-" * width


def _escape_cell(text: str) -> str:
    # A literal pipe in a cell's content must round-trip back out as
    # an escaped pipe, the mirror image of parser._split_row's
    # unescaping - otherwise re-formatting a table containing one
    # would silently turn its content into an extra (wrong) column.
    return text.replace("|", "\\|")


def format_table(table: Table) -> str:
    widths = _column_widths(table)
    lines = []

    header_cells = [
        _pad_cell(_escape_cell(cell), width, alignment)
        for cell, width, alignment in zip(table.header, widths, table.alignments)
    ]
    lines.append("| " + " | ".join(header_cells) + " |")

    separator_cells = [
        _separator_cell(width, alignment)
        for width, alignment in zip(widths, table.alignments)
    ]
    lines.append("| " + " | ".join(separator_cells) + " |")

    for row in table.rows:
        row_cells = [
            _pad_cell(_escape_cell(cell), width, alignment)
            for cell, width, alignment in zip(row, widths, table.alignments)
        ]
        lines.append("| " + " | ".join(row_cells) + " |")

    return "\n".join(lines) + "\n"


def reformat(markdown_text: str) -> str:
    from .parser import parse_table

    return format_table(parse_table(markdown_text))

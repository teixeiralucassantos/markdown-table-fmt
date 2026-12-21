"""Parses a Markdown table (GFM-style, pipe-delimited) into its header
row, per-column alignment (read from the separator row's colons), and
body rows.

Splitting a row on ``|`` has to treat an escaped ``\\|`` as literal
pipe text, not a column boundary - a cell containing a literal pipe
character (e.g. showing a shell pipeline, ``cmd \\| grep``) is common
enough in real tables that getting this wrong would silently shift
every column after it.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["Alignment", "ParseError", "Table", "parse_table"]

Alignment = str  # "left", "right", "center"

_ESCAPED_PIPE_PLACEHOLDER = "\x00"


@dataclass
class Table:
    header: list[str]
    alignments: list[Alignment]
    rows: list[list[str]]


class ParseError(ValueError):
    pass


def _split_row(line: str) -> list[str]:
    # Temporarily replace escaped pipes with a placeholder character
    # that cannot appear in real Markdown source, split on the real
    # column-separator pipes, then restore literal pipes in each cell.
    protected = line.replace("\\|", _ESCAPED_PIPE_PLACEHOLDER)
    stripped = protected.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    cells = stripped.split("|")
    return [cell.strip().replace(_ESCAPED_PIPE_PLACEHOLDER, "|") for cell in cells]


def _parse_alignment(separator_cell: str) -> Alignment:
    cell = separator_cell.strip()
    if not cell or not set(cell) <= set(":-"):
        raise ParseError(f"invalid separator cell: {separator_cell!r}")
    left = cell.startswith(":")
    right = cell.endswith(":")
    if left and right:
        return "center"
    if right:
        return "right"
    return "left"  # explicit ":---" or bare "---" both default-align left


def parse_table(markdown_text: str) -> Table:
    lines = [line for line in markdown_text.splitlines() if line.strip()]
    if len(lines) < 2:
        raise ParseError("a table needs at least a header row and a separator row")

    header = _split_row(lines[0])
    separator_cells = _split_row(lines[1])
    if len(separator_cells) != len(header):
        raise ParseError(
            f"separator row has {len(separator_cells)} columns, "
            f"but the header has {len(header)}"
        )
    alignments = [_parse_alignment(cell) for cell in separator_cells]

    rows = []
    for line_number, line in enumerate(lines[2:], start=3):
        cells = _split_row(line)
        if len(cells) > len(header):
            raise ParseError(
                f"line {line_number} has {len(cells)} cells, more than the "
                f"header's {len(header)} columns"
            )
        # A short row is padded with empty cells - a trailing column
        # with nothing in it is common and not an error, unlike a row
        # with too many cells (which usually means a stray, unescaped
        # pipe somewhere in that row's actual content).
        cells.extend([""] * (len(header) - len(cells)))
        rows.append(cells)

    return Table(header=header, alignments=alignments, rows=rows)

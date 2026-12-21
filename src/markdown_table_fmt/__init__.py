"""Parses and reformats Markdown tables."""

from .formatter import format_table, reformat
from .parser import ParseError, Table, parse_table

__version__ = "0.1.0"

__all__ = ["ParseError", "Table", "format_table", "parse_table", "reformat"]

# markdown-table-fmt

Parses and reformats Markdown (GFM-style) pipe tables: consistent
column widths, correct per-column alignment read from the separator
row's colons, and proper handling of escaped pipes inside cells.

## Decisions worth knowing

- **Splitting a row on `|` treats `\|` as literal pipe text, not a
  column boundary.** A cell showing a shell pipeline (`cmd \| grep`)
  or similar is common enough in real tables that getting this wrong
  would silently shift every column after it. The parser protects
  escaped pipes with a placeholder character before splitting, then
  restores them per-cell.
- **A real bug was found via the end-to-end demo, not caught by the
  original unit tests**: column width was computed from each cell's
  *raw* length, but a cell containing a literal pipe renders one
  character wider once escaped (`a|b` → `a\|b`). That column ended up
  one character too narrow, so the header/separator/body rows no
  longer lined up to the same total width. Fixed by measuring column
  widths on the already-escaped form of every cell.
- **A short row is padded with empty cells; a row with *more* cells
  than the header raises `ParseError`.** These are treated
  differently on purpose: a missing trailing cell is a common,
  harmless way to hand-write a table, while extra cells almost always
  mean a stray, unescaped pipe somewhere in that row's real content -
  silently truncating it would quietly lose data instead of surfacing
  the mistake.
- **Explicit `:---` (left) and bare `---` both render as plain `---`
  on output** - GFM treats them identically (both mean left-align),
  so this formatter doesn't track which one a given table started
  with. Only right (`---:`) and center (`:---:`) keep a visually
  distinct separator. This is a deliberate simplification, not a bug,
  and is covered directly by a test asserting the collapsed form.

## Usage

```python
from markdown_table_fmt import reformat

tidy_markdown = reformat(messy_markdown_table_text)
```

## Tests

`pytest` (30 tests) plus an end-to-end demo reformatting a realistic
messy README-style table (inconsistent spacing, mixed alignment
markers, a literal pipe in a "Command" column) and a ragged-row table,
checking idempotence and that too-many-cells is rejected.

- `test_column_width_accounts_for_the_extra_escape_character` is the
  direct regression test for the width-calculation bug found while
  building the demo.
- `test_reformatting_an_already_formatted_table_is_a_no_op` and
  `test_messy_input_normalizes_consistently` check idempotence:
  running the formatter twice must produce the exact same output the
  second time.
- `test_round_trip_through_parse_and_format_preserves_pipe_content`
  checks that content with a literal pipe survives a full
  parse-format-reparse cycle unchanged.

## Known limitations

- GFM-style pipe tables only - no support for simple/"grid" reST-style
  tables or other Markdown table dialects.
- Cell content is treated as plain text for width purposes (`len()` on
  the string) - no special handling for wide/double-width Unicode
  characters (e.g. CJK text would visually misalign despite correct
  character counts).
- No support for multi-line cells or embedded Markdown formatting
  inside a cell beyond the literal-pipe escape.

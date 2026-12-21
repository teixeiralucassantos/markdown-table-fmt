from markdown_table_fmt.formatter import format_table, reformat
from markdown_table_fmt.parser import parse_table


class TestColumnWidths:
    def test_columns_are_padded_to_the_widest_cell(self):
        text = "| Name | Score |\n| --- | --- |\n| Lucas | 95 |\n| Ana | 100 |\n"
        output = reformat(text)
        lines = output.splitlines()
        assert all(len(line) == len(lines[0]) for line in lines)

    def test_narrow_header_still_gets_a_valid_separator(self):
        """A one-character header must not produce a separator cell
        too narrow to hold its own alignment markers (e.g. ':-:' needs
        at least 3 characters)."""
        output = reformat("| x |\n| :-: |\n| 1 |\n")
        separator_line = output.splitlines()[1]
        cell = separator_line.strip("|").strip()
        assert cell == ":-:" and len(cell) == 3


class TestAlignmentRendering:
    def test_left_alignment_pads_on_the_right(self):
        table = parse_table("| A |\n| --- |\n| x |\n")
        output = format_table(table)
        row_line = output.splitlines()[2]
        assert row_line.startswith("| x")

    def test_right_alignment_pads_on_the_left(self):
        table = parse_table("| Score | Note |\n| ---: | --- |\n| 7 | ok |\n")
        output = format_table(table)
        row_line = output.splitlines()[2]
        score_cell = row_line.split("|")[1]  # "| Score | Note |" -> cells[1] is the Score column
        assert score_cell.rstrip(" ").endswith("7")
        assert score_cell.startswith("  ")  # right-aligned: padding on the left

    def test_center_alignment_pads_both_sides(self):
        table = parse_table("| Note |\n| :---: |\n| ok |\n")
        output = format_table(table)
        row_line = output.splitlines()[2]
        cell = row_line.split("|")[1]
        assert cell.strip() == "ok"
        leading = len(cell) - len(cell.lstrip(" "))
        trailing = len(cell) - len(cell.rstrip(" "))
        assert abs(leading - trailing) <= 1

    def test_separator_markers_match_alignment(self):
        # An explicit ":--" (left) and a bare "--" both mean "left" in
        # GFM, and this formatter does not distinguish them on output
        # - only right (trailing ":") and center (both colons) have a
        # visibly distinct separator.
        table = parse_table("| A | B | C |\n| :-- | --: | :-: |\n| 1 | 2 | 3 |\n")
        output = format_table(table)
        separator_cells = [c.strip() for c in output.splitlines()[1].strip("|").split("|")]
        assert not separator_cells[0].startswith(":") and not separator_cells[0].endswith(":")
        assert separator_cells[1].endswith(":") and not separator_cells[1].startswith(":")
        assert separator_cells[2].startswith(":") and separator_cells[2].endswith(":")


class TestEscaping:
    def test_column_width_accounts_for_the_extra_escape_character(self):
        """Regression test: a cell with a literal pipe renders one
        character wider once escaped ("a|b" -> "a\\|b"). Column width
        must be measured on the escaped form, or this column ends up
        one character too narrow and every row's rendered width
        disagrees with the header/separator rows."""
        table = parse_table("| Cmd | Other |\n| --- | --- |\n| a \\| b | x |\n")
        output = format_table(table)
        lines = output.splitlines()
        assert len(set(len(line) for line in lines)) == 1

    def test_literal_pipe_in_a_cell_is_escaped_on_output(self):
        table = parse_table("| Cmd |\n| --- |\n| a \\| b |\n")
        output = format_table(table)
        assert "\\|" in output

    def test_round_trip_through_parse_and_format_preserves_pipe_content(self):
        original_text = "| Cmd |\n| --- |\n| a \\| b |\n"
        reparsed = parse_table(reformat(original_text))
        assert reparsed.rows == [["a | b"]]


class TestIdempotence:
    def test_reformatting_an_already_formatted_table_is_a_no_op(self):
        text = "| A | B |\n| --- | ---: |\n| 1 | 2 |\n"
        once = reformat(text)
        twice = reformat(once)
        assert once == twice

    def test_messy_input_normalizes_consistently(self):
        messy = "|Name|Score|\n|:---|---:|\n|Lucas|95|\n|Ana|100|\n"
        tidy = reformat(messy)
        assert reformat(tidy) == tidy


class TestRaggedRowsRenderCleanly:
    def test_short_row_renders_as_an_empty_padded_cell(self):
        text = "| A | B | C |\n| --- | --- | --- |\n| 1 | 2 |\n"
        output = reformat(text)
        row_line = output.splitlines()[2]
        cells = [c.strip() for c in row_line.strip("|").split("|")]
        assert cells == ["1", "2", ""]

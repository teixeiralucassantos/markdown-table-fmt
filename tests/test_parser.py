import pytest

from markdown_table_fmt.parser import ParseError, parse_table


class TestBasicParsing:
    def test_simple_table(self):
        table = parse_table("| A | B |\n| --- | --- |\n| 1 | 2 |\n")
        assert table.header == ["A", "B"]
        assert table.rows == [["1", "2"]]

    def test_alignment_default_is_left(self):
        table = parse_table("| A |\n| --- |\n| 1 |\n")
        assert table.alignments == ["left"]

    def test_alignment_explicit_left(self):
        table = parse_table("| A |\n| :--- |\n| 1 |\n")
        assert table.alignments == ["left"]

    def test_alignment_right(self):
        table = parse_table("| A |\n| ---: |\n| 1 |\n")
        assert table.alignments == ["right"]

    def test_alignment_center(self):
        table = parse_table("| A |\n| :---: |\n| 1 |\n")
        assert table.alignments == ["center"]

    def test_mixed_alignments_per_column(self):
        table = parse_table("| A | B | C |\n| :-- | --: | :-: |\n| 1 | 2 | 3 |\n")
        assert table.alignments == ["left", "right", "center"]

    def test_leading_and_trailing_pipes_optional(self):
        with_pipes = parse_table("| A | B |\n| --- | --- |\n| 1 | 2 |\n")
        without_pipes = parse_table("A | B\n--- | ---\n1 | 2\n")
        assert with_pipes.header == without_pipes.header
        assert with_pipes.rows == without_pipes.rows

    def test_cells_are_stripped_of_surrounding_whitespace(self):
        table = parse_table("|  A  |  B  |\n| --- | --- |\n|  1  |  2  |\n")
        assert table.header == ["A", "B"]
        assert table.rows == [["1", "2"]]

    def test_multiple_body_rows(self):
        table = parse_table("| A |\n| --- |\n| 1 |\n| 2 |\n| 3 |\n")
        assert table.rows == [["1"], ["2"], ["3"]]


class TestEscapedPipes:
    def test_escaped_pipe_is_not_a_column_separator(self):
        table = parse_table("| Cmd |\n| --- |\n| cat f \\| grep x |\n")
        assert table.rows == [["cat f | grep x"]]

    def test_escaped_pipe_does_not_shift_later_columns(self):
        table = parse_table("| A | B |\n| --- | --- |\n| x \\| y | z |\n")
        assert table.rows == [["x | y", "z"]]

    def test_multiple_escaped_pipes_in_one_cell(self):
        table = parse_table("| A |\n| --- |\n| a \\| b \\| c |\n")
        assert table.rows == [["a | b | c"]]


class TestRaggedRows:
    def test_short_row_is_padded_with_empty_cells(self):
        table = parse_table("| A | B | C |\n| --- | --- | --- |\n| 1 | 2 |\n")
        assert table.rows == [["1", "2", ""]]

    def test_row_with_too_many_cells_raises(self):
        with pytest.raises(ParseError, match="more than"):
            parse_table("| A | B |\n| --- | --- |\n| 1 | 2 | 3 |\n")


class TestInvalidInput:
    def test_too_few_lines_raises(self):
        with pytest.raises(ParseError):
            parse_table("| A |\n")

    def test_separator_column_count_mismatch_raises(self):
        with pytest.raises(ParseError):
            parse_table("| A | B |\n| --- |\n| 1 | 2 |\n")

    def test_invalid_separator_characters_raise(self):
        with pytest.raises(ParseError):
            parse_table("| A |\n| xyz |\n| 1 |\n")

    def test_empty_table_text_raises(self):
        with pytest.raises(ParseError):
            parse_table("")

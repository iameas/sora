from sora.aliases import (
    normalize_operator_phrase,
    normalize_source,
    normalize_type_name,
    parse_number_words,
)


def test_canonical_type_names_remain_unchanged():
    assert normalize_type_name("Int") == "Int"
    assert normalize_type_name("String") == "String"
    assert normalize_type_name("Float64") == "Float64"


def test_type_aliases_resolve_to_canonical_names():
    assert normalize_type_name("Integer") == "Int"
    assert normalize_type_name("integer") == "Int"
    assert normalize_type_name("Float") == "Float64"
    assert normalize_type_name("Boolean") == "Bool"
    assert normalize_type_name("Text") == "String"
    assert normalize_type_name("Character") == "Char"


def test_unknown_type_alias_returns_none():
    assert normalize_type_name("UnknownType") is None


def test_operator_aliases_resolve_to_symbols():
    assert normalize_operator_phrase("plus") == "+"
    assert normalize_operator_phrase("minus") == "-"
    assert normalize_operator_phrase("times") == "*"
    assert normalize_operator_phrase("divided by") == "/"
    assert normalize_operator_phrase("modulo") == "%"
    assert normalize_operator_phrase("power") == "^"


def test_operator_aliases_ignore_case_and_extra_spaces():
    assert normalize_operator_phrase("  DIVIDED   BY ") == "/"
    assert normalize_operator_phrase("PLUS") == "+"


def test_unknown_operator_alias_returns_none():
    assert normalize_operator_phrase("increase") is None


def test_single_digit_number_words():
    assert parse_number_words("zero") == 0
    assert parse_number_words("one") == 1
    assert parse_number_words("nine") == 9


def test_teens_and_tens():
    assert parse_number_words("eleven") == 11
    assert parse_number_words("twenty") == 20
    assert parse_number_words("twenty five") == 25
    assert parse_number_words("ninety nine") == 99


def test_hundreds():
    assert parse_number_words("one hundred") == 100
    assert parse_number_words("one hundred and five") == 105
    assert parse_number_words("nine hundred ninety nine") == 999


def test_thousands_and_larger_scales():
    assert parse_number_words("one thousand") == 1_000
    assert parse_number_words("two thousand three hundred") == 2_300
    assert parse_number_words("one million") == 1_000_000
    assert parse_number_words(
        "one billion two million three thousand four"
    ) == 1_002_003_004


def test_hyphenated_number_words():
    assert parse_number_words("twenty-five") == 25
    assert parse_number_words("one-hundred-and-five") == 105


def test_invalid_number_word_phrases_return_none():
    assert parse_number_words("") is None
    assert parse_number_words("hello") is None
    assert parse_number_words("zero five") is None
    assert parse_number_words("hundred") is None
    assert parse_number_words("one thousand thousand") is None


def test_normalizes_word_operators_and_number_words():
    source = "let total = ten plus five"
    assert normalize_source(source) == "let total = 10 + 5"


def test_normalizes_type_alias_and_number_words():
    source = "let age: Integer = twenty five"
    assert normalize_source(source) == "let age: Int = 25"


def test_normalizes_type_first_declaration():
    source = "let age = Integer: twenty five"
    assert normalize_source(source) == "let age = Int: 25"


def test_normalizes_multiple_operator_words():
    source = "let result = twenty minus five times two"
    assert normalize_source(source) == "let result = 20 - 5 * 2"


def test_does_not_change_strings():
    source = 'let message = "ten plus five and Integer"'
    assert normalize_source(source) == source


def test_does_not_change_line_comments():
    source = "let total = 10 // ten plus five"
    assert normalize_source(source) == "let total = 10 // ten plus five"


def test_does_not_change_block_comments():
    source = "let total = 10 /* ten plus five */"
    assert normalize_source(source) == "let total = 10 /* ten plus five */"


def test_does_not_change_bare_identifier_named_one():
    source = "let one = 1\nshow(one)"
    assert normalize_source(source) == source


def test_preserves_newlines_and_source_line_count():
    source = "let age: Integer = twenty five\nshow(age)"
    normalized = normalize_source(source)
    assert normalized.count("\n") == source.count("\n")
    assert normalized == "let age: Int = 25\nshow(age)"


def test_non_string_source_is_rejected():
    try:
        normalize_source(None)  # type: ignore[arg-type]
        assert False, "Expected TypeError"
    except TypeError as error:
        assert "source must be a string" in str(error)


def test_does_not_change_variable_names_that_match_operator_aliases():
    source = (
        "let plus = 10\n"
        "let minus = 20\n"
        "let times = 30"
    )

    assert normalize_source(source) == source


def test_does_not_change_identifiers_containing_operator_words():
    source = (
        "let plus_value = 10\n"
        "let times_count = 20"
    )

    assert normalize_source(source) == source


def test_still_normalizes_operators_between_numbers():
    source = (
        "let total = 10 plus 5\n"
        "let result = 20 times 3"
    )

    expected = (
        "let total = 10 + 5\n"
        "let result = 20 * 3"
    )

    assert normalize_source(source) == expected
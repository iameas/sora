import pytest

from sora.lexer import Lexer, TokenType


def tokenize(source: str):
    lexer = Lexer(source)
    tokens = lexer.tokenize()
    return lexer, tokens


def test_hello_world_tokens():
    lexer, tokens = tokenize('show("Hello, World!")')

    assert not lexer.errors
    assert [token.type for token in tokens] == [
        TokenType.IDENTIFIER,
        TokenType.LEFT_PAREN,
        TokenType.STRING,
        TokenType.RIGHT_PAREN,
        TokenType.EOF,
    ]

    assert tokens[0].lexeme == "show"
    assert tokens[2].value == "Hello, World!"


def test_variable_declaration():
    lexer, tokens = tokenize("let age: Int = 25")

    assert not lexer.errors
    assert [token.type for token in tokens] == [
        TokenType.LET,
        TokenType.IDENTIFIER,
        TokenType.COLON,
        TokenType.INT,
        TokenType.ASSIGN,
        TokenType.INTEGER,
        TokenType.EOF,
    ]

    assert tokens[1].lexeme == "age"
    assert tokens[5].value == 25


def test_arithmetic_operators():
    lexer, tokens = tokenize("2 + 3 - 4 * 5 / 2 % 2 ^ 2")

    assert not lexer.errors
    assert [token.type for token in tokens[:-1]] == [
        TokenType.INTEGER,
        TokenType.PLUS,
        TokenType.INTEGER,
        TokenType.MINUS,
        TokenType.INTEGER,
        TokenType.STAR,
        TokenType.INTEGER,
        TokenType.SLASH,
        TokenType.INTEGER,
        TokenType.PERCENT,
        TokenType.INTEGER,
        TokenType.POWER,
        TokenType.INTEGER,
    ]


def test_exponentiation_is_power():
    lexer, tokens = tokenize("2 ^ 2")

    assert not lexer.errors
    assert tokens[1].type == TokenType.POWER


def test_comparison_operators():
    lexer, tokens = tokenize("== != > < >= <=")

    assert not lexer.errors
    assert [token.type for token in tokens[:-1]] == [
        TokenType.EQUAL,
        TokenType.NOT_EQUAL,
        TokenType.GREATER,
        TokenType.LESS,
        TokenType.GREATER_EQUAL,
        TokenType.LESS_EQUAL,
    ]


def test_range_operators():
    lexer, tokens = tokenize("1..5 1..=5")

    assert not lexer.errors
    assert [token.type for token in tokens[:-1]] == [
        TokenType.INTEGER,
        TokenType.RANGE,
        TokenType.INTEGER,
        TokenType.INTEGER,
        TokenType.RANGE_INCLUSIVE,
        TokenType.INTEGER,
    ]


def test_boolean_and_null_keywords():
    lexer, tokens = tokenize("true false null")

    assert not lexer.errors
    assert [token.type for token in tokens[:-1]] == [
        TokenType.TRUE,
        TokenType.FALSE,
        TokenType.NULL,
    ]

    assert [token.value for token in tokens[:-1]] == [
        True,
        False,
        None,
    ]


def test_numeric_formats():
    lexer, tokens = tokenize("42 3.14 0b101 0o17 0xFF")

    assert not lexer.errors
    assert [token.value for token in tokens[:-1]] == [
        42,
        3.14,
        5,
        15,
        255,
    ]


def test_string_escape_sequences():
    lexer, tokens = tokenize(r'"Hello\nWorld\t!"')

    assert not lexer.errors
    assert tokens[0].type == TokenType.STRING
    assert tokens[0].value == "Hello\nWorld\t!"


def test_character_literal():
    lexer, tokens = tokenize("'A'")

    assert not lexer.errors
    assert tokens[0].type == TokenType.CHARACTER
    assert tokens[0].value == "A"


def test_single_line_comment():
    lexer, tokens = tokenize("let age = 25 // user age")

    assert not lexer.errors
    assert [token.type for token in tokens[:-1]] == [
        TokenType.LET,
        TokenType.IDENTIFIER,
        TokenType.ASSIGN,
        TokenType.INTEGER,
    ]


def test_block_comment():
    lexer, tokens = tokenize("let /* comment */ age = 25")

    assert not lexer.errors
    assert [token.type for token in tokens[:-1]] == [
        TokenType.LET,
        TokenType.IDENTIFIER,
        TokenType.ASSIGN,
        TokenType.INTEGER,
    ]


def test_newline_tracking():
    lexer, tokens = tokenize("let age = 25\nshow(age)")

    assert not lexer.errors
    assert any(token.type == TokenType.NEWLINE for token in tokens)

    show_token = next(
        token for token in tokens
        if token.lexeme == "show"
    )

    assert show_token.line == 2


def test_invalid_character():
    lexer, _ = tokenize("let age = 25 @")

    assert len(lexer.errors) == 1
    assert "Unexpected character" in lexer.errors[0].message


def test_unterminated_string():
    lexer, _ = tokenize('"Hello World')

    assert lexer.errors
    assert "Unterminated string" in lexer.errors[0].message


def test_unterminated_block_comment():
    lexer, _ = tokenize("/* unfinished comment")

    assert lexer.errors
    assert "Unterminated block comment" in lexer.errors[0].message

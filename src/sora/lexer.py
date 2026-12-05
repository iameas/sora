from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    # Special tokens
    EOF = auto()
    NEWLINE = auto()

    # Literals and identifiers
    IDENTIFIER = auto()
    INTEGER = auto()
    FLOAT = auto()
    STRING = auto()
    CHARACTER = auto()

    # Keywords
    LET = auto()
    CONST = auto()
    FUNCTION = auto()
    RETURN = auto()
    IF = auto()
    ELSE = auto()
    FOR = auto()
    WHILE = auto()
    LOOP = auto()
    BREAK = auto()
    CONTINUE = auto()
    TRUE = auto()
    FALSE = auto()
    NULL = auto()

    # Type keywords
    INT = auto()
    INT8 = auto()
    INT16 = auto()
    INT32 = auto()
    INT64 = auto()
    UINT = auto()
    FLOAT32 = auto()
    FLOAT64 = auto()
    STRING_TYPE = auto()
    CHAR = auto()
    BOOL = auto()
    VOID = auto()
    BYTE = auto()

    # Operators
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    PERCENT = auto()
    POWER = auto()

    ASSIGN = auto()
    PLUS_ASSIGN = auto()
    MINUS_ASSIGN = auto()
    STAR_ASSIGN = auto()
    SLASH_ASSIGN = auto()
    PERCENT_ASSIGN = auto()

    EQUAL = auto()
    NOT_EQUAL = auto()
    GREATER = auto()
    LESS = auto()
    GREATER_EQUAL = auto()
    LESS_EQUAL = auto()

    ARROW = auto()
    RANGE = auto()
    RANGE_INCLUSIVE = auto()

    AND = auto()
    OR = auto()
    NOT = auto()

    # Delimiters
    LEFT_PAREN = auto()
    RIGHT_PAREN = auto()
    LEFT_BRACE = auto()
    RIGHT_BRACE = auto()
    LEFT_BRACKET = auto()
    RIGHT_BRACKET = auto()

    COMMA = auto()
    DOT = auto()
    COLON = auto()
    SEMICOLON = auto()


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    line: int
    column: int
    value: object | None = None


KEYWORDS = {
    "let": TokenType.LET,
    "const": TokenType.CONST,
    "function": TokenType.FUNCTION,
    "return": TokenType.RETURN,
    "if": TokenType.IF,
    "else": TokenType.ELSE,
    "for": TokenType.FOR,
    "while": TokenType.WHILE,
    "loop": TokenType.LOOP,
    "break": TokenType.BREAK,
    "continue": TokenType.CONTINUE,
    "true": TokenType.TRUE,
    "false": TokenType.FALSE,
    "null": TokenType.NULL,

    "Int": TokenType.INT,
    "Int8": TokenType.INT8,
    "Int16": TokenType.INT16,
    "Int32": TokenType.INT32,
    "Int64": TokenType.INT64,
    "UInt": TokenType.UINT,
    "Float32": TokenType.FLOAT32,
    "Float64": TokenType.FLOAT64,
    "String": TokenType.STRING_TYPE,
    "Char": TokenType.CHAR,
    "Bool": TokenType.BOOL,
    "Void": TokenType.VOID,
    "Byte": TokenType.BYTE,

    "and": TokenType.AND,
    "or": TokenType.OR,
    "not": TokenType.NOT,
}


@dataclass(frozen=True)
class LexerError:
    message: str
    line: int
    column: int


class Lexer:
    def __init__(self, source: str) -> None:
        self.source = source
        self.tokens: list[Token] = []
        self.errors: list[LexerError] = []

        self.start = 0
        self.current = 0
        self.line = 1
        self.column = 1
        self.start_line = 1
        self.start_column = 1

    def tokenize(self) -> list[Token]:
        while not self.is_at_end():
            self.start = self.current
            self.start_line = self.line
            self.start_column = self.column
            self.scan_token()

        self.tokens.append(
            Token(TokenType.EOF, "", self.line, self.column)
        )

        return self.tokens

    def scan_token(self) -> None:
        char = self.advance()

        if char in " \t\r":
            return

        if char == "\n":
            self.add_token(TokenType.NEWLINE)
            return

        if char.isalpha() or char == "_":
            self.identifier()
            return

        if char.isdigit():
            self.number()
            return

        if char == '"':
            self.string()
            return

        if char == "'":
            self.character()
            return

        if char == "/" and self.match("/"):
            self.line_comment()
            return

        if char == "/" and self.match("*"):
            self.block_comment()
            return

        if char == "+":
            self.add_token(
                TokenType.PLUS_ASSIGN if self.match("=")
                else TokenType.PLUS
            )
        elif char == "-":
            if self.match(">"):
                self.add_token(TokenType.ARROW)
            elif self.match("="):
                self.add_token(TokenType.MINUS_ASSIGN)
            else:
                self.add_token(TokenType.MINUS)
        elif char == "*":
            self.add_token(
                TokenType.STAR_ASSIGN if self.match("=")
                else TokenType.STAR
            )
        elif char == "/":
            self.add_token(
                TokenType.SLASH_ASSIGN if self.match("=")
                else TokenType.SLASH
            )
        elif char == "%":
            self.add_token(
                TokenType.PERCENT_ASSIGN if self.match("=")
                else TokenType.PERCENT
            )
        elif char == "^":
            self.add_token(TokenType.POWER)
        elif char == "=":
            self.add_token(
                TokenType.EQUAL if self.match("=")
                else TokenType.ASSIGN
            )
        elif char == "!":
            if self.match("="):
                self.add_token(TokenType.NOT_EQUAL)
            else:
                self.error("Unexpected '!'. Use 'not' for logical negation.")
        elif char == ">":
            self.add_token(
                TokenType.GREATER_EQUAL if self.match("=")
                else TokenType.GREATER
            )
        elif char == "<":
            self.add_token(
                TokenType.LESS_EQUAL if self.match("=")
                else TokenType.LESS
            )
        elif char == ".":
            if self.match("."):
                self.add_token(
                    TokenType.RANGE_INCLUSIVE
                    if self.match("=")
                    else TokenType.RANGE
                )
            else:
                self.add_token(TokenType.DOT)
        elif char == "(":
            self.add_token(TokenType.LEFT_PAREN)
        elif char == ")":
            self.add_token(TokenType.RIGHT_PAREN)
        elif char == "{":
            self.add_token(TokenType.LEFT_BRACE)
        elif char == "}":
            self.add_token(TokenType.RIGHT_BRACE)
        elif char == "[":
            self.add_token(TokenType.LEFT_BRACKET)
        elif char == "]":
            self.add_token(TokenType.RIGHT_BRACKET)
        elif char == ",":
            self.add_token(TokenType.COMMA)
        elif char == ":":
            self.add_token(TokenType.COLON)
        elif char == ";":
            self.add_token(TokenType.SEMICOLON)
        else:
            self.error(f"Unexpected character: {char!r}")

    def identifier(self) -> None:
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()

        text = self.source[self.start:self.current]
        token_type = KEYWORDS.get(text, TokenType.IDENTIFIER)
        value = text

        if token_type == TokenType.TRUE:
            value = True
        elif token_type == TokenType.FALSE:
            value = False
        elif token_type == TokenType.NULL:
            value = None

        self.add_token(token_type, value)

    def number(self) -> None:
        if self.source[self.start] == "0" and self.peek().lower() in "box":
            prefix = self.peek().lower()
            self.advance()

            valid = {
                "b": "01",
                "o": "01234567",
                "x": "0123456789abcdefABCDEF",
            }[prefix]

            digits_start = self.current

            while self.peek() in valid or self.peek() == "_":
                self.advance()

            digits = self.source[digits_start:self.current]

            if not digits or digits.startswith("_") or digits.endswith("_") or "__" in digits:
                self.error("Invalid numeric literal.")
                return

            try:
                value = int(digits.replace("_", ""), {
                    "b": 2,
                    "o": 8,
                    "x": 16,
                }[prefix])
                self.add_token(TokenType.INTEGER, value)
            except ValueError:
                self.error("Invalid numeric literal.")
            return

        while self.peek().isdigit() or self.peek() == "_":
            self.advance()

        is_float = False

        if self.peek() == "." and self.peek_next().isdigit():
            is_float = True
            self.advance()

            while self.peek().isdigit() or self.peek() == "_":
                self.advance()

        if self.peek().lower() == "e":
            is_float = True
            self.advance()

            if self.peek() in "+-":
                self.advance()

            exponent_start = self.current

            while self.peek().isdigit():
                self.advance()

            if exponent_start == self.current:
                self.error("Expected exponent digits.")
                return

        text = self.source[self.start:self.current]
        cleaned = text.replace("_", "")

        try:
            value = float(cleaned) if is_float else int(cleaned)
            self.add_token(
                TokenType.FLOAT if is_float else TokenType.INTEGER,
                value,
            )
        except ValueError:
            self.error("Invalid numeric literal.")

    def string(self) -> None:
        value: list[str] = []

        while not self.is_at_end() and self.peek() != '"':
            if self.peek() == "\n":
                self.error("Unterminated string literal.")
                return

            char = self.advance()

            if char == "\\":
                if self.is_at_end():
                    self.error("Unterminated escape sequence.")
                    return

                escaped = self.advance()
                escapes = {
                    "n": "\n",
                    "t": "\t",
                    "r": "\r",
                    '"': '"',
                    "\\": "\\",
                    "0": "\0",
                }

                if escaped not in escapes:
                    self.error(f"Unknown escape sequence: \\{escaped}")
                    return

                value.append(escapes[escaped])
            else:
                value.append(char)

        if self.is_at_end():
            self.error("Unterminated string literal.")
            return

        self.advance()
        self.add_token(TokenType.STRING, "".join(value))

    def character(self) -> None:
        if self.is_at_end() or self.peek() in "\n'":
            self.error("Character literal must contain exactly one character.")
            return

        char = self.advance()

        if char == "\\":
            if self.is_at_end():
                self.error("Unterminated character escape.")
                return

            escaped = self.advance()
            escapes = {
                "n": "\n",
                "t": "\t",
                "r": "\r",
                "'": "'",
                "\\": "\\",
                "0": "\0",
            }

            if escaped not in escapes:
                self.error(f"Unknown character escape: \\{escaped}")
                return

            char = escapes[escaped]

        if self.peek() != "'":
            self.error("Character literal must contain exactly one character.")
            return

        self.advance()
        self.add_token(TokenType.CHARACTER, char)

    def line_comment(self) -> None:
        while not self.is_at_end() and self.peek() != "\n":
            self.advance()

    def block_comment(self) -> None:
        while not self.is_at_end():
            if self.peek() == "*" and self.peek_next() == "/":
                self.advance()
                self.advance()
                return

            self.advance()

        self.error("Unterminated block comment.")

    def add_token(
        self,
        token_type: TokenType,
        value: object | None = None,
    ) -> None:
        lexeme = self.source[self.start:self.current]

        self.tokens.append(
            Token(
                token_type,
                lexeme,
                self.start_line,
                self.start_column,
                value,
            )
        )

    def error(self, message: str) -> None:
        self.errors.append(
            LexerError(message, self.start_line, self.start_column)
        )

    def advance(self) -> str:
        char = self.source[self.current]
        self.current += 1

        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1

        return char

    def match(self, expected: str) -> bool:
        if self.is_at_end() or self.source[self.current] != expected:
            return False

        self.advance()
        return True

    def peek(self) -> str:
        if self.is_at_end():
            return "\0"
        return self.source[self.current]

    def peek_next(self) -> str:
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def is_at_end(self) -> bool:
        return self.current >= len(self.source)


from __future__ import annotations

from dataclasses import dataclass

from sora.ast import (
    AssignmentStatement,
    BinaryExpression,
    ExpressionStatement,
    Identifier,
    Literal,
    Program,
    ShowStatement,
    SourceLocation,
    UnaryExpression,
    VariableDeclaration,
)
from sora.lexer import Token, TokenType



# PARSER ERROR


@dataclass(frozen=True)
class ParserError:
    message: str
    line: int
    column: int



# PARSER


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.current = 0
        self.errors: list[ParserError] = []

    
    # PROGRAM
    

    def parse(self) -> Program:
        statements = []

        while not self.is_at_end():
            if self.match(TokenType.NEWLINE, TokenType.SEMICOLON):
                continue

            statement = self.declaration()

            if statement is not None:
                statements.append(statement)
            else:
                self.synchronize()

        return Program(statements)

    
    # DECLARATIONS
    

    def declaration(self) -> object | None:
        if self.match(TokenType.LET):
            return self.variable_declaration(False)

        if self.match(TokenType.CONST):
            return self.variable_declaration(True)

        return self.statement()

    
    
    def variable_declaration(
        self,
        is_constant: bool,
    ) -> VariableDeclaration | None:

        name = self.consume(
            TokenType.IDENTIFIER,
            "Expected a variable name.",
        )

        if name is None:
            return None

        declared_type = None
        initializer = None

        type_tokens = {
            TokenType.IDENTIFIER,
            TokenType.INT,
            TokenType.INT8,
            TokenType.INT16,
            TokenType.INT32,
            TokenType.INT64,
            TokenType.UINT,
            TokenType.FLOAT32,
            TokenType.FLOAT64,
            TokenType.STRING_TYPE,
            TokenType.CHAR,
            TokenType.BOOL,
            TokenType.VOID,
            TokenType.BYTE,
        }

        # Form 1: let age: Int = 25
        if self.match(TokenType.COLON):

            type_token = self.advance()

            if type_token.type not in type_tokens:
                self.error_at(
                    type_token,
                    "Expected a valid type name.",
                )
                return None

            declared_type = type_token.lexeme

            if self.consume(
                TokenType.ASSIGN,
                "Expected '=' after the declared type.",
            ) is None:
                return None

            initializer = self.expression()

        # Form 2: let age = Int: 25
        elif self.match(TokenType.ASSIGN):

            if (
                self.peek().type in type_tokens
                and self.peek_next().type == TokenType.COLON
            ):
                type_token = self.advance()
                self.advance()  # Consume the colon.

                declared_type = type_token.lexeme
                initializer = self.expression()

            else:
                initializer = self.expression()

        else:
            self.error_at(
                self.peek(),
                "Expected ':' or '=' after the variable name.",
            )
            return None

        if initializer is None:
            self.error_at(
                name,
                "A variable declaration requires an initializer.",
            )
            return None

        return VariableDeclaration(
            name.lexeme,
            declared_type,
            initializer,
            is_constant,
            location=SourceLocation(name.line, name.column),
        )

    
    # STATEMENTS
    

    def statement(self) -> object | None:
        if (
            self.check(TokenType.IDENTIFIER)
            and self.peek().lexeme == "show"
        ):
            return self.show_statement()

        if (
            self.check(TokenType.IDENTIFIER)
            and self.peek_next().type == TokenType.ASSIGN
        ):
            return self.assignment_statement()

        expression = self.expression()

        if expression is None:
            return None

        return ExpressionStatement(
            expression,
            location=expression.location,
        )

    def assignment_statement(self) -> AssignmentStatement | None:
        name = self.consume(
            TokenType.IDENTIFIER,
            "Expected a variable name.",
        )

        if name is None:
            return None

        target = Identifier(
            name.lexeme,
            location=SourceLocation(name.line, name.column),
        )

        if self.consume(
            TokenType.ASSIGN,
            "Expected '=' after the variable name.",
        ) is None:
            return None

        value = self.expression()

        if value is None:
            return None

        return AssignmentStatement(
            target,
            value,
            location=SourceLocation(name.line, name.column),
        )

    def show_statement(self) -> ShowStatement | None:
        show_token = self.advance()

        if self.consume(
            TokenType.LEFT_PAREN,
            "Expected '(' after show.",
        ) is None:
            return None

        arguments = []

        if not self.check(TokenType.RIGHT_PAREN):
            argument = self.expression()

            if argument is None:
                return None

            arguments.append(argument)

            while self.match(TokenType.COMMA):
                argument = self.expression()

                if argument is None:
                    return None

                arguments.append(argument)

        if self.consume(
            TokenType.RIGHT_PAREN,
            "Expected ')' after show arguments.",
        ) is None:
            return None

        return ShowStatement(
            arguments,
            location=SourceLocation(
                show_token.line,
                show_token.column,
            ),
        )

    
    # EXPRESSIONS
    

    def expression(self) -> object | None:
        return self.logical_or()

    def logical_or(self) -> object | None:
        expression = self.logical_and()

        while self.match(TokenType.OR):
            operator = self.previous()
            right = self.logical_and()

            if expression is None or right is None:
                return None

            expression = BinaryExpression(
                expression,
                operator,
                right,
                location=SourceLocation(
                    operator.line,
                    operator.column,
                ),
            )

        return expression

    def logical_and(self) -> object | None:
        expression = self.equality()

        while self.match(TokenType.AND):
            operator = self.previous()
            right = self.equality()

            if expression is None or right is None:
                return None

            expression = BinaryExpression(
                expression,
                operator,
                right,
                location=SourceLocation(
                    operator.line,
                    operator.column,
                ),
            )

        return expression

    def equality(self) -> object | None:
        expression = self.comparison()

        while self.match(
            TokenType.EQUAL,
            TokenType.NOT_EQUAL,
        ):
            operator = self.previous()
            right = self.comparison()

            if expression is None or right is None:
                return None

            expression = BinaryExpression(
                expression,
                operator,
                right,
                location=SourceLocation(
                    operator.line,
                    operator.column,
                ),
            )

        return expression

    def comparison(self) -> object | None:
        expression = self.range_expression()

        while self.match(
            TokenType.GREATER,
            TokenType.GREATER_EQUAL,
            TokenType.LESS,
            TokenType.LESS_EQUAL,
        ):
            operator = self.previous()
            right = self.range_expression()

            if expression is None or right is None:
                return None

            expression = BinaryExpression(
                expression,
                operator,
                right,
                location=SourceLocation(
                    operator.line,
                    operator.column,
                ),
            )

        return expression

    def range_expression(self) -> object | None:
        expression = self.term()

        while self.match(
            TokenType.RANGE,
            TokenType.RANGE_INCLUSIVE,
        ):
            operator = self.previous()
            right = self.term()

            if expression is None or right is None:
                return None

            expression = BinaryExpression(
                expression,
                operator,
                right,
                location=SourceLocation(
                    operator.line,
                    operator.column,
                ),
            )

        return expression

    def term(self) -> object | None:
        expression = self.factor()

        while self.match(
            TokenType.PLUS,
            TokenType.MINUS,
        ):
            operator = self.previous()
            right = self.factor()

            if expression is None or right is None:
                return None

            expression = BinaryExpression(
                expression,
                operator,
                right,
                location=SourceLocation(
                    operator.line,
                    operator.column,
                ),
            )

        return expression

    def factor(self) -> object | None:
        expression = self.unary()

        while self.match(
            TokenType.STAR,
            TokenType.SLASH,
            TokenType.PERCENT,
        ):
            operator = self.previous()
            right = self.unary()

            if expression is None or right is None:
                return None

            expression = BinaryExpression(
                expression,
                operator,
                right,
                location=SourceLocation(
                    operator.line,
                    operator.column,
                ),
            )

        return expression

    def unary(self) -> object | None:
        if self.match(
            TokenType.NOT,
            TokenType.MINUS,
            TokenType.PLUS,
        ):
            operator = self.previous()
            operand = self.unary()

            if operand is None:
                return None

            return UnaryExpression(
                operator,
                operand,
                location=SourceLocation(
                    operator.line,
                    operator.column,
                ),
            )

        return self.power()

    def power(self) -> object | None:
        expression = self.primary()

        if self.match(TokenType.POWER):
            operator = self.previous()
            right = self.unary()

            if expression is None or right is None:
                return None

            expression = BinaryExpression(
                expression,
                operator,
                right,
                location=SourceLocation(
                    operator.line,
                    operator.column,
                ),
            )

        return expression

    
    # PRIMARY EXPRESSIONS
    

    def primary(self) -> object | None:
        if self.match(TokenType.TRUE):
            token = self.previous()

            return Literal(
                True,
                location=SourceLocation(
                    token.line,
                    token.column,
                ),
            )

        if self.match(TokenType.FALSE):
            token = self.previous()

            return Literal(
                False,
                location=SourceLocation(
                    token.line,
                    token.column,
                ),
            )

        if self.match(TokenType.NULL):
            token = self.previous()

            return Literal(
                None,
                location=SourceLocation(
                    token.line,
                    token.column,
                ),
            )

        if self.match(
            TokenType.INTEGER,
            TokenType.FLOAT,
            TokenType.STRING,
            TokenType.CHARACTER,
        ):
            token = self.previous()

            return Literal(
                token.value,
                location=SourceLocation(
                    token.line,
                    token.column,
                ),
            )

        if self.match(TokenType.IDENTIFIER):
            token = self.previous()

            return Identifier(
                token.lexeme,
                location=SourceLocation(
                    token.line,
                    token.column,
                ),
            )

        if self.match(TokenType.LEFT_PAREN):
            expression = self.expression()

            if self.consume(
                TokenType.RIGHT_PAREN,
                "Expected ')' after expression.",
            ) is None:
                return None

            return expression

        self.error_at(
            self.peek(),
            "Expected an expression.",
        )

        return None

    
    # TOKEN UTILITIES
    

    def match(self, *types: TokenType) -> bool:
        for token_type in types:
            if self.check(token_type):
                self.advance()
                return True

        return False

    def consume(
        self,
        token_type: TokenType,
        message: str,
    ) -> Token | None:

        if self.check(token_type):
            return self.advance()

        self.error_at(self.peek(), message)
        return None

    def check(self, token_type: TokenType) -> bool:
        if self.is_at_end():
            return token_type == TokenType.EOF

        return self.peek().type == token_type

    def peek_next(self) -> Token:
        next_index = self.current + 1

        if next_index >= len(self.tokens):
            return self.tokens[-1]

        return self.tokens[next_index]

    def advance(self) -> Token:
        if not self.is_at_end():
            self.current += 1

        return self.previous()

    def is_at_end(self) -> bool:
        return self.peek().type == TokenType.EOF

    def peek(self) -> Token:
        return self.tokens[self.current]

    def previous(self) -> Token:
        return self.tokens[self.current - 1]

    
    # ERROR HANDLING
    

    def error_at(
        self,
        token: Token,
        message: str,
    ) -> None:
        self.errors.append(
            ParserError(
                message,
                token.line,
                token.column,
            )
        )

    def synchronize(self) -> None:
        if not self.is_at_end():
            self.advance()

        while not self.is_at_end():
            if self.previous().type in {
                TokenType.NEWLINE,
                TokenType.SEMICOLON,
            }:
                return

            if self.peek().type in {
                TokenType.LET,
                TokenType.CONST,
                TokenType.IF,
                TokenType.FOR,
                TokenType.WHILE,
                TokenType.RETURN,
            }:
                return

            self.advance()

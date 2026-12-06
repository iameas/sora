
from __future__ import annotations

from dataclasses import dataclass

from sora.lexer import Token


# Source Location

@dataclass(frozen=True)
class SourceLocation:
    line: int
    column: int


# AST Node Foundation

@dataclass(kw_only=True)
class ASTNode:
    location: SourceLocation | None = None


@dataclass
class Expression(ASTNode):
    pass


@dataclass
class Statement(ASTNode):
    pass


# Program

@dataclass
class Program(ASTNode):
    statements: list[Statement]


# Expression

@dataclass
class Literal(Expression):
    value: object


@dataclass
class Identifier(Expression):
    name: str


@dataclass
class BinaryExpression(Expression):
    left: Expression
    operator: Token
    right: Expression


@dataclass
class UnaryExpression(Expression):
    operator: Token
    operand: Expression


# Statement

@dataclass
class VariableDeclaration(Statement):
    name: str
    declared_type: str | None
    initializer: Expression
    is_constant: bool


@dataclass
class ExpressionStatement(Statement):
    expression: Expression


@dataclass
class ShowStatement(Statement):
    arguments: list[Expression]


@dataclass
class AssignmentStatement(Statement):
    target: Identifier
    value: Expression


from __future__ import annotations

from dataclasses import dataclass

from sora.ast import (
    BinaryExpression,
    ExpressionStatement,
    Identifier,
    Literal,
    Program,
    ShowStatement,
    UnaryExpression,
    VariableDeclaration,
)
from sora.lexer import TokenType
from sora.symbol_table import Symbol, SymbolTable
from sora.visitor import ASTVisitor


# SEMANTIC ERROR

@dataclass(frozen=True)
class SemanticError:
    message: str
    line: int
    column: int


# SEMANTIC ANALYZER

class SemanticAnalyzer(ASTVisitor):
    NUMERIC_TYPES = {
        "Int",
        "Int8",
        "Int16",
        "Int32",
        "Int64",
        "UInt",
        "Float32",
        "Float64",
    }

    def __init__(self) -> None:
        self.symbols = SymbolTable()
        self.errors: list[SemanticError] = []

    # ANALYZE PROGRAM

    def analyze(self, program: Program) -> list[SemanticError]:
        self.errors.clear()
        self.symbols.clear()

        self.visit(program)

        return self.errors

    # ERROR REPORTING

    def report_error(self, node: object, message: str) -> None:
        location = getattr(node, "location", None)

        line = location.line if location else 0
        column = location.column if location else 0

        self.errors.append(
            SemanticError(message, line, column)
        )

    # TYPE INFERENCE

    def infer_type(self, expression: object) -> str | None:
        if isinstance(expression, Literal):
            if isinstance(expression.value, bool):
                return "Bool"

            if isinstance(expression.value, int):
                return "Int"

            if isinstance(expression.value, float):
                return "Float64"

            if isinstance(expression.value, str):
                return "String"

            if expression.value is None:
                return "Null"

        if isinstance(expression, Identifier):
            symbol = self.symbols.lookup(expression.name)

            if symbol is None:
                return None

            return symbol.type_name

        if isinstance(expression, UnaryExpression):
            operand_type = self.infer_type(expression.operand)

            if operand_type is None:
                return None

            if expression.operator.type == TokenType.NOT:
                if operand_type == "Bool":
                    return "Bool"

                self.report_error(
                    expression,
                    "The 'not' operator requires a Bool operand.",
                )
                return None

            if expression.operator.type in {
                TokenType.MINUS,
                TokenType.PLUS,
            }:
                if operand_type in self.NUMERIC_TYPES:
                    return operand_type

                self.report_error(
                    expression,
                    "Unary arithmetic operators require numeric operands.",
                )
                return None

        if isinstance(expression, BinaryExpression):
            left_type = self.infer_type(expression.left)
            right_type = self.infer_type(expression.right)

            if left_type is None or right_type is None:
                return None

            operator = expression.operator.type

            arithmetic_operators = {
                TokenType.PLUS,
                TokenType.MINUS,
                TokenType.STAR,
                TokenType.SLASH,
                TokenType.PERCENT,
                TokenType.POWER,
            }

            comparison_operators = {
                TokenType.GREATER,
                TokenType.GREATER_EQUAL,
                TokenType.LESS,
                TokenType.LESS_EQUAL,
            }

            equality_operators = {
                TokenType.EQUAL,
                TokenType.NOT_EQUAL,
            }

            if operator in arithmetic_operators:
                if operator == TokenType.PLUS and (
                    left_type == right_type == "String"
                ):
                    return "String"

                if (
                    left_type in self.NUMERIC_TYPES
                    and right_type in self.NUMERIC_TYPES
                ):
                    if left_type == right_type:
                        return left_type

                    if (
                        "Float64" in {left_type, right_type}
                        or "Float32" in {left_type, right_type}
                    ):
                        return "Float64"

                    return "Int"

                self.report_error(
                    expression,
                    (
                        f"Operator '{expression.operator.lexeme}' "
                        f"cannot be used with {left_type} and {right_type}."
                    ),
                )
                return None

            if operator in comparison_operators:
                if (
                    left_type == right_type
                    or (
                        left_type in self.NUMERIC_TYPES
                        and right_type in self.NUMERIC_TYPES
                    )
                ):
                    return "Bool"

                self.report_error(
                    expression,
                    "Comparison requires compatible operand types.",
                )
                return None

            if operator in equality_operators:
                if (
                    left_type == right_type
                    or (
                        left_type in self.NUMERIC_TYPES
                        and right_type in self.NUMERIC_TYPES
                    )
                ):
                    return "Bool"

                self.report_error(
                    expression,
                    "Equality comparison requires compatible operand types.",
                )
                return None

            if operator in {
                TokenType.AND,
                TokenType.OR,
            }:
                if left_type == right_type == "Bool":
                    return "Bool"

                self.report_error(
                    expression,
                    "Logical operators require Bool operands.",
                )
                return None

            if operator in {
                TokenType.RANGE,
                TokenType.RANGE_INCLUSIVE,
            }:
                if (
                    left_type in self.NUMERIC_TYPES
                    and right_type in self.NUMERIC_TYPES
                ):
                    return "Range"

                self.report_error(
                    expression,
                    "Range operators require numeric operands.",
                )
                return None

        return None

    # PROGRAM

    def visit_Program(self, node: Program) -> None:
        for statement in node.statements:
            self.visit(statement)

    # VARIABLE DECLARATION

    def visit_VariableDeclaration(
        self,
        node: VariableDeclaration,
    ) -> None:
        errors_before_initializer = len(self.errors)

        # Visit the complete expression tree so that identifiers
        # inside compound expressions are also checked.
        self.visit(node.initializer)

        initializer_type = self.infer_type(node.initializer)

        if initializer_type is None:
            if (
                node.declared_type is None
                and len(self.errors) == errors_before_initializer
            ):
                self.report_error(
                    node,
                    f"Cannot determine the type of variable '{node.name}'.",
                )

        if node.declared_type is not None:
            variable_type = node.declared_type

            if (
                initializer_type is not None
                and initializer_type != variable_type
            ):
                self.report_error(
                    node,
                    (
                        f"Type mismatch: variable '{node.name}' "
                        f"expects {variable_type}, "
                        f"but received {initializer_type}."
                    ),
                )
        else:
            variable_type = initializer_type

        symbol = Symbol(
            name=node.name,
            type_name=variable_type,
            is_constant=node.is_constant,
        )

        if not self.symbols.define(symbol):
            self.report_error(
                node,
                f"Variable '{node.name}' is already declared.",
            )

    # IDENTIFIER

    def visit_Identifier(self, node: Identifier) -> None:
        if self.symbols.lookup(node.name) is None:
            self.report_error(
                node,
                f"Undefined variable '{node.name}'.",
            )

    # EXPRESSIONS

    def visit_Literal(self, node: Literal) -> None:
        return None

    def visit_BinaryExpression(
        self,
        node: BinaryExpression,
    ) -> None:
        self.visit(node.left)
        self.visit(node.right)

    def visit_UnaryExpression(
        self,
        node: UnaryExpression,
    ) -> None:
        self.visit(node.operand)

    # STATEMENTS

    def visit_ExpressionStatement(
        self,
        node: ExpressionStatement,
    ) -> None:
        self.visit(node.expression)

    def visit_ShowStatement(
        self,
        node: ShowStatement,
    ) -> None:
        for argument in node.arguments:
            self.visit(argument)

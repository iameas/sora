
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
    UnaryExpression,
    VariableDeclaration,
)
from sora.lexer import TokenType
from sora.symbol_table import Symbol, SymbolTable
from sora.type_checker import TypeChecker
from sora.types import canonicalize_type_name
from sora.visitor import ASTVisitor


@dataclass(frozen=True)
class SemanticError:
    message: str
    line: int
    column: int


class SemanticAnalyzer(ASTVisitor):

    def __init__(self) -> None:
        self.symbols = SymbolTable()
        self.errors: list[SemanticError] = []
        self.type_checker = TypeChecker()

    # PROGRAM ANALYSIS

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

            operator = expression.operator.type

            if operator == TokenType.NOT:

                if self.type_checker.supports_logical_operations(
                    operand_type
                ):
                    return "Bool"

                self.report_error(
                    expression,
                    "The 'not' operator requires a Bool operand.",
                )
                return None

            if operator in {
                TokenType.MINUS,
                TokenType.PLUS,
            }:

                if self.type_checker.supports_arithmetic(
                    operand_type
                ):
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

            # ARITHMETIC

            if operator in arithmetic_operators:

                if (
                    operator == TokenType.PLUS
                    and left_type == "String"
                    and right_type == "String"
                ):
                    return "String"

                common_type = (
                    self.type_checker.common_numeric_type(
                        left_type,
                        right_type,
                    )
                )

                if common_type is not None:
                    return common_type

                self.report_error(
                    expression,
                    (
                        f"Operator '{expression.operator.lexeme}' "
                        f"cannot be used with {left_type} and {right_type}."
                    ),
                )
                return None

            # ORDERING COMPARISONS

            if operator in comparison_operators:

                if (
                    left_type == right_type
                    and self.type_checker.supports_ordering(left_type)
                ):
                    return "Bool"

                if (
                    self.type_checker.is_valid_type(left_type)
                    and self.type_checker.is_valid_type(right_type)
                    and self.type_checker.common_numeric_type(
                        left_type,
                        right_type,
                    ) is not None
                ):
                    return "Bool"

                self.report_error(
                    expression,
                    "Comparison requires compatible ordered operand types.",
                )
                return None

            # EQUALITY COMPARISONS

            if operator in equality_operators:

                if (
                    left_type == right_type
                    and self.type_checker.supports_equality(left_type)
                ):
                    return "Bool"

                if (
                    self.type_checker.common_numeric_type(
                        left_type,
                        right_type,
                    ) is not None
                ):
                    return "Bool"

                self.report_error(
                    expression,
                    "Equality comparison requires compatible operand types.",
                )
                return None

            # LOGICAL OPERATIONS

            if operator in {
                TokenType.AND,
                TokenType.OR,
            }:

                if (
                    self.type_checker.supports_logical_operations(
                        left_type
                    )
                    and self.type_checker.supports_logical_operations(
                        right_type
                    )
                ):
                    return "Bool"

                self.report_error(
                    expression,
                    "Logical operators require Bool operands.",
                )
                return None

            # RANGE OPERATIONS

            if operator in {
                TokenType.RANGE,
                TokenType.RANGE_INCLUSIVE,
            }:

                if (
                    self.type_checker.is_numeric(left_type)
                    and self.type_checker.is_numeric(right_type)
                ):
                    return "Range"

                self.report_error(
                    expression,
                    "Range operators require numeric operands.",
                )
                return None

        return None

    # PROGRAM VISITOR

    def visit_Program(self, node: Program) -> None:
        for statement in node.statements:
            self.visit(statement)

    # VARIABLE DECLARATIONS

    def visit_VariableDeclaration(
    self,
    node: VariableDeclaration,
    ) -> None:

        errors_before_initializer = len(self.errors)

        self.visit(node.initializer)

        initializer_type = self.infer_type(node.initializer)

        declared_type = node.declared_type

        if declared_type is not None:

            canonical_type = canonicalize_type_name(declared_type)

            if canonical_type is None:
                self.report_error(
                    node,
                    f"Unknown type '{declared_type}'.",
                )

                variable_type = None

            else:
                variable_type = canonical_type

                if (
                    initializer_type is not None
                    and not self.type_checker.can_assign(
                        canonical_type,
                        initializer_type,
                    )
                ):
                    self.report_error(
                        node,
                        (
                            f"Type mismatch: variable '{node.name}' "
                            f"expects {canonical_type}, "
                            f"but received {initializer_type}."
                        ),
                    )

        else:
            variable_type = initializer_type

            if (
                initializer_type is None
                and len(self.errors) == errors_before_initializer
            ):
                self.report_error(
                    node,
                    f"Cannot determine the type of variable '{node.name}'.",
                )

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
    
    # VARIABLE REASSIGNMENT

    def visit_AssignmentStatement(
        self,
        node: AssignmentStatement,
    ) -> None:
        # Resolve the existing variable without visiting the target first;
        # this prevents duplicate undefined-variable diagnostics.
        
        symbol = self.symbols.lookup(node.target.name)

        if symbol is None:
            self.report_error(
                node.target,
                f"Undefined variable '{node.target.name}'.",
            )
            self.visit(node.value)
            return

        if symbol.is_constant:
            self.report_error(
                node,
                f"Cannot reassign constant '{node.target.name}'.",
            )
            self.visit(node.value)
            return

        self.visit(node.value)
        value_type = self.infer_type(node.value)

        # Do not issue a second type error when the right-hand expression
        # already produced a semantic error of its own.
        if value_type is None:
            return

        if symbol.type_name is None:
            self.report_error(
                node,
                f"Cannot determine the established type of variable '{node.target.name}'.",
            )
            return

        # Reassignment preserves the variable's established type exactly.
        # For example, 30 is Int, while "30" is String.
        if value_type != symbol.type_name:
            self.report_error(
                node,
                (
                    f"Type mismatch: variable '{node.target.name}' "
                    f"has type {symbol.type_name}, "
                    f"but received {value_type}."
                ),
            )

    # IDENTIFIERS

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

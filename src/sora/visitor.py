
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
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


class ASTVisitor:
    """Base visitor for traversing Sora AST nodes."""

    def visit(self, node: object) -> object:
        method_name = f"visit_{type(node).__name__}"
        method = getattr(self, method_name, self.generic_visit)
        return method(node)

    def generic_visit(self, node: object) -> object:
        raise NotImplementedError(
            f"No visitor method defined for {type(node).__name__}"
        )

    def visit_Program(self, node: Program) -> object:
        for statement in node.statements:
            self.visit(statement)

        return None

    def visit_Literal(self, node: Literal) -> object:
        return None

    def visit_Identifier(self, node: Identifier) -> object:
        return None

    def visit_VariableDeclaration(
        self,
        node: VariableDeclaration,
    ) -> object:
        if node.initializer is not None:
            self.visit(node.initializer)

        return None

    def visit_ExpressionStatement(
        self,
        node: ExpressionStatement,
    ) -> object:
        self.visit(node.expression)
        return None

    def visit_ShowStatement(
        self,
        node: ShowStatement,
    ) -> object:
        for argument in node.arguments:
            self.visit(argument)

        return None

    def visit_BinaryExpression(
        self,
        node: BinaryExpression,
    ) -> object:
        self.visit(node.left)
        self.visit(node.right)
        return None

    def visit_UnaryExpression(
        self,
        node: UnaryExpression,
    ) -> object:
        self.visit(node.operand)
        return None

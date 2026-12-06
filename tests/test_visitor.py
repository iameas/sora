
from sora.ast import (
    BinaryExpression,
    Identifier,
    Literal,
    Program,
    ShowStatement,
    SourceLocation,
    UnaryExpression,
    VariableDeclaration,
)
from sora.lexer import Lexer
from sora.parser_2 import Parser
from sora.visitor import ASTVisitor


class RecordingVisitor(ASTVisitor):
    """Visitor that records every AST node it visits."""

    def __init__(self):
        self.visited = []

    def generic_visit(self, node):
        self.visited.append(type(node).__name__)
        return super().generic_visit(node)

    def visit_Program(self, node):
        self.visited.append("Program")

        for statement in node.statements:
            self.visit(statement)

    def visit_Literal(self, node):
        self.visited.append("Literal")

    def visit_Identifier(self, node):
        self.visited.append("Identifier")

    def visit_VariableDeclaration(self, node):
        self.visited.append("VariableDeclaration")
        self.visit(node.initializer)

    def visit_ShowStatement(self, node):
        self.visited.append("ShowStatement")

        for argument in node.arguments:
            self.visit(argument)

    def visit_BinaryExpression(self, node):
        self.visited.append("BinaryExpression")
        self.visit(node.left)
        self.visit(node.right)

    def visit_UnaryExpression(self, node):
        self.visited.append("UnaryExpression")
        self.visit(node.operand)


def parse_source(source):
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert not lexer.errors, lexer.errors

    parser = Parser(tokens)
    program = parser.parse()

    assert not parser.errors, parser.errors

    return program


def test_visitor_traverses_program():
    program = parse_source("let age = 25")

    visitor = RecordingVisitor()
    visitor.visit(program)

    assert visitor.visited == [
        "Program",
        "VariableDeclaration",
        "Literal",
    ]


def test_visitor_traverses_binary_expression():
    program = parse_source("let total = 10 + 5")

    visitor = RecordingVisitor()
    visitor.visit(program)

    assert visitor.visited == [
        "Program",
        "VariableDeclaration",
        "BinaryExpression",
        "Literal",
        "Literal",
    ]


def test_visitor_traverses_show_statement():
    program = parse_source('show("Hello")')

    visitor = RecordingVisitor()
    visitor.visit(program)

    assert visitor.visited == [
        "Program",
        "ShowStatement",
        "Literal",
    ]


def test_visitor_traverses_unary_expression():
    program = parse_source("let result = -5")

    visitor = RecordingVisitor()
    visitor.visit(program)

    assert visitor.visited == [
        "Program",
        "VariableDeclaration",
        "UnaryExpression",
        "Literal",
    ]


def test_visitor_traverses_identifier():
    program = parse_source("let result = age")

    visitor = RecordingVisitor()
    visitor.visit(program)

    assert visitor.visited == [
        "Program",
        "VariableDeclaration",
        "Identifier",
    ]


def test_visitor_handles_multiple_statements():
    program = parse_source(
        "let age = 25\n"
        "let score = 90"
    )

    visitor = RecordingVisitor()
    visitor.visit(program)

    assert visitor.visited == [
        "Program",
        "VariableDeclaration",
        "Literal",
        "VariableDeclaration",
        "Literal",
    ]

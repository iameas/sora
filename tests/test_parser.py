from sora.parser import BinaryExpression, UnaryExpression

from sora.lexer import Lexer, TokenType
from sora.lexer import Lexer
from sora.parser import (
    AssignmentStatement,
    ExpressionStatement,
    Identifier,
    Literal,
    Parser,
    ShowStatement,
    VariableDeclaration,
)


def parse_source(source: str):
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert not lexer.errors, lexer.errors

    parser = Parser(tokens)
    program = parser.parse()

    return parser, program


def test_hello_world_statement():
    parser, program = parse_source('show("Hello, World!")')

    assert not parser.errors
    assert len(program.statements) == 1

    statement = program.statements[0]

    assert isinstance(statement, ShowStatement)
    assert len(statement.arguments) == 1
    assert isinstance(statement.arguments[0], Literal)
    assert statement.arguments[0].value == "Hello, World!"


def test_variable_declaration_with_type():
    parser, program = parse_source("let age: Int = 25")

    assert not parser.errors

    declaration = program.statements[0]

    assert isinstance(declaration, VariableDeclaration)
    assert declaration.name == "age"
    assert declaration.declared_type == "Int"
    assert declaration.initializer.value == 25
    assert declaration.is_constant is False


def test_variable_declaration_with_type_inference():
    parser, program = parse_source("let age = 25")

    assert not parser.errors

    declaration = program.statements[0]

    assert isinstance(declaration, VariableDeclaration)
    assert declaration.name == "age"
    assert declaration.declared_type is None
    assert declaration.initializer.value == 25


def test_constant_declaration():
    parser, program = parse_source('const name = "Sora"')

    assert not parser.errors

    declaration = program.statements[0]

    assert isinstance(declaration, VariableDeclaration)
    assert declaration.name == "name"
    assert declaration.initializer.value == "Sora"
    assert declaration.is_constant is True


def test_boolean_declaration():
    parser, program = parse_source("let active = true")

    assert not parser.errors

    declaration = program.statements[0]

    assert declaration.initializer.value is True


def test_identifier_expression():
    parser, program = parse_source("age")

    assert not parser.errors

    statement = program.statements[0]

    assert isinstance(statement, ExpressionStatement)
    assert isinstance(statement.expression, Identifier)
    assert statement.expression.name == "age"
    
def test_addition_expression():
    parser, program = parse_source("let result = 2 + 3")

    assert not parser.errors

    expression = program.statements[0].initializer

    assert isinstance(expression, BinaryExpression)
    assert expression.operator.type == TokenType.PLUS
    assert expression.left.value == 2
    assert expression.right.value == 3


def test_operator_precedence():
    parser, program = parse_source("let result = 2 + 3 * 4")

    assert not parser.errors

    expression = program.statements[0].initializer

    assert isinstance(expression, BinaryExpression)
    assert expression.operator.type == TokenType.PLUS
    assert expression.left.value == 2

    multiplication = expression.right

    assert isinstance(multiplication, BinaryExpression)
    assert multiplication.operator.type == TokenType.STAR


def test_parenthesised_expression():
    parser, program = parse_source("let result = (2 + 3) * 4")

    assert not parser.errors

    expression = program.statements[0].initializer

    assert expression.operator.type == TokenType.STAR
    assert expression.left.operator.type == TokenType.PLUS


def test_exponentiation():
    parser, program = parse_source("let result = 2 ^ 3")

    assert not parser.errors

    expression = program.statements[0].initializer

    assert isinstance(expression, BinaryExpression)
    assert expression.operator.type == TokenType.POWER


def test_exponentiation_is_right_associative():
    parser, program = parse_source("let result = 2 ^ 3 ^ 2")

    assert not parser.errors

    expression = program.statements[0].initializer

    assert expression.operator.type == TokenType.POWER
    assert expression.right.operator.type == TokenType.POWER


def test_unary_expression():
    parser, program = parse_source("let result = -5")

    assert not parser.errors

    expression = program.statements[0].initializer

    assert isinstance(expression, UnaryExpression)
    assert expression.operator.type == TokenType.MINUS


def test_comparison_expression():
    parser, program = parse_source("let result = 10 >= 5")

    assert not parser.errors

    expression = program.statements[0].initializer

    assert isinstance(expression, BinaryExpression)
    assert expression.operator.type == TokenType.GREATER_EQUAL


def test_logical_expression():
    parser, program = parse_source("let result = true and false")

    assert not parser.errors

    expression = program.statements[0].initializer

    assert isinstance(expression, BinaryExpression)
    assert expression.operator.type == TokenType.AND


def test_multiple_declarations():
    parser, program = parse_source(
        'let age = 25\n'
        'let name = "Sora"\n'
        'let active = true'
    )

    assert not parser.errors
    assert len(program.statements) == 3

    assert program.statements[0].name == "age"
    assert program.statements[1].name == "name"
    assert program.statements[2].name == "active"


def test_missing_variable_initializer():
    parser, program = parse_source("let age: Int")

    assert parser.errors
    assert len(program.statements) == 0


def test_show_multiple_arguments():
    parser, program = parse_source("show(25, true, 'A')")

    assert not parser.errors

    statement = program.statements[0]

    assert isinstance(statement, ShowStatement)
    assert len(statement.arguments) == 3


def test_variable_declaration_source_location():
    parser, program = parse_source("let age = 25")

    declaration = program.statements[0]

    assert declaration.location is not None
    assert declaration.location.line == 1
    assert declaration.location.column == 5


def test_literal_source_location():
    parser, program = parse_source("let age = 25")

    declaration = program.statements[0]
    literal = declaration.initializer

    assert literal.location is not None
    assert literal.location.line == 1
    assert literal.location.column == 11


def test_binary_expression_source_location():
    parser, program = parse_source("let total = 10 + 5")

    declaration = program.statements[0]
    expression = declaration.initializer

    assert expression.location is not None
    assert expression.location.line == 1
    assert expression.location.column == 16


def test_show_statement_source_location():
    parser, program = parse_source('show("Hello")')

    statement = program.statements[0]

    assert statement.location is not None
    assert statement.location.line == 1
    assert statement.location.column == 1


def test_multiline_source_location():
    source = (
        "let age = 25\n"
        "let total = 10 + 5"
    )

    parser, program = parse_source(source)

    second_declaration = program.statements[1]

    assert second_declaration.location is not None
    assert second_declaration.location.line == 2
    assert second_declaration.location.column == 5



def test_variable_reassignment_with_integer_literal():
    parser, program = parse_source(
        "let age = 25\n"
        "age = 30"
    )

    assert not parser.errors
    assert len(program.statements) == 2

    assignment = program.statements[1]

    assert isinstance(assignment, AssignmentStatement)
    assert isinstance(assignment.target, Identifier)
    assert assignment.target.name == "age"
    assert isinstance(assignment.value, Literal)
    assert assignment.value.value == 30
    assert isinstance(assignment.value.value, int)


def test_variable_reassignment_with_string_literal():
    parser, program = parse_source(
        'let age = "25"\n'
        'age = "30"'
    )

    assert not parser.errors
    assert len(program.statements) == 2

    assignment = program.statements[1]

    assert isinstance(assignment, AssignmentStatement)
    assert assignment.target.name == "age"
    assert isinstance(assignment.value, Literal)
    assert assignment.value.value == "30"
    assert isinstance(assignment.value.value, str)


def test_assignment_statement_source_location():
    parser, program = parse_source(
        "let age = 25\n"
        "age = 30"
    )

    assignment = program.statements[1]

    assert assignment.location is not None
    assert assignment.location.line == 2
    assert assignment.location.column == 1



from sora.compiler import compile_source
from sora.ast import BinaryExpression, ShowStatement, VariableDeclaration
from sora.lexer import TokenType


def test_compile_canonical_sora_source():
    result = compile_source(
        "let age: Int = 25\n"
        "let total = 10 + 5\n"
        "show(age, total)"
    )

    assert result.success
    assert result.program is not None
    assert len(result.program.statements) == 3


def test_compile_type_alias_and_number_words():
    result = compile_source(
        "let age: Integer = twenty five\n"
        "show(age)"
    )

    assert result.success
    assert result.program is not None

    declaration = result.program.statements[0]

    assert isinstance(declaration, VariableDeclaration)
    assert declaration.declared_type == "Int"
    assert declaration.initializer.value == 25


def test_compile_word_based_arithmetic():
    result = compile_source(
        "let total = ten plus five\n"
        "show(total)"
    )

    assert result.success
    assert result.program is not None

    declaration = result.program.statements[0]
    expression = declaration.initializer

    assert isinstance(expression, BinaryExpression)
    assert expression.operator.type == TokenType.PLUS
    assert expression.left.value == 10
    assert expression.right.value == 5


def test_compile_show_statement():
    result = compile_source('show("Hello, Sora!")')

    assert result.success
    assert result.program is not None
    assert isinstance(result.program.statements[0], ShowStatement)


def test_compile_preserves_operator_identifiers_and_strings():
    source = (
        "let plus = 10\n"
        'let message = "ten plus five"\n'
        "show(plus, message)"
    )

    result = compile_source(source)

    assert result.success
    assert result.program is not None
    assert result.normalized_source == source


def test_compile_reports_semantic_type_mismatch():
    result = compile_source(
        'let age: Integer = "twenty five"'
    )

    assert not result.success
    assert len(result.semantic_errors) == 1
    assert "Type mismatch" in result.semantic_errors[0].message


def test_compile_reports_parser_errors():
    result = compile_source("let age =")

    assert not result.success
    assert result.parser_errors
    assert not result.semantic_errors


def test_compile_reports_lexer_errors():
    result = compile_source("let age = @")

    assert not result.success
    assert result.lexer_errors
    assert result.program is None


def test_compile_type_first_declaration():
    result = compile_source(
        "let age = Int: 25\n"
        "show(age)"
    )

    assert result.success
    assert result.program is not None

    declaration = result.program.statements[0]

    assert isinstance(declaration, VariableDeclaration)
    assert declaration.name == "age"
    assert declaration.declared_type == "Int"
    assert declaration.initializer.value == 25


def test_compile_type_first_declaration_with_aliases():
    result = compile_source(
        "let age = Integer: twenty five\n"
        "show(age)"
    )

    assert result.success
    assert result.program is not None

    declaration = result.program.statements[0]

    assert isinstance(declaration, VariableDeclaration)
    assert declaration.declared_type == "Int"
    assert declaration.initializer.value == 25


def test_type_first_declaration_reports_type_mismatch():
    result = compile_source(
        'let age = Integer: "twenty five"'
    )

    assert not result.success
    assert len(result.semantic_errors) == 1
    assert "Type mismatch" in result.semantic_errors[0].message


def test_type_first_constant_declaration():
    result = compile_source(
        "const age = Integer: twenty five"
    )

    assert result.success
    assert result.program is not None

    declaration = result.program.statements[0]

    assert declaration.is_constant is True
    assert declaration.declared_type == "Int"

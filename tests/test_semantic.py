
from sora.lexer import Lexer
from sora.parser import Parser
from sora.semantic import SemanticAnalyzer


def analyze_source(source):
    lexer = Lexer(source)
    tokens = lexer.tokenize()

    assert not lexer.errors, lexer.errors

    parser = Parser(tokens)
    program = parser.parse()

    assert not parser.errors, parser.errors

    analyzer = SemanticAnalyzer()
    errors = analyzer.analyze(program)

    return analyzer, errors


def test_valid_integer_declaration():
    analyzer, errors = analyze_source("let age: Int = 25")

    assert errors == []
    assert analyzer.symbols.lookup("age").type_name == "Int"


def test_valid_inferred_declaration():
    analyzer, errors = analyze_source('let name = "ThankGod"')

    assert errors == []
    assert analyzer.symbols.lookup("name").type_name == "String"


def test_valid_boolean_declaration():
    analyzer, errors = analyze_source("let active = true")

    assert errors == []
    assert analyzer.symbols.lookup("active").type_name == "Bool"


def test_duplicate_variable_declaration():
    analyzer, errors = analyze_source(
        "let age = 25\n"
        "let age = 30"
    )

    assert len(errors) == 1
    assert "already declared" in errors[0].message


def test_type_mismatch():
    analyzer, errors = analyze_source('let age: Int = "Twenty"')

    assert len(errors) == 1
    assert "Type mismatch" in errors[0].message


def test_undefined_variable():
    analyzer, errors = analyze_source("show(age)")

    assert len(errors) == 1
    assert "Undefined variable" in errors[0].message


def test_valid_identifier_reference():
    analyzer, errors = analyze_source(
        "let age = 25\n"
        "show(age)"
    )

    assert errors == []


def test_constant_declaration():
    analyzer, errors = analyze_source("const PI = 3.14")

    assert errors == []
    assert analyzer.symbols.lookup("PI").is_constant is True


def test_arithmetic_expression_type():
    analyzer, errors = analyze_source("let total = 10 + 5")

    assert errors == []
    assert analyzer.symbols.lookup("total").type_name == "Int"


def test_string_expression_type():
    analyzer, errors = analyze_source(
        'let greeting = "Hello" + " World"'
    )

    assert errors == []
    assert analyzer.symbols.lookup("greeting").type_name == "String"


def test_invalid_string_integer_addition():
    analyzer, errors = analyze_source(
        'let result = 25 + "Hello"'
    )

    assert len(errors) == 1
    assert "cannot be used" in errors[0].message


def test_valid_string_concatenation():
    analyzer, errors = analyze_source(
        'let result = "Hello" + " World"'
    )

    assert errors == []
    assert analyzer.symbols.lookup("result").type_name == "String"


def test_valid_numeric_addition():
    analyzer, errors = analyze_source(
        "let result = 25 + 10"
    )

    assert errors == []
    assert analyzer.symbols.lookup("result").type_name == "Int"


def test_invalid_logical_operation():
    analyzer, errors = analyze_source(
        "let result = 25 and 10"
    )

    assert len(errors) == 1
    assert "Bool operands" in errors[0].message


def test_valid_logical_operation():
    analyzer, errors = analyze_source(
        "let result = true and false"
    )

    assert errors == []
    assert analyzer.symbols.lookup("result").type_name == "Bool"


def test_invalid_unary_operation():
    analyzer, errors = analyze_source(
        'let result = -"Hello"'
    )

    assert len(errors) == 1
    assert "numeric operands" in errors[0].message


def test_valid_comparison():
    analyzer, errors = analyze_source(
        "let result = 25 > 10"
    )

    assert errors == []
    assert analyzer.symbols.lookup("result").type_name == "Bool"


def test_valid_range_expression():
    analyzer, errors = analyze_source(
        "let numbers = 1..10"
    )

    assert errors == []
    assert analyzer.symbols.lookup("numbers").type_name == "Range"

# VARIABLE REASSIGNMENT

def test_valid_integer_reassignment():
    analyzer, errors = analyze_source(
        "let age = 25\n"
        "age = 30"
    )

    assert errors == []
    assert analyzer.symbols.lookup("age").type_name == "Int"


def test_invalid_integer_to_string_reassignment():
    analyzer, errors = analyze_source(
        'let age = 25\n'
        'age = "30"'
    )

    assert len(errors) == 1
    assert "expects" not in errors[0].message
    assert "has type Int" in errors[0].message
    assert "received String" in errors[0].message


def test_valid_string_reassignment():
    analyzer, errors = analyze_source(
        'let age = "25"\n'
        'age = "30"'
    )

    assert errors == []
    assert analyzer.symbols.lookup("age").type_name == "String"


def test_invalid_string_to_integer_reassignment():
    analyzer, errors = analyze_source(
        'let age = "25"\n'
        'age = 30'
    )

    assert len(errors) == 1
    assert "has type String" in errors[0].message
    assert "received Int" in errors[0].message


def test_constant_cannot_be_reassigned():
    analyzer, errors = analyze_source(
        "const age = 25\n"
        "age = 30"
    )

    assert len(errors) == 1
    assert "Cannot reassign constant 'age'" in errors[0].message


def test_undefined_variable_cannot_be_reassigned():
    analyzer, errors = analyze_source("age = 30")

    assert len(errors) == 1
    assert "Undefined variable 'age'" in errors[0].message


def test_integer_cannot_be_reassigned_float():
    analyzer, errors = analyze_source(
        "let age = 25\n"
        "age = 25.5"
    )

    assert len(errors) == 1
    assert "has type Int" in errors[0].message
    assert "received Float64" in errors[0].message


def test_reassignment_does_not_change_variable_type():
    analyzer, errors = analyze_source(
        "let age = 25\n"
        "age = 30"
    )

    assert errors == []
    assert analyzer.symbols.lookup("age").type_name == "Int"

from sora.type_checker import TypeChecker


def test_same_type():
    assert TypeChecker.is_same_type("Int", "Int")
    assert not TypeChecker.is_same_type("Int", "String")


def test_valid_type():
    assert TypeChecker.is_valid_type("Int")
    assert TypeChecker.is_valid_type("String")
    assert not TypeChecker.is_valid_type("Unknown")


def test_exact_type_assignment():
    assert TypeChecker.can_assign("Int", "Int")
    assert TypeChecker.can_assign("String", "String")


def test_invalid_assignment():
    assert not TypeChecker.can_assign("Int", "String")
    assert not TypeChecker.can_assign("String", "Int")


def test_null_assignment():
    assert not TypeChecker.can_assign("String", "Null")
    assert not TypeChecker.can_assign("Int", "Null")


def test_numeric_conversion():
    assert TypeChecker.can_convert("Int", "Float64")
    assert TypeChecker.can_convert("Float32", "Float64")
    assert not TypeChecker.can_convert("String", "Int")


def test_common_numeric_type():
    assert TypeChecker.common_numeric_type("Int", "Int") == "Int"
    assert TypeChecker.common_numeric_type("Int", "Float64") == "Float64"
    assert TypeChecker.common_numeric_type("Float32", "Float64") == "Float64"
    assert TypeChecker.common_numeric_type("Int16", "Int32") == "Int"


def test_invalid_common_numeric_type():
    assert TypeChecker.common_numeric_type("String", "Int") is None
    assert TypeChecker.common_numeric_type("Bool", "Bool") is None


def test_arithmetic_support():
    assert TypeChecker.supports_arithmetic("Int")
    assert TypeChecker.supports_arithmetic("Float64")
    assert not TypeChecker.supports_arithmetic("String")


def test_ordering_support():
    assert TypeChecker.supports_ordering("Int")
    assert TypeChecker.supports_ordering("String")
    assert not TypeChecker.supports_ordering("Bool")


def test_equality_support():
    assert TypeChecker.supports_equality("Int")
    assert TypeChecker.supports_equality("String")
    assert not TypeChecker.supports_equality("Unknown")


def test_logical_support():
    assert TypeChecker.supports_logical_operations("Bool")
    assert not TypeChecker.supports_logical_operations("Int")


def test_integer_and_float_detection():
    assert TypeChecker.is_integer("Int")
    assert TypeChecker.is_integer("Int32")
    assert not TypeChecker.is_integer("Float64")

    assert TypeChecker.is_float("Float32")
    assert TypeChecker.is_float("Float64")
    assert not TypeChecker.is_float("Int")

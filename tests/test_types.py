
from sora.types import (
    BUILTIN_TYPES,
    TypeCategory,
    get_builtin_type,
    is_builtin_type,
    is_numeric_type,
    is_integer_type,
    is_float_type,
)


def test_builtin_types_exist():
    expected_types = {
        "Int",
        "Int8",
        "Int16",
        "Int32",
        "Int64",
        "UInt",
        "Float32",
        "Float64",
        "Byte",
        "String",
        "Char",
        "Bool",
        "Void",
        "Null",
        "Range",
    }

    assert set(BUILTIN_TYPES.keys()) == expected_types


def test_get_builtin_type():
    sora_type = get_builtin_type("Int")

    assert sora_type is not None
    assert sora_type.name == "Int"
    assert sora_type.category == TypeCategory.INTEGER


def test_unknown_type_returns_none():
    assert get_builtin_type("UnknownType") is None


def test_is_builtin_type():
    assert is_builtin_type("String")
    assert is_builtin_type("Float64")
    assert not is_builtin_type("UnknownType")


def test_numeric_types():
    assert is_numeric_type("Int")
    assert is_numeric_type("Int32")
    assert is_numeric_type("Float32")
    assert is_numeric_type("Float64")

    assert not is_numeric_type("String")
    assert not is_numeric_type("Bool")


def test_integer_types():
    assert is_integer_type("Int")
    assert is_integer_type("Int8")
    assert is_integer_type("UInt")
    assert is_integer_type("Byte")

    assert not is_integer_type("Float64")


def test_float_types():
    assert is_float_type("Float32")
    assert is_float_type("Float64")

    assert not is_float_type("Int")


def test_integer_bit_widths():
    assert get_builtin_type("Int8").bit_width == 8
    assert get_builtin_type("Int16").bit_width == 16
    assert get_builtin_type("Int32").bit_width == 32
    assert get_builtin_type("Int64").bit_width == 64


def test_byte_is_unsigned():
    byte_type = get_builtin_type("Byte")

    assert byte_type is not None
    assert byte_type.bit_width == 8
    assert byte_type.signed is False


def test_builtin_type_is_immutable():
    sora_type = get_builtin_type("Int")

    try:
        sora_type.name = "Changed"
        assert False, "SoraType should be immutable"
    except AttributeError:
        pass

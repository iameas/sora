
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class TypeCategory(Enum):
    INTEGER = "integer"
    FLOAT = "float"
    STRING = "string"
    CHARACTER = "character"
    BOOLEAN = "boolean"
    VOID = "void"
    NULL = "null"
    RANGE = "range"
    OTHER = "other"


@dataclass(frozen=True)
class SoraType:
    name: str
    category: TypeCategory
    bit_width: int | None = None
    signed: bool | None = None

    @property
    def is_numeric(self) -> bool:
        return self.category in {
            TypeCategory.INTEGER,
            TypeCategory.FLOAT,
        }

    @property
    def is_integer(self) -> bool:
        return self.category == TypeCategory.INTEGER

    @property
    def is_float(self) -> bool:
        return self.category == TypeCategory.FLOAT


# BUILT-IN TYPE DEFINITIONS

BUILTIN_TYPES: dict[str, SoraType] = {
    "Int": SoraType(
        "Int", TypeCategory.INTEGER
    ),

    "Int8": SoraType(
        "Int8", TypeCategory.INTEGER, 8, True
    ),

    "Int16": SoraType(
        "Int16", TypeCategory.INTEGER, 16, True
    ),

    "Int32": SoraType(
        "Int32", TypeCategory.INTEGER, 32, True
    ),

    "Int64": SoraType(
        "Int64", TypeCategory.INTEGER, 64, True
    ),

    "UInt": SoraType(
        "UInt", TypeCategory.INTEGER, signed=False
    ),

    "Float32": SoraType(
        "Float32", TypeCategory.FLOAT, 32
    ),

    "Float64": SoraType(
        "Float64", TypeCategory.FLOAT, 64
    ),

    "Byte": SoraType(
        "Byte", TypeCategory.INTEGER, 8, False
    ),

    "String": SoraType(
        "String", TypeCategory.STRING
    ),

    "Char": SoraType(
        "Char", TypeCategory.CHARACTER
    ),

    "Bool": SoraType(
        "Bool", TypeCategory.BOOLEAN
    ),

    "Void": SoraType(
        "Void", TypeCategory.VOID
    ),

    "Null": SoraType(
        "Null", TypeCategory.NULL
    ),

    "Range": SoraType(
        "Range", TypeCategory.RANGE
    ),
}


# TYPE LOOKUP

def get_builtin_type(name: str) -> SoraType | None:
    return BUILTIN_TYPES.get(name)


def is_builtin_type(name: str) -> bool:
    return name in BUILTIN_TYPES


def is_numeric_type(name: str) -> bool:
    sora_type = get_builtin_type(name)

    return sora_type is not None and sora_type.is_numeric


def is_integer_type(name: str) -> bool:
    sora_type = get_builtin_type(name)

    return sora_type is not None and sora_type.is_integer


def is_float_type(name: str) -> bool:
    sora_type = get_builtin_type(name)

    return sora_type is not None and sora_type.is_float

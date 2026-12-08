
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
    "Int": SoraType("Int", TypeCategory.INTEGER),
    "Int8": SoraType("Int8", TypeCategory.INTEGER, 8, True),
    "Int16": SoraType("Int16", TypeCategory.INTEGER, 16, True),
    "Int32": SoraType("Int32", TypeCategory.INTEGER, 32, True),
    "Int64": SoraType("Int64", TypeCategory.INTEGER, 64, True),
    "UInt": SoraType("UInt", TypeCategory.INTEGER, signed=False),
    "Float32": SoraType("Float32", TypeCategory.FLOAT, 32),
    "Float64": SoraType("Float64", TypeCategory.FLOAT, 64),
    "Byte": SoraType("Byte", TypeCategory.INTEGER, 8, False),
    "String": SoraType("String", TypeCategory.STRING),
    "Char": SoraType("Char", TypeCategory.CHARACTER),
    "Bool": SoraType("Bool", TypeCategory.BOOLEAN),
    "Void": SoraType("Void", TypeCategory.VOID),
    "Null": SoraType("Null", TypeCategory.NULL),
    "Range": SoraType("Range", TypeCategory.RANGE),
}


# TYPE NAME ALIASES

TYPE_ALIASES: dict[str, str] = {
    "int": "Int",
    "integer": "Int",
    "int8": "Int8",
    "int16": "Int16",
    "int32": "Int32",
    "int64": "Int64",
    "uint": "UInt",
    "float": "Float64",
    "float32": "Float32",
    "float64": "Float64",
    "string": "String",
    "text": "String",
    "char": "Char",
    "character": "Char",
    "bool": "Bool",
    "boolean": "Bool",
    "void": "Void",
    "byte": "Byte",
    "null": "Null",
    "range": "Range",
}


def canonicalize_type_name(name: str) -> str | None:
    # Resolve a type name or alias to its canonical Sora type name.
    if not isinstance(name, str):
        return None

    return TYPE_ALIASES.get(name.strip().casefold())


# TYPE LOOKUP

def get_builtin_type(name: str) -> SoraType | None:
    canonical_name = canonicalize_type_name(name)

    if canonical_name is None:
        return None

    return BUILTIN_TYPES.get(canonical_name)


def is_builtin_type(name: str) -> bool:
    return get_builtin_type(name) is not None


def is_numeric_type(name: str) -> bool:
    sora_type = get_builtin_type(name)
    return sora_type is not None and sora_type.is_numeric


def is_integer_type(name: str) -> bool:
    sora_type = get_builtin_type(name)
    return sora_type is not None and sora_type.is_integer


def is_float_type(name: str) -> bool:
    sora_type = get_builtin_type(name)
    return sora_type is not None and sora_type.is_float

from __future__ import annotations

from sora.types import (
    canonicalize_type_name,
    get_builtin_type,
    is_numeric_type,
    is_float_type,
    is_integer_type,
)


class TypeChecker:
    # Handles type compatibility and conversion rules in Sora.

    @staticmethod
    def is_same_type(left: str, right: str) -> bool:
        left = canonicalize_type_name(left)
        right = canonicalize_type_name(right)

        return left is not None and left == right

    @staticmethod
    def is_valid_type(type_name: str) -> bool:
        return get_builtin_type(type_name) is not None

    @staticmethod
    def can_assign(
        target_type: str,
        source_type: str,
    ) -> bool:
        target_type = canonicalize_type_name(target_type)
        source_type = canonicalize_type_name(source_type)

        if target_type is None or source_type is None:
            return False

        if target_type == source_type:
            return True

        if source_type == "Null":
            return False

        return False

    @staticmethod
    def can_convert(
        source_type: str,
        target_type: str,
    ) -> bool:
        source_type = canonicalize_type_name(source_type)
        target_type = canonicalize_type_name(target_type)

        if source_type is None or target_type is None:
            return False

        if source_type == target_type:
            return True

        if (
            is_numeric_type(source_type)
            and is_numeric_type(target_type)
        ):
            return True

        return False

    @staticmethod
    def is_numeric(type_name: str) -> bool:
        return is_numeric_type(type_name)

    @staticmethod
    def common_numeric_type(
        left_type: str,
        right_type: str,
    ) -> str | None:
        left_type = canonicalize_type_name(left_type)
        right_type = canonicalize_type_name(right_type)

        if left_type is None or right_type is None:
            return None

        if not (
            is_numeric_type(left_type)
            and is_numeric_type(right_type)
        ):
            return None

        if left_type == right_type:
            return left_type

        if "Float64" in {left_type, right_type}:
            return "Float64"

        if "Float32" in {left_type, right_type}:
            return "Float64"

        return "Int"

    @staticmethod
    def supports_arithmetic(type_name: str) -> bool:
        return is_numeric_type(type_name)

    @staticmethod
    def supports_ordering(type_name: str) -> bool:
        sora_type = get_builtin_type(type_name)

        return sora_type is not None and (
            sora_type.is_numeric
            or sora_type.name in {"String", "Char"}
        )

    @staticmethod
    def supports_equality(type_name: str) -> bool:
        return TypeChecker.is_valid_type(type_name)

    @staticmethod
    def supports_logical_operations(type_name: str) -> bool:
        return canonicalize_type_name(type_name) == "Bool"

    @staticmethod
    def is_integer(type_name: str) -> bool:
        return is_integer_type(type_name)

    @staticmethod
    def is_float(type_name: str) -> bool:
        return is_float_type(type_name)

# Omo, this type checker really stressed the hell out of me. 
# But it's fine sha. Thank God for AI, it helped me set some things straight.


from __future__ import annotations

from sora.types import (
    get_builtin_type,
    is_numeric_type,
    is_float_type,
    is_integer_type,
)


class TypeChecker:
    """Handles type compatibility and conversion rules in Sora."""

    @staticmethod
    def is_same_type(left: str, right: str) -> bool:
        return left == right

    @staticmethod
    def is_valid_type(type_name: str) -> bool:
        return get_builtin_type(type_name) is not None

    @staticmethod
    def can_assign(
        target_type: str,
        source_type: str,
    ) -> bool:
        # Exact matches are always compatible.
        if target_type == source_type:
            return True

        # Null is not implicitly assignable to other types.
        if source_type == "Null":
            return False

        # No implicit numeric conversions for now.
        return False

    @staticmethod
    def can_convert(
        source_type: str,
        target_type: str,
    ) -> bool:
        # Identical types require no conversion.
        if source_type == target_type:
            return True

        # Both types must be registered.
        if (
            not TypeChecker.is_valid_type(source_type)
            or not TypeChecker.is_valid_type(target_type)
        ):
            return False

        # Numeric conversions are recognised as possible,
        # but will require explicit conversion syntax.
        if (
            is_numeric_type(source_type)
            and is_numeric_type(target_type)
        ):
            return True

        return False

    @staticmethod
    def common_numeric_type(
        left_type: str,
        right_type: str,
    ) -> str | None:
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

        # Mixed integer types currently use Int as the
        # provisional common arithmetic type.
        
        # Note: I'm just addding this as the basics, more are to come in later.
        return "Int"

    @staticmethod
    def supports_arithmetic(type_name: str) -> bool:
        return is_numeric_type(type_name)

    @staticmethod
    def supports_ordering(type_name: str) -> bool:
        return (
            is_numeric_type(type_name)
            or type_name in {"String", "Char"}
        )

    @staticmethod
    def supports_equality(type_name: str) -> bool:
        return TypeChecker.is_valid_type(type_name)

    @staticmethod
    def supports_logical_operations(type_name: str) -> bool:
        return type_name == "Bool"

    @staticmethod
    def is_integer(type_name: str) -> bool:
        return is_integer_type(type_name)

    @staticmethod
    def is_float(type_name: str) -> bool:
        return is_float_type(type_name)
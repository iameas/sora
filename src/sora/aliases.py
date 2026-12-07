"""Alias registry and conservative source normalizer for Sora.

The normalizer is intentionally a separate preprocessing layer. It does not
change the lexer, parser, AST, semantic analyzer, or type checker.

Only unquoted code is normalized. Strings and comments are copied verbatim.
Number words are converted only in clear numeric-expression positions to
avoid rewriting ordinary identifiers.
"""

from __future__ import annotations

import re


TYPE_ALIASES: dict[str, str] = {
    "int": "Int", "integer": "Int",
    "int8": "Int8", "int16": "Int16", "int32": "Int32", "int64": "Int64",
    "uint": "UInt",
    "float": "Float64", "float32": "Float32", "float64": "Float64",
    "string": "String", "text": "String",
    "char": "Char", "character": "Char",
    "bool": "Bool", "boolean": "Bool",
    "void": "Void", "byte": "Byte", "null": "Null", "range": "Range",
}


def normalize_type_name(name: str) -> str | None:
    """Return a canonical Sora type name, or None for an unknown name."""
    if not isinstance(name, str):
        return None
    return TYPE_ALIASES.get(name.strip().casefold())


OPERATOR_ALIASES: dict[str, str] = {
    "multiplied by": "*",
    "divided by": "/",
    "plus": "+",
    "minus": "-",
    "times": "*",
    "modulo": "%",
    "power": "^",
}


def normalize_operator_phrase(phrase: str) -> str | None:
    """Return a canonical operator symbol, or None for an unknown phrase."""
    if not isinstance(phrase, str):
        return None
    normalized = re.sub(r"\s+", " ", phrase.strip().casefold())
    return OPERATOR_ALIASES.get(normalized)


_SMALL_NUMBERS: dict[str, int] = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
    "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
    "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
    "eighteen": 18, "nineteen": 19,
}
_TENS: dict[str, int] = {
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}
_SCALES: dict[str, int] = {
    "thousand": 1_000, "million": 1_000_000,
    "billion": 1_000_000_000, "trillion": 1_000_000_000_000,
}
_NUMBER_WORDS = set(_SMALL_NUMBERS) | set(_TENS) | set(_SCALES) | {"hundred", "and"}


def parse_number_words(phrase: str) -> int | None:
    """Convert a whole-number phrase such as 'twenty five' into an int."""
    if not isinstance(phrase, str):
        return None
    words = phrase.strip().casefold().replace("-", " ").split()
    if not words:
        return None
    words = [word for word in words if word != "and"]
    if not words:
        return None
    if words == ["zero"]:
        return 0
    if "zero" in words:
        return None

    total = 0
    group = 0
    previous_scale = float("inf")
    for word in words:
        if word in _SMALL_NUMBERS:
            group += _SMALL_NUMBERS[word]
        elif word in _TENS:
            group += _TENS[word]
        elif word == "hundred":
            if group == 0:
                return None
            group *= 100
        elif word in _SCALES:
            scale = _SCALES[word]
            if group == 0 or scale >= previous_scale:
                return None
            total += group * scale
            group = 0
            previous_scale = scale
        else:
            return None
    return total + group


# Split source into code and protected regions. Newlines remain in each piece.
_PROTECTED_RE = re.compile(
    r'(?P<string>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r'|(?P<line_comment>//[^\n]*)'
    r'|(?P<block_comment>/\*.*?\*/)',
    re.DOTALL,
)


def _normalize_code_segment(segment: str) -> str:
    """Normalize one code-only segment; strings/comments are never passed here."""
    # Normalize type aliases only where a type is expected.
    type_pattern = re.compile(
        r"(?P<prefix>:\s*|=\s*)"
        r"(?P<type>[A-Za-z_][A-Za-z0-9_]*)"
        r"(?P<suffix>\s*(?::|=))"
    )

    def replace_type(match: re.Match[str]) -> str:
        canonical = normalize_type_name(match.group("type"))
        if canonical is None:
            return match.group(0)
        return match.group("prefix") + canonical + match.group("suffix")

    segment = type_pattern.sub(replace_type, segment)

    # Replace operator phrases only when they occur between
    # valid expression operands. This protects variable names
    # such as "plus", "minus", and "times".

    operator_replacements: list[tuple[int, int, str]] = []

    operator_pattern = re.compile(
        "|".join(
            re.escape(phrase)
            for phrase in sorted(
                OPERATOR_ALIASES,
                key=len,
                reverse=True,
            )
        ),
        flags=re.IGNORECASE,
    )

    reserved_words = {
        "let", "const", "show", "if", "else",
        "for", "while", "return", "and", "or", "not",
    }

    for match in operator_pattern.finditer(segment):
        before = segment[:match.start()]
        after = segment[match.end():]

        left_match = re.search(
            r"([A-Za-z_][A-Za-z0-9_]*|\d+(?:\.\d+)?|\))\s*$",
            before,
        )

        right_match = re.match(
            r"\s*([A-Za-z_][A-Za-z0-9_]*|\d+(?:\.\d+)?|\()",
            after,
        )

        if not left_match or not right_match:
            continue

        left_operand = left_match.group(1).casefold()

        if left_operand in reserved_words:
            continue

        phrase = match.group(0).casefold()
        symbol = OPERATOR_ALIASES[phrase]

        operator_replacements.append(
            (match.start(), match.end(), symbol)
        )

    for start, end, replacement in reversed(operator_replacements):
        segment = (
            segment[:start]
            + replacement
            + segment[end:]
        )


    # Convert number-word phrases only in explicit numeric contexts.
    # Words are tokenized individually so a phrase such as "twenty five"
    # can be recognized without swallowing the whole expression as one token.
    
    words_pattern = re.compile(r"[A-Za-z]+(?:-[A-Za-z]+)*")
    matches = list(words_pattern.finditer(segment))
    replacements: list[tuple[int, int, str]] = []

    index = 0
    while index < len(matches):
        first = matches[index]
        first_parts = first.group(0).casefold().split("-")
        if not all(part in _NUMBER_WORDS for part in first_parts):
            index += 1
            continue

        end_index = index
        phrase_parts: list[str] = []
        best_end: int | None = None
        best_value: int | None = None

        while end_index < len(matches):
            current = matches[end_index]
            parts = current.group(0).casefold().split("-")
            if not all(part in _NUMBER_WORDS for part in parts):
                break
            if end_index > index:
                between = segment[matches[end_index - 1].end():current.start()]
                if not re.fullmatch(r"\s+", between):
                    break
            phrase_parts.extend(parts)
            value = parse_number_words(" ".join(phrase_parts))
            if value is not None:
                best_end = current.end()
                best_value = value
            end_index += 1

        if best_end is None:
            index += 1
            continue

        before = segment[:first.start()].rstrip()
        after = segment[best_end:].lstrip()
        left_context = before[-1:] if before else ""
        right_context = after[:1] if after else ""

        # Assignment/type-value positions and arithmetic operands are clear.
        # Do not convert after "(" or "," because those can introduce identifiers.
        
        allowed_left = left_context in {"=", ":"} or (
            bool(before) and before[-1] in "+-*/%^"
        )
        allowed_right = right_context in "+-*/%^"

        if allowed_left or allowed_right:
            replacements.append((first.start(), best_end, str(best_value)))
            while index < len(matches) and matches[index].start() < best_end:
                index += 1
        else:
            index += 1

    for start, end, replacement in reversed(replacements):
        segment = segment[:start] + replacement + segment[end:]
    return segment


def normalize_source(source: str) -> str:
   
    if not isinstance(source, str):
        raise TypeError("source must be a string")

    output: list[str] = []
    position = 0
    for match in _PROTECTED_RE.finditer(source):
        output.append(_normalize_code_segment(source[position:match.start()]))
        output.append(match.group(0))
        position = match.end()
    output.append(_normalize_code_segment(source[position:]))
    return "".join(output)

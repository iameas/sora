
from __future__ import annotations

from dataclasses import dataclass

from sora.aliases import normalize_source
from sora.ast import Program
from sora.lexer import Lexer, LexerError, Token
from sora.parser import Parser, ParserError
from sora.semantic import SemanticAnalyzer, SemanticError


@dataclass
class CompilationResult:
    normalized_source: str
    tokens: list[Token]
    program: Program | None
    lexer_errors: list[LexerError]
    parser_errors: list[ParserError]
    semantic_errors: list[SemanticError]

    @property
    def success(self) -> bool:
        return (
            self.program is not None
            and not self.lexer_errors
            and not self.parser_errors
            and not self.semantic_errors
        )


def compile_source(source: str) -> CompilationResult:
    # Normalize, tokenize, parse, and semantically analyze Sora source.

    normalized = normalize_source(source)

    lexer = Lexer(normalized)
    tokens = lexer.tokenize()

    if lexer.errors:
        return CompilationResult(
            normalized_source=normalized,
            tokens=tokens,
            program=None,
            lexer_errors=lexer.errors,
            parser_errors=[],
            semantic_errors=[],
        )

    parser = Parser(tokens)
    program = parser.parse()

    if parser.errors:
        return CompilationResult(
            normalized_source=normalized,
            tokens=tokens,
            program=program,
            lexer_errors=[],
            parser_errors=parser.errors,
            semantic_errors=[],
        )

    analyzer = SemanticAnalyzer()
    semantic_errors = analyzer.analyze(program)

    return CompilationResult(
        normalized_source=normalized,
        tokens=tokens,
        program=program,
        lexer_errors=[],
        parser_errors=[],
        semantic_errors=semantic_errors,
    )
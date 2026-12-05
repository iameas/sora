
from __future__ import annotations

from dataclasses import dataclass



# SYMBOL


@dataclass
class Symbol:
    name: str
    type_name: str | None
    is_constant: bool
    is_initialized: bool = True



# SYMBOL TABLE


class SymbolTable:
    def __init__(self, parent: SymbolTable | None = None) -> None:
        self.symbols: dict[str, Symbol] = {}
        self.parent = parent

    # DEFINE SYMBOL

    def define(self, symbol: Symbol) -> bool:
        if symbol.name in self.symbols:
            return False

        self.symbols[symbol.name] = symbol
        return True

    # LOOKUP SYMBOL

    def lookup(self, name: str) -> Symbol | None:
        if name in self.symbols:
            return self.symbols[name]

        if self.parent is not None:
            return self.parent.lookup(name)

        return None

    # CHECK CURRENT SCOPE

    def exists(self, name: str) -> bool:
        return name in self.symbols

    # CHECK ALL ACCESSIBLE SCOPES

    def is_visible(self, name: str) -> bool:
        return self.lookup(name) is not None

    # UPDATE SYMBOL

    def update(self, name: str, symbol: Symbol) -> bool:
        if name in self.symbols:
            self.symbols[name] = symbol
            return True

        if self.parent is not None:
            return self.parent.update(name, symbol)

        return False

    # REMOVE SYMBOL

    def remove(self, name: str) -> bool:
        if name not in self.symbols:
            return False

        del self.symbols[name]
        return True

    # CLEAR CURRENT SCOPE

    def clear(self) -> None:
        self.symbols.clear()

    # RETURN CURRENT SCOPE SYMBOLS

    def all_symbols(self) -> dict[str, Symbol]:
        return self.symbols.copy()

    # CREATE CHILD SCOPE

    def create_child(self) -> SymbolTable:
        return SymbolTable(parent=self)

    # RETURN ROOT SCOPE

    def root(self) -> SymbolTable:
        scope = self

        while scope.parent is not None:
            scope = scope.parent

        return scope
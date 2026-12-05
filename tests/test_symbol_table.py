from sora.symbol_table import Symbol, SymbolTable


def test_define_symbol():
    table = SymbolTable()
    symbol = Symbol("age", "Int", False)

    assert table.define(symbol) is True
    assert table.exists("age") is True


def test_lookup_symbol():
    table = SymbolTable()
    table.define(Symbol("age", "Int", False))

    result = table.lookup("age")

    assert result is not None
    assert result.name == "age"
    assert result.type_name == "Int"


def test_duplicate_symbol():
    table = SymbolTable()

    assert table.define(Symbol("age", "Int", False)) is True
    assert table.define(Symbol("age", "String", False)) is False


def test_lookup_missing_symbol():
    table = SymbolTable()

    assert table.lookup("unknown") is None


def test_update_symbol():
    table = SymbolTable()
    table.define(Symbol("age", "Int", False))

    updated = Symbol("age", "Int", True)

    assert table.update("age", updated) is True
    assert table.lookup("age").is_constant is True


def test_remove_symbol():
    table = SymbolTable()
    table.define(Symbol("age", "Int", False))

    assert table.remove("age") is True
    assert table.exists("age") is False


def test_clear_symbol_table():
    table = SymbolTable()
    table.define(Symbol("age", "Int", False))
    table.define(Symbol("name", "String", False))

    table.clear()

    assert table.all_symbols() == {}


def test_all_symbols_returns_copy():
    table = SymbolTable()
    table.define(Symbol("age", "Int", False))

    symbols = table.all_symbols()
    symbols.clear()

    assert table.exists("age") is True


def test_constant_symbol():
    table = SymbolTable()
    table.define(Symbol("PI", "Float64", True))

    result = table.lookup("PI")

    assert result is not None
    assert result.is_constant is True


def test_create_child_scope():
    parent = SymbolTable()
    child = parent.create_child()

    assert child.parent is parent


def test_child_can_access_parent_symbol():
    parent = SymbolTable()
    parent.define(Symbol("age", "Int", False))

    child = parent.create_child()

    assert child.lookup("age") is not None


def test_parent_cannot_access_child_symbol():
    parent = SymbolTable()
    child = parent.create_child()

    child.define(Symbol("message", "String", False))

    assert parent.lookup("message") is None


def test_child_can_shadow_parent_symbol():
    parent = SymbolTable()
    parent.define(Symbol("age", "Int", False))

    child = parent.create_child()
    child.define(Symbol("age", "String", False))

    assert child.lookup("age").type_name == "String"
    assert parent.lookup("age").type_name == "Int"


def test_update_parent_symbol_from_child():
    parent = SymbolTable()
    parent.define(Symbol("age", "Int", False))

    child = parent.create_child()

    updated = Symbol("age", "Int", True)

    assert child.update("age", updated) is True
    assert parent.lookup("age").is_constant is True


def test_nested_scopes():
    root = SymbolTable()
    root.define(Symbol("age", "Int", False))

    child = root.create_child()
    child.define(Symbol("name", "String", False))

    grandchild = child.create_child()
    grandchild.define(Symbol("active", "Bool", False))

    assert grandchild.lookup("age") is not None
    assert grandchild.lookup("name") is not None
    assert grandchild.lookup("active") is not None

    assert root.lookup("name") is None
    assert child.lookup("active") is None


def test_root_scope():
    root = SymbolTable()
    child = root.create_child()
    grandchild = child.create_child()

    assert grandchild.root() is root

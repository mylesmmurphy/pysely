"""Generate only adjacent type stubs for handwritten Pysely schemas.

Parsing never imports the schema or connects to a database. Shared predicate
buckets avoid per-table predicate overloads; exact projection overloads retain
column-to-key mappings. Variadic field packs replace nested result-row lists.
"""

from __future__ import annotations

import ast
import re
from collections.abc import Callable
from dataclasses import dataclass

_SINGLE_QUOTED = re.compile(r"'([^'\"\\]*)'")

# Names the generated module defines itself, so the schema cannot use them.
RESERVED_NAMES = frozenset(
    {
        "DatabaseClient",
        "DatabaseExpressionBuilder",
        "DatabaseQuery",
        "SingleTableQuery",
        "TableName",
        "schema",
    }
)

# How many selected fields back an order_by() alias may sit.
ORDER_DEPTH = 8

COMPARE = 'Literal["=", "!=", "<>", "<", "<=", ">", ">="]'
NULL_TEST = 'Literal["is", "is not"]'
PATTERN = 'Literal["like", "not like"]'
COLLECTION = 'Literal["in", "not in"]'


class SchemaError(ValueError):
    """Raised when a schema module cannot be turned into a typed interface."""


# --- schema model -----------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Column:
    name: str
    annotation: str
    """The annotation as written, with double quotes."""
    value: str
    """The annotation without ``None``: what comparisons bind."""
    nullable: bool
    generated: bool = False
    read_only: bool = False


@dataclass(frozen=True, slots=True)
class Table:
    attribute: str
    class_name: str
    alias: str
    """Prefix of the generated names: ``PersonColumns``, ``PersonQuery``..."""
    columns: tuple[Column, ...]

    @property
    def columns_alias(self) -> str:
        return f"{self.alias}Columns"

    @property
    def scope_alias(self) -> str:
        return f"{self.alias}Scope"

    @property
    def query_class(self) -> str:
        return f"{self.alias}Query"

    @property
    def token(self) -> str:
        return f'Literal["{self.attribute}"]'


@dataclass(frozen=True, slots=True)
class SchemaModel:
    database: str
    tables: tuple[Table, ...]
    imports: tuple[str, ...]
    body: tuple[str, ...]
    """Every top-level statement that is not an import, re-rendered as source."""

    def shared(self, column: str) -> bool:
        """Whether another table also declares this column name."""
        return (
            sum(
                any(item.name == column for item in other.columns)
                for other in self.tables
            )
            > 1
        )

    def spellings(self, table: Table, column: str) -> list[str]:
        """Every way to write a column while its table is the only one in scope."""
        return [f"{table.attribute}.{column}", column]

    def references(self, table: Table, column: str) -> list[str]:
        """Spellings that stay unambiguous after a join: qualified, bare when unique."""
        names = [f"{table.attribute}.{column}"]
        if not self.shared(column):
            names.append(column)
        return names

    def column_literals(self, table: Table) -> list[str]:
        """All spellings for a single-table query, qualified names first."""
        return [f"{table.attribute}.{column.name}" for column in table.columns] + [
            column.name for column in table.columns
        ]

    def scope_literals(self, table: Table) -> list[str]:
        """The spellings a table contributes to a multi-table scope."""
        references = [self.references(table, column.name) for column in table.columns]
        return [names[0] for names in references] + [
            names[1] for names in references if len(names) > 1
        ]


# --- annotation analysis ----------------------------------------------------


def _annotation(node: ast.expr) -> str:
    """Unparse an annotation using the double quotes ruff format expects."""
    return _SINGLE_QUOTED.sub(r'"\1"', ast.unparse(node))


def _is_none(node: ast.expr) -> bool:
    return isinstance(node, ast.Constant) and node.value is None


def _strip_none(node: ast.expr) -> tuple[ast.expr, bool]:
    """Split ``X | None``, ``Optional[X]`` and ``Union[X, None]`` into X."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        left, left_null = _strip_none(node.left)
        right, right_null = _strip_none(node.right)
        if _is_none(node.left):
            return right, True
        if _is_none(node.right):
            return left, True
        if left_null or right_null:
            return ast.BinOp(left, ast.BitOr(), right), True
        return node, False
    if isinstance(node, ast.Subscript):
        head = node.value
        name = head.id if isinstance(head, ast.Name) else getattr(head, "attr", "")
        if name == "Optional":
            inner, _ = _strip_none(node.slice)
            return inner, True
        if name == "Union":
            items = list(node.slice.elts) if isinstance(node.slice, ast.Tuple) else []
            kept = [item for item in items if not _is_none(item)]
            if items and len(kept) < len(items):
                if len(kept) == 1:
                    return kept[0], True
                return ast.Subscript(
                    head, ast.Tuple(kept, ast.Load()), ast.Load()
                ), True
    return node, False


def _nullable(value: str) -> str:
    return f"{value} | None"


def _string_like(value: str) -> bool:
    if value in {"str", "LiteralString"}:
        return True
    if value.startswith("Literal["):
        return all(
            item.strip().startswith('"')
            for item in value[len("Literal[") : -1].split(",")
        )
    return False


# --- parsing ----------------------------------------------------------------


def parse_schema(source: str, *, filename: str = "tables.py") -> SchemaModel:
    """Read annotated classes out of a schema module."""
    tree = ast.parse(source, filename=filename)
    imports = tuple(
        ast.unparse(node)
        for node in tree.body
        if isinstance(node, ast.Import | ast.ImportFrom)
        and not (isinstance(node, ast.ImportFrom) and node.module == "__future__")
    )
    classes: dict[str, dict[str, ast.expr]] = {}
    markers: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "pysely":
            for imported in node.names:
                if imported.name in {"Generated", "GeneratedAlways"}:
                    markers[imported.asname or imported.name] = imported.name
        if isinstance(node, ast.Import):
            for imported in node.names:
                if imported.name == "pysely":
                    for marker in ("Generated", "GeneratedAlways"):
                        markers[f"{imported.asname or imported.name}.{marker}"] = marker
        if not isinstance(node, ast.ClassDef):
            continue
        fields: dict[str, ast.expr] = {}
        for item in node.body:
            if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
                fields[item.target.id] = item.annotation
        classes[node.name] = fields

    def names_class(annotation: ast.expr) -> bool:
        return isinstance(annotation, ast.Name) and annotation.id in classes

    database = next(
        (
            name
            for name, fields in classes.items()
            if fields and all(names_class(value) for value in fields.values())
        ),
        None,
    )
    if database is None:
        raise SchemaError(
            "No database class found: expected a class whose annotations are all "
            "other classes in the same module"
        )
    taken = RESERVED_NAMES & set(classes)
    if taken:
        names = ", ".join(sorted(taken))
        raise SchemaError(
            f"Schema class name reserved by the generated module: {names}. "
            "Rename it (for example DatabaseSchema)."
        )
    tables: list[Table] = []
    for attribute, class_ref in classes[database].items():
        class_name = class_ref.id if isinstance(class_ref, ast.Name) else ""
        columns = classes[class_name]
        if not columns:
            raise SchemaError(f"Table class {class_name} has no annotated columns")
        parsed: list[Column] = []
        for name, annotation in columns.items():
            mode = None
            if isinstance(annotation, ast.Subscript):
                mode = markers.get(ast.unparse(annotation.value))
                if mode:
                    annotation = annotation.slice
            value, nullable = _strip_none(annotation)
            parsed.append(
                Column(
                    name,
                    _annotation(annotation),
                    _annotation(value),
                    nullable,
                    generated=mode is not None,
                    read_only=mode == "GeneratedAlways",
                )
            )
        tables.append(
            Table(
                attribute=attribute,
                class_name=class_name,
                alias=class_name.removesuffix("Table"),
                columns=tuple(parsed),
            )
        )
    if not tables:
        raise SchemaError(f"Database class {database} declares no tables")
    body = tuple(
        _SINGLE_QUOTED.sub(r'"\1"', ast.unparse(node))
        for node in tree.body
        if not isinstance(node, ast.Import | ast.ImportFrom)
        and not (isinstance(node, ast.ClassDef) and node.name == database)
    )
    return SchemaModel(
        database=database, tables=tuple(tables), imports=imports, body=body
    )


# --- direct stub rendering --------------------------------------------------


def _literal(names: list[str]) -> str:
    return f"Literal[{', '.join(repr(name) for name in names)}]" if names else "Never"


class _Renderer:
    """Emit final stub signatures, without runtime twins or a legacy type IR."""

    def __init__(self, model: SchemaModel, values: list[str]) -> None:
        self.model = model
        self.values = values
        self.group_vars = [f"G{i}" for i in range(len(values))]
        self.lines: list[str] = []
        owners: dict[str, int] = {}
        for table in model.tables:
            for column in table.columns:
                owners[column.name] = owners.get(column.name, 0) + 1
        self.shared = {name for name, count in owners.items() if count > 1}
        self.group_cache: dict[tuple[str, bool], list[str]] = {}

    def references(
        self, table: Table, column: Column, *, bare: bool = False
    ) -> list[str]:
        names = [f"{table.attribute}.{column.name}"]
        if bare or column.name not in self.shared:
            names.append(column.name)
        return names

    def groups(self, table: Table, *, bare: bool = False) -> list[str]:
        key = (table.attribute, bare)
        if key not in self.group_cache:
            self.group_cache[key] = [
                _literal(
                    [
                        name
                        for column in table.columns
                        if column.value == value
                        for name in self.references(table, column, bare=bare)
                    ]
                )
                for value in self.values
            ]
        return self.group_cache[key]

    def by_value(
        self, table: Table, *, bare: bool = False
    ) -> dict[tuple[str, bool], list[str]]:
        groups: dict[tuple[str, bool], list[str]] = {}
        for column in table.columns:
            groups.setdefault((column.value, column.nullable), []).extend(
                self.references(table, column, bare=bare)
            )
        return groups

    def overload(self, name: str, parameters: str, returns: str) -> None:
        self.lines.extend(
            [
                "    @overload",
                f"    def {name}({parameters}) -> {returns}: ...",
            ]
        )

    def joined(
        self,
        tables: str = "TablesT",
        columns: str = "ColumnT",
        star: str = "StarT",
        fields: str = "*FieldsT",
        groups: list[str] | None = None,
    ) -> str:
        args = [
            tables,
            columns,
            star,
            *(self.group_vars if groups is None else groups),
            fields,
        ]
        return f"DatabaseQuery[{', '.join(args)}]"

    def aggregates(
        self, query: Callable[[str], str], columns: str, groups: list[str]
    ) -> None:
        def emit(functions: str, refs: str, value: str) -> None:
            self.overload(
                "aggregate",
                f"self, function: Literal[{functions}], column: {refs}, alias: AliasT",
                query(f"Field[AliasT, {value}], *FieldsT"),
            )

        emit("'count'", f"{columns} | Literal['*']", "int")
        for value, group in zip(self.values, groups, strict=True):
            if group == "Never":
                continue
            emit("'min', 'max'", group, f"{value} | None")
            if value in {"int", "float", "Decimal", "decimal.Decimal"}:
                emit("'sum'", group, f"{value} | Decimal | None")
                emit("'avg'", group, "float | Decimal | None")

    def ordering(self, query: Callable[[str], str], columns: str) -> None:
        self.overload(
            "order_by",
            f"self, column: {columns}, direction: OrderDirection = 'asc'",
            query("*FieldsT"),
        )
        for depth in range(1, ORDER_DEPTH + 1):
            fields = ", ".join(
                [
                    *(f"Field[K{i}, V{i}]" for i in range(1, depth + 1)),
                    "*RestT",
                ]
            )
            receiver = query(fields)
            self.overload(
                "order_by",
                f"self: {receiver}, column: K{depth}, "
                "direction: OrderDirection = 'asc'",
                receiver,
            )

    def join_methods(self, *, single: bool = False) -> None:
        tables, columns, star = (
            ("TableT", "ScopeT", "Literal['']")
            if single
            else ("TablesT", "ColumnT", "StarT")
        )
        for kind in ("inner", "left", "right", "full"):
            for table in self.model.tables:
                scope = f"{columns} | {table.scope_alias}"
                # T | Never stays T. T | None marks an outer-joined source.
                nullable = "None" if kind in {"left", "full"} else "Never"
                marked = "Literal['*']" if kind in {"right", "full"} else star
                groups = [
                    f"{old} | {new}"
                    for old, new in zip(
                        self.group_vars, self.groups(table), strict=True
                    )
                ]
                self.overload(
                    f"{kind}_join",
                    f"self, table: {table.token}, left: {scope}, right: {scope}",
                    self.joined(
                        f"{tables} | _{table.alias}Source[{nullable}]",
                        scope,
                        marked,
                        groups=groups,
                    ),
                )

    def derived_query(self) -> None:
        # Like ordering by a selected alias, match the field pack by position.
        self.lines.append(
            "class _Derived(FlatQuery[str, StarT, *FieldsT], Generic[StarT, *FieldsT]):"
        )
        for depth in range(1, ORDER_DEPTH + 1):
            fields = ", ".join(
                [*(f"Field[K{i}, V{i}]" for i in range(1, depth + 1)), "*RestT"]
            )
            receiver = f"_Derived[StarT, {fields}]"
            for op, arg in (
                (COMPARE, f"V{depth}"),
                (NULL_TEST, "None"),
                (COLLECTION, f"list[V{depth}] | tuple[V{depth}, ...]"),
            ):
                self.overload(
                    "where",
                    f"self: {receiver}, column: K{depth}, operator: {op}, value: {arg}",
                    receiver,
                )
        self.lines.append(
            "class _Projection(QueryCore[ColumnT, StarT, *FieldsT], "
            "Generic[ColumnT, StarT, *FieldsT]):"
        )
        for method in ("as_cte", "as_subquery"):
            self.lines.append(
                f"    def {method}(self, name: str) -> _Derived[StarT, *FieldsT]: ..."
            )

    def joined_query(self) -> None:
        groups = ", ".join(self.group_vars)
        builder = f"DatabaseExpressionBuilder[ColumnT, {groups}]"
        self.lines.append(
            f"class DatabaseQuery(_Predicates[{builder}, ColumnT, {groups}], "
            "_QueryScope[TablesT], _Projection[ColumnT, StarT, *FieldsT], "
            f"Generic[TablesT, ColumnT, StarT, {groups}, *FieldsT]):"
        )
        # A distinct generic class for each table lets a checker match one source
        # in the scope union. Its argument is Never for required sources and None
        # for optional ones, so a single projection can return T | MaybeT.
        # Use a fresh variable for the other sources and keep the original
        # TablesT in the return type for subsequent selections and joins.
        for table in self.model.tables:
            tables = f"OtherSourcesT | _{table.alias}Source[MaybeT]"
            for column in table.columns:
                value = (
                    column.annotation if column.nullable else f"{column.value} | MaybeT"
                )
                self.overload(
                    "select",
                    f"self: _QueryScope[{tables}], "
                    f"selections: {_literal(self.references(table, column))}",
                    self.joined(
                        fields=f"Field[Literal[{column.name!r}], {value}], *FieldsT",
                    ),
                )
        self.overload(
            "select",
            "self, selections: ColumnT | Sequence[ColumnT]",
            self.joined(fields="Field[str, object], *FieldsT"),
        )
        for table in self.model.tables:
            tables = f"OtherSourcesT | _{table.alias}Source[MaybeT]"
            for (value, nullable), names in self.by_value(table).items():
                read = _nullable(value) if nullable else f"{value} | MaybeT"
                self.overload(
                    "select_as",
                    f"self: _QueryScope[{tables}], "
                    f"source: {_literal(names)}, alias: AliasT",
                    self.joined(
                        fields=f"Field[AliasT, {read}], *FieldsT",
                    ),
                )
        self.overload(
            "select_as",
            "self, source: ColumnT, alias: str",
            self.joined(fields="Field[str, object], *FieldsT"),
        )
        self.aggregates(
            lambda fields: self.joined(fields=fields), "ColumnT", self.group_vars
        )
        self.ordering(lambda fields: self.joined(fields=fields), "ColumnT")
        self.join_methods()

    def single_table_base(self) -> None:
        groups = ", ".join(self.group_vars)
        self.lines.append(
            "class SingleTableQuery(_Projection[ColumnsT, Literal[''], *FieldsT], "
            f"Generic[TableT, ColumnsT, ScopeT, {groups}, *FieldsT]):"
        )
        self.join_methods(single=True)

    def table_query(self, table: Table) -> None:
        groups = ", ".join(self.groups(table, bare=True))
        scoped = ", ".join(self.groups(table))
        columns = table.columns_alias
        builder = f"DatabaseExpressionBuilder[{columns}, {groups}]"
        self.lines.append(
            f"class {table.query_class}(_Predicates[{builder}, {columns}, {groups}], "
            f"SingleTableQuery[_{table.alias}Source[Never], {columns}, "
            f"{table.scope_alias}, {scoped}, *FieldsT], "
            "Generic[*FieldsT,]):"
        )

        def query(fields: str) -> str:
            # Preserve canonical trailing commas in single-pack subscriptions.
            return f"{table.query_class}[{fields}{',' if fields == '*FieldsT' else ''}]"

        for column in table.columns:
            selections = _literal(self.references(table, column, bare=True))
            self.overload(
                "select",
                f"self, selections: {selections}",
                query(
                    f"Field[Literal[{column.name!r}], {column.annotation}], *FieldsT"
                ),
            )
        self.overload(
            "select",
            f"self, selections: {columns} | Sequence[{columns}]",
            query("Field[str, object], *FieldsT"),
        )
        for (value, nullable), names in self.by_value(table, bare=True).items():
            read = _nullable(value) if nullable else value
            self.overload(
                "select_as",
                f"self, source: {_literal(names)}, alias: AliasT",
                query(f"Field[AliasT, {read}], *FieldsT"),
            )
        self.overload(
            "select_as",
            f"self, source: {columns}, alias: str",
            query("Field[str, object], *FieldsT"),
        )
        self.aggregates(query, columns, self.groups(table, bare=True))
        self.ordering(query, columns)

    def write_query(self, table: Table) -> None:
        """Share each returning projection between all three write operations."""
        alias = table.alias
        columns = table.columns_alias
        writable = [c for c in table.columns if not c.read_only]
        for kind in ("Insert", "Update"):
            name = f"{alias}{kind}"
            if not writable and kind == "Update":
                self.lines.append(f"{name}: TypeAlias = Never")
                continue
            total = ", total=False" if kind == "Update" else ""
            self.lines.append(f"class {name}(TypedDict, closed=True{total}):")
            if not writable:
                self.lines.append("    ...")
            for c in writable:
                annotation = c.annotation
                if kind == "Insert" and (c.generated or c.nullable):
                    annotation = f"NotRequired[{annotation}]"
                self.lines.append(f"    {c.name}: {annotation}")

        update_keys = _literal([c.name for c in writable]) if writable else "Never"
        query = f"_{alias}Write"
        filtered = f"{query}[UpdateResult, *FieldsT] | {query}[DeleteResult, *FieldsT]"
        groups = ", ".join(self.groups(table, bare=True))
        self.lines += [
            f"class {query}(_Write[_KindT, *FieldsT], Generic[_KindT, *FieldsT]):",
            f"    def values(self: {query}[InsertResult, *FieldsT], "
            f"values: {alias}Insert) -> {query}[InsertResult, *FieldsT]: ...",
            f"    def values_many(self: {query}[InsertResult, *FieldsT], "
            f"rows: Iterable[{alias}Insert]) -> {query}[InsertResult, *FieldsT]: ...",
            f"    def on_conflict(self: {query}[InsertResult, *FieldsT], "
            f"column: {_literal([c.name for c in table.columns])}, *, "
            f"update: Sequence[{update_keys}] = ())"
            f" -> {query}[InsertResult, *FieldsT]: ...",
            f"    def set(self: {query}[UpdateResult, *FieldsT], "
            f"values: {alias}Update) -> {query}[UpdateResult, *FieldsT]: ...",
            f"    where: _WriteWhere[_KindT, {query}[_KindT, *FieldsT], "
            f"{columns}, {groups}]",
            f"    def where_ref(self: {filtered}, "
            f"left: {columns} | OperationExpression, "
            f"operator: ComparisonOperator, right: {columns} | OperationExpression) "
            f"-> {query}[_KindT, *FieldsT]: ...",
        ]
        for c in table.columns:
            names = _literal(self.references(table, c, bare=True))
            self.overload(
                "returning",
                f"self, column: {names}, /",
                f"{query}[_KindT, Field[Literal[{c.name!r}], {c.annotation}], "
                "*FieldsT]",
            )
        item = (
            f"{columns} | list[{columns}] | tuple[{columns}, ...] | OperationExpression"
        )
        self.overload(
            "returning",
            f"self, first: {item}, /, *rest: {item}",
            f"{query}[_KindT, Field[str, object], *FieldsT]",
        )

    def render(self) -> str:
        self.lines.extend(
            [
                "from __future__ import annotations",
                *self.model.imports,
                "from collections.abc import Callable, Iterable, Sequence",
                "from typing import Generic, Literal, LiteralString, Never, "
                "TypeAlias, TypeVar, overload",
                *self.model.body,
            ]
        )
        for table in self.model.tables:
            self.lines.extend(
                [
                    f"{table.columns_alias}: TypeAlias = "
                    f"{_literal(self.model.column_literals(table))}",
                    f"{table.scope_alias}: TypeAlias = "
                    f"{_literal(self.model.scope_literals(table))}",
                ]
            )
        self.lines.append(
            "TableName: TypeAlias = "
            f"{_literal([t.attribute for t in self.model.tables])}"
        )
        for name in ("TableT", "TablesT", "OtherSourcesT", "MaybeT"):
            self.lines.append(f"{name} = TypeVar({name!r})")
        # Distinct classes let both checkers infer MaybeT from just the named
        # table, even when other members of the union have different nullability.
        for table in self.model.tables:
            self.lines.append(f"class _{table.alias}Source(Generic[MaybeT]): ...")
        for name in ("ColumnsT", "ColumnT", "ScopeT"):
            self.lines.append(f"{name} = TypeVar({name!r}, bound=str)")
        self.lines.extend(
            [
                "FieldsT = TypeVarTuple('FieldsT')",
                "StarT = TypeVar('StarT', bound=str)",
                "AliasT = TypeVar('AliasT', bound=LiteralString | Literal[''])",
                "RestT = TypeVarTuple('RestT')",
                *(
                    f"K{i} = TypeVar('K{i}', bound=str)"
                    for i in range(1, ORDER_DEPTH + 1)
                ),
                *(f"V{i} = TypeVar('V{i}')" for i in range(1, ORDER_DEPTH + 1)),
            ]
        )
        self.derived_query()
        self.joined_query()
        self.single_table_base()
        for table in self.model.tables:
            self.table_query(table)
            self.write_query(table)
        return "\n".join(self.lines)


# Keep generated modules below Pyright's observed code-flow complexity ceiling.
PYRIGHT_DEFINITION_CEILING = 14_000


class _StubCleanup(ast.NodeTransformer):
    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.FunctionDef:
        self.generic_visit(node)
        node.body = [ast.Expr(value=ast.Constant(value=Ellipsis))]
        return node

    def visit_BinOp(self, node: ast.BinOp) -> ast.expr:
        self.generic_visit(node)
        if isinstance(node.op, ast.BitOr):
            if isinstance(node.left, ast.Name) and node.left.id == "Never":
                return node.right
            if isinstance(node.right, ast.Name) and node.right.id == "Never":
                return node.left
        return node


def _predicates(values: list[str]) -> str:
    groups = [f"G{i}" for i in range(len(values))]
    lines = [
        *(f'{g} = TypeVar("{g}", bound=str)' for g in groups),
        'BuilderT = TypeVar("BuilderT")',
    ]
    for name, method, returns in (
        ("DatabaseExpressionBuilder", "__call__", "Expression[bool]"),
        ("_Predicates", "where", "Self"),
        ("_WriteWhere", "__call__", "BuilderT"),
    ):
        parameters = ", ".join(["ColumnT", *groups])
        receiver = "self"
        if name == "_WriteWhere":
            # Constrain the operation on the callable itself. Mypy does not
            # enforce a constrained method TypeVar on a property getter.
            bases = f"_Action[_KindT], Generic[_KindT, BuilderT, {parameters}]"
            receiver = "self: _Action[UpdateResult] | _Action[DeleteResult]"
        elif name == "DatabaseExpressionBuilder":
            bases = f"ExpressionBuilder[ColumnT], Generic[{parameters}]"
        else:
            bases = f"Generic[BuilderT, {parameters}]"
        lines.append(f"class {name}({bases}):")
        arg = "expression" if name == "_WriteWhere" else "column"
        for group, value in zip(groups, values, strict=True):
            shapes = [
                (COMPARE, value),
                (COLLECTION, f"list[{value}] | tuple[{value}, ...]"),
            ]
            if _string_like(value):
                shapes.append((PATTERN, "str"))
            for operator, shape in shapes:
                lines += [
                    "    @overload",
                    f"    def {method}({receiver}, {arg}: {group}, "
                    f"operator: {operator}, value: {shape}) -> {returns}: ...",
                ]
        lines += [
            "    @overload",
            f"    def {method}({receiver}, {arg}: ColumnT, "
            f"operator: {NULL_TEST}, value: None) -> {returns}: ...",
        ]
        if name == "_WriteWhere":
            lines += [
                "    @overload",
                f"    def __call__({receiver}, expression: Expression[bool]) "
                "-> BuilderT: ...",
            ]
        if name == "_Predicates":
            lines += [
                "    @overload",
                "    def where(self, column: Callable[[BuilderT], "
                "Expression[bool]]) -> Self: ...",
                "    def having(self, column: Callable[[BuilderT], "
                "Expression[bool]]) -> Self: ...",
            ]
    return "\n".join(lines)


_WRITE_BASE = """
_KindT = TypeVar("_KindT")
class _Action(Generic[_KindT]): ...
class _Write(Generic[_KindT, *FieldsT]):
    @overload
    async def execute(self: _Write[_KindT]) -> _KindT: ...
    @overload
    async def execute(
        self: _Write[_KindT, Field[K1, V1], *RestT],
    ) -> list[RowMapping[Literal[""], Field[K1, V1], *RestT]]: ...
    @overload
    def compile(self: _Write[_KindT]) -> CompiledQuery[_KindT]: ...
    @overload
    def compile(
        self: _Write[_KindT, Field[K1, V1], *RestT],
    ) -> CompiledQuery[list[RowMapping[Literal[""], Field[K1, V1], *RestT]]]: ...
    async def execute_take_first_or_throw(
        self: _Write[_KindT, Field[K1, V1], *RestT],
    ) -> RowMapping[Literal[""], Field[K1, V1], *RestT]: ...
"""


def generate_stub(source: str, *, source_name: str = "dbschema.py") -> str:
    """Generate an adjacent stub without importing/executing the input module."""
    model = parse_schema(source, filename=source_name)
    original = ast.parse(source)
    schema = next(
        n
        for n in original.body
        if isinstance(n, ast.ClassDef) and n.name == model.database
    )
    if not any(
        ast.unparse(base).split(".")[-1] == "SchemaDefinition" for base in schema.bases
    ):
        raise SchemaError(
            f"{model.database} must inherit SchemaDefinition for stub generation"
        )
    # Stub declarations are an interface, not a copy of arbitrary executable code.
    if any(
        not isinstance(
            n, ast.Import | ast.ImportFrom | ast.ClassDef | ast.Assign | ast.AnnAssign
        )
        and not (
            isinstance(n, ast.Expr)
            and isinstance(n.value, ast.Constant)
            and isinstance(n.value.value, str)
        )
        for n in original.body
    ):
        raise SchemaError(
            "Stub schemas must contain declarative tables, "
            "imports and type aliases only"
        )
    values = list(dict.fromkeys(c.value for t in model.tables for c in t.columns))
    generated_names = {
        "Field",
        "_Projection",
        "_Derived",
        "FlatQuery",
        "QueryCore",
        "SchemaClient",
        "_QueryScope",
        "_Predicates",
        "_Write",
        "_WriteWhere",
        "_KindT",
        "_Action",
        "RowMapping",
        "InsertResult",
        "UpdateResult",
        "DeleteResult",
        "CompiledQuery",
        "NotRequired",
        "TypedDict",
        *(f"{t.alias}Insert" for t in model.tables),
        *(f"{t.alias}Update" for t in model.tables),
        *(f"_{t.alias}Write" for t in model.tables),
        "TableT",
        "TablesT",
        "ColumnsT",
        "ColumnT",
        "ScopeT",
        "MaybeT",
        "OtherSourcesT",
        *(f"_{t.alias}Source" for t in model.tables),
        "FieldsT",
        "StarT",
        "AliasT",
        "RestT",
        "BuilderT",
        *(f"G{i}" for i in range(len(values))),
        *(f"K{i}" for i in range(1, ORDER_DEPTH + 1)),
        *(f"V{i}" for i in range(1, ORDER_DEPTH + 1)),
        *(t.query_class for t in model.tables),
        *(t.columns_alias for t in model.tables),
        *(t.scope_alias for t in model.tables),
    }
    declared_names = {n.name for n in original.body if isinstance(n, ast.ClassDef)}
    collisions = generated_names & declared_names
    if collisions:
        raise SchemaError(
            f"Names reserved by the stub: {', '.join(sorted(collisions))}"
        )
    if len({t.alias for t in model.tables}) != len(model.tables):
        raise SchemaError("Each table must have a distinct class/query name")
    tree = ast.parse(_Renderer(model, values).render())
    nodes: list[ast.stmt] = []
    for node in tree.body:
        if (isinstance(node, ast.ClassDef) and node.name == model.database) or (
            isinstance(node, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "schema" for t in node.targets)
        ):
            continue
        if not isinstance(node, ast.Expr):
            nodes.append(node)
    extra = ast.parse(
        "from decimal import Decimal\n"
        "from typing import Self, TypeVarTuple, NotRequired, TypedDict\n"
        "from pysely import Dialect, Expression, ExpressionBuilder, "
        "OrderDirection, QueryPlugin, SchemaDefinition\n"
        "from pysely import CompiledQuery, InsertResult, UpdateResult, DeleteResult\n"
        "from pysely.expression import ComparisonOperator, OperationExpression\n"
        "from pysely.flat_row import Field, RowMapping\n"
        "from pysely.schema_definition import FlatQuery, QueryCore, SchemaClient\n"
        "class _QueryScope(Generic[TablesT]): ...\n" + _WRITE_BASE + _predicates(values)
    ).body
    # Insert shared types before query subclasses, after aliases/TypeVars.
    index = next(
        i
        for i, n in enumerate(nodes)
        if isinstance(n, ast.ClassDef) and n.name == "_Derived"
    )
    nodes[index:index] = extra
    tail = ["class DatabaseClient(SchemaClient):"]
    for operation, kind in (
        ("select_from", None),
        ("insert_into", "InsertResult"),
        ("update_table", "UpdateResult"),
        ("delete_from", "DeleteResult"),
    ):
        for table in model.tables:
            if len(model.tables) > 1:
                tail.append("    @overload")
            result = (
                f"_{table.alias}Write[{kind}]" if kind else f"{table.query_class}[()]"
            )
            tail.append(
                f"    def {operation}(self, table: {table.token}) -> {result}: ..."
            )
    tail += [
        f"class {model.database}(SchemaDefinition):",
        *(f"    {t.attribute}: {t.class_name}" for t in model.tables),
        "    @classmethod",
        "    def connect(cls, *, dialect: Dialect, "
        "plugins: tuple[QueryPlugin, ...] = ()) -> DatabaseClient: ...",
    ]
    nodes.extend(ast.parse("\n".join(tail)).body)
    # A .pyi replaces the module interface. Hoist and merge imports before all
    # aliases so formatters/checkers cannot mistake a later import for unused.
    imports: list[ast.stmt] = []
    from_imports: dict[tuple[str | None, int], ast.ImportFrom] = {}
    declarations: list[ast.stmt] = []
    for node in nodes:
        if isinstance(node, ast.ImportFrom):
            key = (node.module, node.level)
            if key not in from_imports:
                from_imports[key] = node
                imports.append(node)
            else:
                existing = from_imports[key]
                known = {(n.name, n.asname) for n in existing.names}
                existing.names.extend(
                    n for n in node.names if (n.name, n.asname) not in known
                )
        elif isinstance(node, ast.Import):
            imports.append(node)
        else:
            declarations.append(node)
    used = {
        n.id
        for statement in declarations
        for n in ast.walk(statement)
        if isinstance(n, ast.Name)
    }
    for node in imports:
        if isinstance(node, ast.ImportFrom) and node.module == "typing":
            node.names = [
                n
                for n in node.names
                if n.name not in {"Any", "TypedDict", "NotRequired"} or n.name in used
            ]
    module = ast.fix_missing_locations(
        ast.Module(body=imports + declarations, type_ignores=[])
    )
    _StubCleanup().visit(module)
    # A one-table schema has one join signature, not an overload set.
    for cls in (n for n in module.body if isinstance(n, ast.ClassDef)):
        methods = [n for n in cls.body if isinstance(n, ast.FunctionDef)]
        counts: dict[str, int] = {}
        for method in methods:
            counts[method.name] = counts.get(method.name, 0) + 1
        for method in methods:
            if counts[method.name] == 1:
                method.decorator_list = [
                    d for d in method.decorator_list if ast.unparse(d) != "overload"
                ]
    definitions = sum(
        isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef) for n in ast.walk(module)
    )
    if definitions > PYRIGHT_DEFINITION_CEILING:
        raise SchemaError(
            f"Stub needs {definitions} definitions, exceeding the checker budget"
        )
    header = f'"""Generated from {source_name}; type-only. Do not edit."""\n\n'
    header += "# ruff: noqa: E501, I001\n# fmt: off\n"
    # Mypy treats LiteralString as str; the dynamic-alias fallback can therefore
    # look unreachable for a table with only one value family.
    header += '# mypy: disable-error-code="override, overload-overlap, '
    header += 'overload-cannot-match"\n'
    header += "# pyright: reportIncompatibleMethodOverride=false\n"
    header += "# pyright: reportOverlappingOverload=false\n"
    return header + re.sub(r":\n[ \t]+\.\.\.", ": ...", ast.unparse(module)) + "\n"


def generate(
    source: str, *, source_name: str = "dbschema.py", output: str = "dbschema.pyi"
) -> str:
    """Generate the typing interface for an existing handwritten schema module."""
    if not output.endswith(".pyi"):
        raise SchemaError(
            "Typgen only writes .pyi stubs; keep the schema .py handwritten"
        )
    return generate_stub(source, source_name=source_name)

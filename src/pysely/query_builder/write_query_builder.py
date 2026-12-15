from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Generic, TypeVar, cast, overload
from uuid import uuid4

from pysely.catalog import Table
from pysely.errors import InvalidQueryError, NoResultError
from pysely.expression import (
    ComparisonOperator,
    Expression,
    OperationExpression,
)
from pysely.operation_node import (
    AndNode,
    BinaryOperationNode,
    DeleteQueryNode,
    IdentifierNode,
    InsertQueryNode,
    OperationNode,
    UpdateQueryNode,
    ValueNode,
)
from pysely.query_compiler import CompiledQuery
from pysely.query_executor import QueryExecutor
from pysely.schema import Schema, table_node

InputT = TypeVar("InputT")
ResultT = TypeVar("ResultT")
TableRowT = TypeVar("TableRowT")
TableInsertT = TypeVar("TableInsertT")
TableUpdateT = TypeVar("TableUpdateT")
TableColumnsT = TypeVar("TableColumnsT")


@dataclass(frozen=True, slots=True)
class InsertResult:
    affected_rows: int | None
    insert_id: object | None


@dataclass(frozen=True, slots=True)
class UpdateResult:
    affected_rows: int | None
    changed_rows: int | None


@dataclass(frozen=True, slots=True)
class DeleteResult:
    affected_rows: int | None


@dataclass(frozen=True, slots=True)
class InsertQueryBuilder(Generic[InputT, ResultT]):
    _node: InsertQueryNode
    _executor: QueryExecutor
    _query_id: str
    _schema: Schema | None = None
    _scope: dict[str, str] | None = None
    _table_name: str | None = None

    def values(self, values: InputT) -> InsertQueryBuilder[InputT, ResultT]:
        row = _mapping(values, allow_empty=True)
        if not row:
            if self._node.values or self._node.conflict:
                raise InvalidQueryError("Default rows must be inserted separately")
            return replace(self, _node=replace(self._node, values=((),)))
        if self._node.values == ((),):
            raise InvalidQueryError("Default rows must be inserted separately")
        if self._schema is not None and self._table_name is not None:
            self._schema.validate_values(self._table_name, row)
        if self._node.columns:
            names = tuple(column.name for column in self._node.columns)
            if set(row) != set(names):
                raise InvalidQueryError(
                    "bulk insert rows must contain the same columns"
                )
        else:
            names = tuple(row)

        columns = tuple(IdentifierNode(name) for name in names)
        value_nodes = tuple(ValueNode(row[name]) for name in names)
        node = replace(
            self._node,
            columns=columns,
            values=(*self._node.values, value_nodes),
        )
        return replace(self, _node=node)

    def values_many(
        self, rows: Iterable[InputT]
    ) -> InsertQueryBuilder[InputT, ResultT]:
        iterator = iter(rows)
        try:
            first = self.values(next(iterator))
        except StopIteration as error:
            raise InvalidQueryError("At least one row is required") from error
        names = tuple(c.name for c in first._node.columns)
        batch = list(first._node.values)
        for item in iterator:
            row = _mapping(item)
            if not names or set(row) != set(names):
                raise InvalidQueryError(
                    "bulk insert rows must contain the same columns"
                )
            batch.append(tuple(ValueNode(row[name]) for name in names))
        return replace(first, _node=replace(first._node, values=tuple(batch)))

    def on_conflict(
        self, column: str, *, update: Sequence[str] = ()
    ) -> InsertQueryBuilder[InputT, ResultT]:
        if not self._schema or not self._table_name:
            raise InvalidQueryError("on_conflict requires a schema")
        if isinstance(update, str) or len(set(update)) != len(update):
            raise InvalidQueryError("Use a sequence of distinct update columns")
        if column not in self._schema.tables[self._table_name]:
            raise InvalidQueryError(f"Unknown conflict column: {column}")
        self._schema.validate_values(self._table_name, dict.fromkeys(update))
        return replace(
            self,
            _node=replace(
                self._node,
                conflict=IdentifierNode(column),
                conflict_updates=tuple(IdentifierNode(c) for c in update),
            ),
        )

    def returning(
        self,
        *expressions: OperationExpression | str | list[str] | tuple[str, ...],
    ) -> InsertQueryBuilder[InputT, list[dict[str, object]]]:
        node = replace(
            self._node,
            returning=(
                *self._node.returning,
                *_returning_nodes(expressions, self._schema, self._scope),
            ),
        )
        return cast(
            InsertQueryBuilder[InputT, list[dict[str, object]]],
            replace(self, _node=node),
        )

    def compile(self) -> CompiledQuery[ResultT]:
        return cast(
            CompiledQuery[ResultT],
            self._executor.compile_query(self._node, self._query_id),
        )

    async def execute(self) -> ResultT:
        result = await self._executor.execute_query(self._node, self._query_id)
        if self._node.returning:
            return cast(ResultT, list(result.rows))
        return cast(ResultT, InsertResult(result.affected_rows, result.insert_id))

    async def execute_take_first_or_throw(self) -> dict[str, object]:
        return await _first_returning(self._node, self._executor, self._query_id)


@dataclass(frozen=True, slots=True)
class UpdateQueryBuilder(Generic[InputT, ResultT]):
    _node: UpdateQueryNode
    _executor: QueryExecutor
    _query_id: str
    _schema: Schema | None = None
    _scope: dict[str, str] | None = None
    _table_name: str | None = None

    def set(self, values: InputT) -> UpdateQueryBuilder[InputT, ResultT]:
        row = _mapping(values)
        if self._schema is not None and self._table_name is not None:
            self._schema.validate_values(self._table_name, row)
        assignments = tuple(
            (IdentifierNode(name), ValueNode(value)) for name, value in row.items()
        )
        return replace(
            self,
            _node=replace(
                self._node,
                assignments=(*self._node.assignments, *assignments),
            ),
        )

    @overload
    def where(
        self, expression: Expression[bool]
    ) -> UpdateQueryBuilder[InputT, ResultT]: ...

    @overload
    def where(
        self, expression: str, operator: str, value: object
    ) -> UpdateQueryBuilder[InputT, ResultT]: ...

    def where(
        self,
        expression: Expression[bool] | str,
        operator: str | None = None,
        value: object = None,
    ) -> UpdateQueryBuilder[InputT, ResultT]:
        predicate = _predicate(expression, operator, value, self._schema, self._scope)
        return replace(
            self, _node=replace(self._node, where=_where(self._node.where, predicate))
        )

    def where_ref(
        self,
        left: OperationExpression | str,
        operator: ComparisonOperator,
        right: OperationExpression | str,
    ) -> UpdateQueryBuilder[InputT, ResultT]:
        return self.where(
            Expression(
                BinaryOperationNode(
                    _reference(left, self._schema, self._scope),
                    operator,
                    _reference(right, self._schema, self._scope),
                )
            )
        )

    def returning(
        self,
        *expressions: OperationExpression | str | list[str] | tuple[str, ...],
    ) -> UpdateQueryBuilder[InputT, list[dict[str, object]]]:
        node = replace(
            self._node,
            returning=(
                *self._node.returning,
                *_returning_nodes(expressions, self._schema, self._scope),
            ),
        )
        return cast(
            UpdateQueryBuilder[InputT, list[dict[str, object]]],
            replace(self, _node=node),
        )

    def compile(self) -> CompiledQuery[ResultT]:
        return cast(
            CompiledQuery[ResultT],
            self._executor.compile_query(self._node, self._query_id),
        )

    async def execute(self) -> ResultT:
        result = await self._executor.execute_query(self._node, self._query_id)
        if self._node.returning:
            return cast(ResultT, list(result.rows))
        return cast(
            ResultT,
            UpdateResult(result.affected_rows, result.changed_rows),
        )

    async def execute_take_first_or_throw(self) -> dict[str, object]:
        return await _first_returning(self._node, self._executor, self._query_id)


@dataclass(frozen=True, slots=True)
class DeleteQueryBuilder(Generic[ResultT]):
    _node: DeleteQueryNode
    _executor: QueryExecutor
    _query_id: str
    _schema: Schema | None = None
    _scope: dict[str, str] | None = None

    @overload
    def where(self, expression: Expression[bool]) -> DeleteQueryBuilder[ResultT]: ...

    @overload
    def where(
        self, expression: str, operator: str, value: object
    ) -> DeleteQueryBuilder[ResultT]: ...

    def where(
        self,
        expression: Expression[bool] | str,
        operator: str | None = None,
        value: object = None,
    ) -> DeleteQueryBuilder[ResultT]:
        predicate = _predicate(expression, operator, value, self._schema, self._scope)
        return replace(
            self, _node=replace(self._node, where=_where(self._node.where, predicate))
        )

    def where_ref(
        self,
        left: OperationExpression | str,
        operator: ComparisonOperator,
        right: OperationExpression | str,
    ) -> DeleteQueryBuilder[ResultT]:
        return self.where(
            Expression(
                BinaryOperationNode(
                    _reference(left, self._schema, self._scope),
                    operator,
                    _reference(right, self._schema, self._scope),
                )
            )
        )

    def returning(
        self,
        *expressions: OperationExpression | str | list[str] | tuple[str, ...],
    ) -> DeleteQueryBuilder[list[dict[str, object]]]:
        node = replace(
            self._node,
            returning=(
                *self._node.returning,
                *_returning_nodes(expressions, self._schema, self._scope),
            ),
        )
        return cast(
            DeleteQueryBuilder[list[dict[str, object]]],
            replace(self, _node=node),
        )

    def compile(self) -> CompiledQuery[ResultT]:
        return cast(
            CompiledQuery[ResultT],
            self._executor.compile_query(self._node, self._query_id),
        )

    async def execute(self) -> ResultT:
        result = await self._executor.execute_query(self._node, self._query_id)
        if self._node.returning:
            return cast(ResultT, list(result.rows))
        return cast(ResultT, DeleteResult(result.affected_rows))

    async def execute_take_first_or_throw(self) -> dict[str, object]:
        return await _first_returning(self._node, self._executor, self._query_id)


async def _first_returning(
    node: InsertQueryNode | UpdateQueryNode | DeleteQueryNode,
    executor: QueryExecutor,
    query_id: str,
) -> dict[str, object]:
    if not node.returning:
        raise InvalidQueryError("returning() is required")
    result = await executor.execute_query(node, query_id)
    if not result.rows:
        raise NoResultError("Query returned no rows")
    return result.rows[0]


def create_insert_builder(
    table: Table[TableRowT, TableInsertT, TableUpdateT, TableColumnsT],
    executor: QueryExecutor,
) -> InsertQueryBuilder[TableInsertT, InsertResult]:
    builder: InsertQueryBuilder[TableInsertT, InsertResult] = InsertQueryBuilder(
        InsertQueryNode(table.to_operation_node()), executor, uuid4().hex
    )
    return builder


def create_update_builder(
    table: Table[TableRowT, TableInsertT, TableUpdateT, TableColumnsT],
    executor: QueryExecutor,
) -> UpdateQueryBuilder[TableUpdateT, UpdateResult]:
    builder: UpdateQueryBuilder[TableUpdateT, UpdateResult] = UpdateQueryBuilder(
        UpdateQueryNode(table.to_operation_node()), executor, uuid4().hex
    )
    return builder


def create_delete_builder(
    table: Table[TableRowT, TableInsertT, TableUpdateT, TableColumnsT],
    executor: QueryExecutor,
) -> DeleteQueryBuilder[DeleteResult]:
    builder: DeleteQueryBuilder[DeleteResult] = DeleteQueryBuilder(
        DeleteQueryNode(table.to_operation_node()), executor, uuid4().hex
    )
    return builder


def create_schema_insert_builder(
    table: str, executor: QueryExecutor, schema: Schema
) -> InsertQueryBuilder[Mapping[str, object], InsertResult]:
    scope = schema.add_table({}, table)
    name = next(iter(scope.values()))
    return InsertQueryBuilder(
        InsertQueryNode(table_node(table)),
        executor,
        uuid4().hex,
        schema,
        scope,
        name,
    )


def create_schema_update_builder(
    table: str, executor: QueryExecutor, schema: Schema
) -> UpdateQueryBuilder[Mapping[str, object], UpdateResult]:
    scope = schema.add_table({}, table)
    name = next(iter(scope.values()))
    return UpdateQueryBuilder(
        UpdateQueryNode(table_node(table)),
        executor,
        uuid4().hex,
        schema,
        scope,
        name,
    )


def create_schema_delete_builder(
    table: str, executor: QueryExecutor, schema: Schema
) -> DeleteQueryBuilder[DeleteResult]:
    scope = schema.add_table({}, table)
    return DeleteQueryBuilder(
        DeleteQueryNode(table_node(table)), executor, uuid4().hex, schema, scope
    )


def _mapping(value: object, *, allow_empty: bool = False) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise TypeError("write values must be a mapping")
    mapping = cast(Mapping[object, object], value)
    if not mapping and not allow_empty:
        raise InvalidQueryError("write values cannot be empty")
    if not all(isinstance(key, str) for key in mapping):
        raise TypeError("write value keys must be strings")
    return cast(Mapping[str, object], mapping)


def _where(current: OperationNode | None, expression: OperationNode) -> OperationNode:
    return AndNode((current, expression)) if current else expression


def _reference(
    column: str | OperationExpression,
    schema: Schema | None,
    scope: dict[str, str] | None,
) -> OperationNode:
    if not isinstance(column, str):
        return column.node
    if schema is None or scope is None:
        raise TypeError("string references require a schema-backed write builder")
    return schema.reference(scope, column)


def _predicate(
    expression: Expression[bool] | str,
    operator: str | None,
    value: object,
    schema: Schema | None,
    scope: dict[str, str] | None,
) -> OperationNode:
    if not isinstance(expression, str):
        return expression.node
    if schema is None or scope is None or operator is None:
        raise TypeError("string predicates require a schema-backed write builder")
    return schema.predicate(scope, expression, operator, value)


def _returning_nodes(
    expressions: tuple[OperationExpression | str | list[str] | tuple[str, ...], ...],
    schema: Schema | None,
    scope: dict[str, str] | None,
) -> tuple[OperationNode, ...]:
    nodes: list[OperationNode] = []
    for expression in expressions:
        items = expression if isinstance(expression, list | tuple) else (expression,)
        for item in items:
            if isinstance(item, str):
                if schema is None or scope is None:
                    raise TypeError(
                        "string returning fields require a schema-backed builder"
                    )
                nodes.append(schema.selection(scope, item))
            else:
                nodes.append(item.node)
    if not nodes:
        raise InvalidQueryError("returning() requires at least one field")
    return tuple(nodes)

from __future__ import annotations

from collections.abc import Mapping
from types import TracebackType
from typing import Generic, TypeVar, overload

from pysely.catalog import Table
from pysely.dialect import Dialect
from pysely.errors import PyselyError
from pysely.query_builder import (
    DeleteQueryBuilder,
    DeleteResult,
    InsertQueryBuilder,
    InsertResult,
    SelectQueryBuilder,
    UpdateQueryBuilder,
    UpdateResult,
)
from pysely.query_builder.schema_query_builder import SchemaQueryBuilder
from pysely.query_builder.write_query_builder import (
    create_delete_builder,
    create_insert_builder,
    create_schema_delete_builder,
    create_schema_insert_builder,
    create_schema_update_builder,
    create_update_builder,
)
from pysely.query_executor import QueryExecutor, QueryPlugin
from pysely.schema import Schema

DatabaseT = TypeVar("DatabaseT")
SchemaT = TypeVar("SchemaT")
RowT = TypeVar("RowT")
InsertT = TypeVar("InsertT")
UpdateT = TypeVar("UpdateT")
ColumnsT = TypeVar("ColumnsT")


class Pysely(Generic[DatabaseT]):
    def __init__(
        self,
        *,
        dialect: Dialect,
        schema: type[DatabaseT] | None = None,
        plugins: tuple[QueryPlugin, ...] = (),
    ) -> None:
        self._executor = QueryExecutor(
            dialect.create_query_compiler(), dialect.driver, plugins
        )
        self._schema = Schema.from_type(schema) if schema is not None else None

    async def __aenter__(self) -> Pysely[DatabaseT]:
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.destroy()

    @classmethod
    def from_executor(
        cls, executor: QueryExecutor, schema: Schema | None = None
    ) -> Pysely[DatabaseT]:
        client: Pysely[DatabaseT] = cls.__new__(cls)
        client._executor = executor
        client._schema = schema
        return client

    @overload
    def select_from(
        self, table: str
    ) -> SchemaQueryBuilder[DatabaseT, object, dict[str, object]]: ...

    @overload
    def select_from(
        self, table: Table[RowT, InsertT, UpdateT, ColumnsT]
    ) -> SelectQueryBuilder[dict[str, object]]: ...

    def select_from(
        self, table: str | Table[RowT, InsertT, UpdateT, ColumnsT]
    ) -> (
        SchemaQueryBuilder[DatabaseT, object, dict[str, object]]
        | SelectQueryBuilder[dict[str, object]]
    ):
        if isinstance(table, str):
            if self._schema is None:
                raise ValueError("Pass schema=Database to use string table references")
            return SchemaQueryBuilder[DatabaseT, object, dict[str, object]].from_name(
                table, self._executor, self._schema
            )
        return SelectQueryBuilder.from_table(table, self._executor)

    @overload
    def insert_into(
        self, table: str
    ) -> InsertQueryBuilder[Mapping[str, object], InsertResult]: ...

    @overload
    def insert_into(
        self, table: Table[RowT, InsertT, UpdateT, ColumnsT]
    ) -> InsertQueryBuilder[InsertT, InsertResult]: ...

    def insert_into(
        self, table: str | Table[RowT, InsertT, UpdateT, ColumnsT]
    ) -> (
        InsertQueryBuilder[Mapping[str, object], InsertResult]
        | InsertQueryBuilder[InsertT, InsertResult]
    ):
        if isinstance(table, str):
            if self._schema is None:
                raise ValueError("Pass schema=Database to use string table references")
            return create_schema_insert_builder(table, self._executor, self._schema)
        return create_insert_builder(table, self._executor)

    @overload
    def update_table(
        self, table: str
    ) -> UpdateQueryBuilder[Mapping[str, object], UpdateResult]: ...

    @overload
    def update_table(
        self, table: Table[RowT, InsertT, UpdateT, ColumnsT]
    ) -> UpdateQueryBuilder[UpdateT, UpdateResult]: ...

    def update_table(
        self, table: str | Table[RowT, InsertT, UpdateT, ColumnsT]
    ) -> (
        UpdateQueryBuilder[Mapping[str, object], UpdateResult]
        | UpdateQueryBuilder[UpdateT, UpdateResult]
    ):
        if isinstance(table, str):
            if self._schema is None:
                raise ValueError("Pass schema=Database to use string table references")
            return create_schema_update_builder(table, self._executor, self._schema)
        return create_update_builder(table, self._executor)

    @overload
    def delete_from(self, table: str) -> DeleteQueryBuilder[DeleteResult]: ...

    @overload
    def delete_from(
        self, table: Table[RowT, InsertT, UpdateT, ColumnsT]
    ) -> DeleteQueryBuilder[DeleteResult]: ...

    def delete_from(
        self, table: str | Table[RowT, InsertT, UpdateT, ColumnsT]
    ) -> DeleteQueryBuilder[DeleteResult]:
        if isinstance(table, str):
            if self._schema is None:
                raise ValueError("Pass schema=Database to use string table references")
            return create_schema_delete_builder(table, self._executor, self._schema)
        return create_delete_builder(table, self._executor)

    def transaction(self) -> TransactionContext[DatabaseT]:
        return TransactionContext(self._executor, self._schema)

    def connection(self) -> ConnectionContext[DatabaseT]:
        return ConnectionContext(self._executor, self._schema)

    async def destroy(self) -> None:
        await self._executor.destroy()


class ConnectionContext(Generic[DatabaseT]):
    _transaction = False

    def __init__(self, executor: QueryExecutor, schema: Schema | None = None) -> None:
        self._executor = executor
        self._schema = schema
        self._scoped: QueryExecutor | None = None
        self._entered = False

    async def __aenter__(self) -> Pysely[DatabaseT]:
        self._executor.require_root()
        if self._entered:
            raise PyselyError("This connection scope is already active")
        driver = self._executor.driver
        if driver is None:
            kind = "Transactions" if self._transaction else "Connection scopes"
            raise RuntimeError(f"{kind} require a configured driver")
        self._entered = True
        try:
            await driver.init()
            connection = await driver.acquire_connection()
            try:
                if self._transaction:
                    await connection.begin()
                self._scoped = self._executor.with_connection(connection)
                return Pysely[DatabaseT].from_executor(self._scoped, self._schema)
            except BaseException:
                await driver.release_connection(connection)
                raise
        except BaseException:
            self._entered = False
            raise

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        driver = self._executor.driver
        scoped = self._scoped
        if driver is None or scoped is None or scoped.connection is None:
            return
        connection = scoped.connection
        try:
            try:
                await scoped.close_scope()
                if self._transaction and exc_type is None:
                    await connection.commit()
            except BaseException:
                if self._transaction:
                    await connection.rollback()
                raise
            if self._transaction and exc_type is not None:
                await connection.rollback()
        finally:
            try:
                await driver.release_connection(connection)
            finally:
                self._scoped = None
                self._entered = False


class TransactionContext(ConnectionContext[DatabaseT]):
    _transaction = True


def Database(
    *,
    schema: type[SchemaT],
    dialect: Dialect,
    plugins: tuple[QueryPlugin, ...] = (),
) -> Pysely[SchemaT]:
    """Build a plain runtime-validated client. Typed schemas use .connect()."""
    return Pysely(schema=schema, dialect=dialect, plugins=plugins)

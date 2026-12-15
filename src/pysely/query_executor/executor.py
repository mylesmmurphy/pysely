from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Protocol

from pysely.driver import DatabaseConnection, Driver, QueryResult
from pysely.errors import ClosedClientError, PyselyError, UnsupportedFeatureError
from pysely.operation_node import RootOperationNode
from pysely.query_compiler import CompiledQuery, QueryCompiler


class QueryPlugin(Protocol):
    def transform_query(
        self, query: RootOperationNode, query_id: str
    ) -> RootOperationNode: ...

    def transform_result(
        self, result: QueryResult[dict[str, object]], query_id: str
    ) -> QueryResult[dict[str, object]]: ...


@dataclass(slots=True)
class _ConnectionScope:
    """A scoped client and all its builders share one lifetime and one cursor."""

    active: bool = True
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    def check_active(self) -> None:
        if not self.active:
            raise ClosedClientError("The connection scope has ended")

    async def close(self) -> None:
        self.active = False
        # Let an in-flight statement finish before commit, rollback or release.
        # Cancellation during the wait must still reach transaction cleanup.
        cancelled = None
        while self.lock.locked():
            try:
                async with self.lock:
                    break
            except asyncio.CancelledError as error:
                cancelled = error
        if cancelled is not None:
            raise cancelled


@dataclass(frozen=True, slots=True)
class QueryExecutor:
    compiler: QueryCompiler
    driver: Driver | None = None
    plugins: tuple[QueryPlugin, ...] = ()
    connection: DatabaseConnection | None = None
    _scope: _ConnectionScope = field(
        default_factory=_ConnectionScope, init=False, repr=False, compare=False
    )

    def compile_query(
        self, query: RootOperationNode, query_id: str
    ) -> CompiledQuery[dict[str, object]]:
        transformed = query
        for plugin in self.plugins:
            candidate = plugin.transform_query(transformed, query_id)
            if type(candidate) is not type(transformed):
                raise TypeError("Query plugins must preserve the root operation type")
            transformed = candidate
        return self.compiler.compile(transformed, query_id)

    async def execute_query(
        self, query: RootOperationNode, query_id: str
    ) -> QueryResult[dict[str, object]]:
        self._scope.check_active()
        compiled = self.compile_query(query, query_id)
        driver = self.driver
        if driver is None:
            raise PyselyError("This dialect is configured for compilation only")
        if compiled.binding_profile != driver.binding_profile_name:
            raise PyselyError(
                "Compiled query binding profile does not match the configured driver"
            )

        if self.connection is not None:
            async with self._scope.lock:
                self._scope.check_active()
                result = await self.connection.execute_query(compiled)
        else:
            await driver.init()
            connection = await driver.acquire_connection()
            try:
                result = await connection.execute_query(compiled)
            finally:
                await driver.release_connection(connection)

        for plugin in self.plugins:
            result = plugin.transform_result(result, query_id)
        return result

    def with_connection(self, connection: DatabaseConnection) -> QueryExecutor:
        return QueryExecutor(self.compiler, self.driver, self.plugins, connection)

    def require_root(self) -> None:
        self._scope.check_active()
        if self.connection is not None:
            raise UnsupportedFeatureError(
                "Only the root client can open a scope or destroy the driver"
            )

    async def close_scope(self) -> None:
        await self._scope.close()

    async def destroy(self) -> None:
        self.require_root()
        if self.driver:
            await self.driver.destroy()

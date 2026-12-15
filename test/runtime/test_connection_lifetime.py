from __future__ import annotations

import asyncio
from collections.abc import Mapping

import aiosqlite
import pytest

from pysely import (
    ClosedClientError,
    PostgresDialect,
    Pysely,
    PyselyError,
    SqliteDialect,
    UnsupportedFeatureError,
)
from test.driver.test_postgres_driver import FakeConnection, FakePool
from test.fixtures.generated import users
from test.fixtures.schema import DatabaseSchema


@pytest.mark.parametrize("transaction", [True, False])
async def test_scoped_builders_expire_before_connection_reuse(
    transaction: bool,
) -> None:
    database = await aiosqlite.connect(":memory:", isolation_level=None)
    await database.executescript(
        "create table person (id integer, first_name text);"
        "insert into person values (1, 'Ada');"
    )
    async with DatabaseSchema.connect(dialect=SqliteDialect(database=database)) as db:
        async with db.transaction() if transaction else db.connection() as scoped:
            read = scoped.select_from("person").select("first_name")
            write = scoped.update_table("person").set({"first_name": "Changed"})
            assert (await read.execute_take_first_or_throw())["first_name"] == "Ada"

        async with db.transaction() as current:
            with pytest.raises(ClosedClientError):
                await read.execute()
            with pytest.raises(ClosedClientError):
                await write.execute()
            with pytest.raises(ClosedClientError):
                await scoped.select_from("person").select("id").execute()
            with pytest.raises(ClosedClientError):
                async with scoped.transaction():
                    pytest.fail("expired client opened a new transaction")
            with pytest.raises(ClosedClientError):
                await scoped.destroy()
            row = await current.select_from("person").select("first_name").execute()
            assert row[0]["first_name"] == "Ada"


@pytest.mark.parametrize("transaction", [True, False])
async def test_scoped_clients_cannot_reacquire_or_destroy(transaction: bool) -> None:
    pool = FakePool()
    async with Pysely[object](dialect=PostgresDialect(pool=pool)) as db:
        async with db.transaction() if transaction else db.connection() as scoped:
            with pytest.raises(UnsupportedFeatureError):
                async with scoped.transaction():
                    pytest.fail("nested transaction acquired a second connection")
            with pytest.raises(UnsupportedFeatureError):
                async with scoped.connection():
                    pytest.fail("nested connection acquired a second connection")
            with pytest.raises(UnsupportedFeatureError):
                await scoped.destroy()
            await scoped.select_from(users).select(users.c.id).execute()
        assert not pool.closed
        assert pool.acquired == pool.released == 1
    assert pool.closed


async def test_sqlite_root_client_cannot_wait_for_its_own_scope() -> None:
    database = await aiosqlite.connect(":memory:", isolation_level=None)
    await database.execute("create table person (id integer)")
    async with DatabaseSchema.connect(dialect=SqliteDialect(database=database)) as db:
        async with asyncio.timeout(2), db.transaction() as tx:
            with pytest.raises(PyselyError, match="already holds"):
                async with db.connection():
                    pytest.fail("SQLite connection acquired twice")
            with pytest.raises(PyselyError, match="already holds"):
                await db.select_from("person").select("id").execute()
            with pytest.raises(PyselyError, match="already holds"):
                await db.destroy()
            await tx.select_from("person").select("id").execute()
        await db.select_from("person").select("id").execute()


@pytest.mark.parametrize("fail_commit", [True, False])
async def test_rollback_expires_saved_queries(fail_commit: bool) -> None:
    pool = FakePool()
    if fail_commit:
        pool.connection.fail_on = "commit"
    async with Pysely[object](dialect=PostgresDialect(pool=pool)) as db:
        scope = db.transaction()
        query = None
        with pytest.raises(RuntimeError, match="failed"):
            async with scope as tx:
                query = tx.delete_from(users)
                if not fail_commit:
                    raise RuntimeError("body failed")
        assert query is not None
        assert pool.connection.commands[-1] == ("rollback", ())
        pool.connection.fail_on = None
        async with scope:
            with pytest.raises(ClosedClientError):
                await query.execute()
        assert pool.acquired == pool.released == 2


async def test_scope_recovers_from_begin_failure_and_rejects_reentry() -> None:
    pool = FakePool()
    async with Pysely[object](dialect=PostgresDialect(pool=pool)) as db:
        scope = db.transaction()
        pool.connection.fail_on = "begin"
        with pytest.raises(RuntimeError, match="begin failed"):
            async with scope:
                pytest.fail("transaction began despite failed begin")
        assert pool.acquired == pool.released == 1
        pool.connection.fail_on = None
        async with scope:
            with pytest.raises(PyselyError, match="already active"):
                async with scope:
                    pytest.fail("the same context was entered twice")
        assert pool.acquired == pool.released == 2


class BlockingConnection(FakeConnection):
    def __init__(self) -> None:
        super().__init__()
        self.started = asyncio.Event()
        self.resume = asyncio.Event()

    async def fetch(self, sql: str, *parameters: object) -> list[Mapping[str, object]]:
        self.started.set()
        await self.resume.wait()
        return await super().fetch(sql, *parameters)


@pytest.mark.parametrize("cancel", [True, False])
async def test_exit_waits_for_active_query_and_rejects_queued_query(
    cancel: bool,
) -> None:
    pool = FakePool()
    connection = BlockingConnection()
    pool.connection = connection
    async with Pysely[object](dialect=PostgresDialect(pool=pool)) as db:
        scope = db.transaction()
        tx = await scope.__aenter__()
        query = tx.select_from(users).select(users.c.id)
        active = asyncio.create_task(query.execute())
        await connection.started.wait()
        queued = asyncio.create_task(query.execute())
        closing = asyncio.create_task(scope.__aexit__(None, None, None))
        await asyncio.sleep(0)
        if cancel:
            closing.cancel()
            await asyncio.sleep(0)
        assert pool.released == 0
        assert connection.commands == [("begin", ())]
        connection.resume.set()
        await active
        with pytest.raises(ClosedClientError):
            await queued
        if cancel:
            with pytest.raises(asyncio.CancelledError):
                await closing
        else:
            await closing
        assert len(connection.commands) == 3
        assert connection.commands[-1] == ("rollback" if cancel else "commit", ())
        assert pool.acquired == pool.released == 1

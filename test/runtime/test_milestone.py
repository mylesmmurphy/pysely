import sqlite3

import aiosqlite
import pytest

from pysely import InvalidQueryError, SqliteDialect, UnsupportedFeatureError
from pysely.migrations import CreateTable, Migration, migrate
from test.fixtures.dialects import mysql_dialect, postgres_dialect
from test.fixtures.schema import DatabaseSchema


def test_migrations(tmp_path):
    path = str(tmp_path / "example.db")
    table = (
        CreateTable("item")
        .column("id", "integer", primary_key=True)
        .column("label", "text")
    )
    first = Migration(
        "base", (table.compile(), table.index("labels", "label")), (table.drop(),)
    )
    broken = Migration(
        "broken",
        ("create table tmp(x)", "insert into missing values (1)"),
        ("drop table tmp",),
    )
    migrate(path, [first])
    migrate(path, [first])
    with pytest.raises(sqlite3.Error):
        migrate(path, [first, broken])
    with pytest.raises(InvalidQueryError):
        migrate(path, [])
    db = sqlite3.connect(path)
    try:
        assert not db.execute(
            "select name from sqlite_master where name='tmp'"
        ).fetchall()
        migrate(path, [first], target=0)
        assert not db.execute(
            "select name from sqlite_master where name='item'"
        ).fetchall()
    finally:
        db.close()


async def test_keyset_aggregates_upserts_and_default_rows():
    conn = await aiosqlite.connect(":memory:", isolation_level=None)
    await conn.execute(
        "create table person(id integer primary key, first_name text default 'A', "
        "last_name text, status text default 'active')"
    )
    async with DatabaseSchema.connect(dialect=SqliteDialect(database=conn)) as db:
        insert = db.insert_into("person")
        assert await insert.values({}).returning(
            "id"
        ).execute_take_first_or_throw() == {"id": 1}
        await insert.values_many(
            [{"first_name": "B", "id": 2}, {"id": 3, "first_name": "C"}]
        ).execute()
        await (
            insert.values({"id": 2, "first_name": "D"})
            .on_conflict("id", update=["first_name"])
            .execute()
        )
        await insert.values({"id": 2, "first_name": "E"}).on_conflict("id").execute()
        q = db.select_from("person").select("id").select("first_name")
        assert [row["first_name"] async for row in q.stream("id", batch_size=1)] == [
            "A",
            "D",
            "C",
        ]
        assert [r["id"] for r in await q.page("id", after=1, size=1).execute()] == [2]
        grouped = (
            db.select_from("person")
            .select("status")
            .group_by("status")
            .aggregate("count", "*", "n")
            .aggregate("avg", "id", "mean")
            .aggregate("max", "id", "high")
            .aggregate("min", "id", "low")
            .aggregate("sum", "id", "total")
        )
        for outer in [grouped.as_cte("stats"), grouped.as_subquery("stats")]:
            row = await outer.where("n", ">", 2).execute_take_first_or_throw()
            assert row.to_dict() == dict(
                status="active", n=3, mean=2, high=3, low=1, total=6
            )
            with pytest.raises(InvalidQueryError):
                outer.where("id", "=", 2)
        with pytest.raises(InvalidQueryError):
            insert.values_many([{"id": 1}, {"first_name": "x"}])
        with pytest.raises(InvalidQueryError):
            q.order_by("id").page("id")
        with pytest.raises(InvalidQueryError):
            insert.values({"id": 1}).on_conflict("id", update=["status"]).compile()


def test_dialect_specific_compilation():
    db = DatabaseSchema.connect(dialect=postgres_dialect())
    query = db.select_from("person").select("id").where("status", "=", "active")
    compiled = query.as_cte("active_people").where("id", ">", 1).compile()
    assert compiled.parameters == ("active", 1)
    assert compiled.sql.startswith('with "active_people" as')
    assert "default values" in db.insert_into("person").values({}).compile().sql
    mysql = DatabaseSchema.connect(dialect=mysql_dialect())
    assert "() values ()" in mysql.insert_into("person").values({}).compile().sql
    with pytest.raises(UnsupportedFeatureError):
        mysql.insert_into("person").values({"id": 1}).on_conflict("id").compile()


def test_migrations_cannot_commit_partial_batches(tmp_path):
    path = str(tmp_path / "broken.db")
    bad = Migration("partial", ("create table t(x)", "commit"), ("drop table t",))
    with pytest.raises(sqlite3.Error):
        migrate(path, [bad])
    db = sqlite3.connect(path)
    try:
        assert not db.execute(
            "select name from sqlite_master where name='t'"
        ).fetchall()
    finally:
        db.close()

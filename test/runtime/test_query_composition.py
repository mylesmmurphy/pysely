"""Scope and paging regressions for composed string queries."""

import runpy

import aiosqlite
import pytest

from pysely import MssqlDialect, Pysely, SqliteDialect
from test.fixtures.dialects import mysql_dialect, postgres_dialect, sqlite_dialect
from test.fixtures.schema import DatabaseSchema
from test.runtime.test_schema_queries import SQLITE_FIXTURE


async def test_later_join_qualifies_previous_references_in_their_original_scope():
    connection = await aiosqlite.connect(":memory:", isolation_level=None)
    async with Pysely(
        schema=DatabaseSchema, dialect=SqliteDialect(database=connection)
    ) as db:
        await connection.executescript(SQLITE_FIXTURE)
        before = (
            db.select_from("person as p")
            .select_as("id", "person_id")
            .where(lambda eb: eb.or_(eb("id", "=", 1), eb.ref("id", "=", "id")))
            .where_ref("id", "=", "id")
            .group_by("id")
            .having(lambda eb: eb("id", ">", 0))
            .order_by("id")
            .order_by("person_id")
        )
        joined = before.inner_join("pet", "p.id", "pet.owner_id")
        assert joined.compile().sql == (
            'select "p"."id" as "person_id" from "person" as "p" '
            'inner join "pet" on "p"."id" = "pet"."owner_id" '
            'where (("p"."id" = ? or "p"."id" = "p"."id") and "p"."id" = "p"."id") '
            'group by "p"."id" having "p"."id" > ? '
            'order by "p"."id" asc, "person_id" asc'
        )
        assert await joined.execute() == [{"person_id": 1}]
        assert before.compile().sql.startswith('select "id" as "person_id"')
        assert await before.execute() == [{"person_id": 1}, {"person_id": 2}]


def test_join_preserves_set_operand_scope_and_resolves_later_collisions():
    db = DatabaseSchema.connect(dialect=postgres_dialect())
    query = (
        db.select_from("person")
        .select("id")
        .union_all(db.select_from("toy").select("id"))
        .inner_join("pet", "person.id", "pet.owner_id")
    )
    assert query.compile().sql == (
        'select "person"."id" from "person" '
        'inner join "pet" on "person"."id" = "pet"."owner_id" '
        'union all select "id" from "toy"'
    )
    later = (
        Pysely(schema=DatabaseSchema, dialect=postgres_dialect())
        .select_from("person")
        .inner_join("pet", "person.id", "pet.owner_id")
        .select("name")
        .left_join("toy", "pet.id", "toy.pet_id")
    )
    assert later.compile().sql.startswith('select "pet"."name" from "person"')


@pytest.mark.parametrize(
    ("name", "dialect", "suffix"),
    [
        ("postgres", postgres_dialect(), "offset $1"),
        ("mysql", mysql_dialect(), "limit 18446744073709551615 offset %s"),
        ("sqlite", sqlite_dialect(), "limit -1 offset ?"),
    ],
)
def test_standalone_offset_matches_the_playground(name, dialect, suffix):
    playground = runpy.run_path("docs/assets/playground.py")["compilation_dialect"]
    assert playground(name).binding_profile == dialect.binding_profile
    db = DatabaseSchema.connect(dialect=dialect)
    query = db.select_from("person").select("id").order_by("id").offset(1)
    assert query.compile().sql.endswith(suffix)
    assert query.compile().parameters == (1,)
    assert query.limit(0).compile().parameters == (0, 1)


async def test_sqlite_set_operations_preserve_each_right_branch():
    connection = await aiosqlite.connect(":memory:", isolation_level=None)
    async with DatabaseSchema.connect(dialect=SqliteDialect(database=connection)) as db:
        await connection.executescript(SQLITE_FIXTURE)
        people = db.select_from("person").select("id")
        pets = db.select_from("pet").select("id")
        second = await people.order_by("id").offset(1).execute()
        assert [row["id"] for row in second] == [2]
        limited = people.union_all(pets.order_by("id", "desc").limit(1)).order_by("id")
        assert [row["id"] for row in await limited.execute()] == [1, 2, 11]
        paged = people.union_all(pets.order_by("id").offset(1)).order_by("id").offset(1)
        assert [row["id"] for row in await paged.execute()] == [2, 11]
        nested = people.union_all(pets.except_(people)).order_by("id")
        assert [row["id"] for row in await nested.execute()] == [1, 2, 10, 11]


def test_nested_paging_parameters_follow_sql_order():
    db = DatabaseSchema.connect(dialect=postgres_dialect())
    people = db.select_from("person").select("id").where("id", ">", 0)
    pets = db.select_from("pet").select("id").where("id", "<", 20)
    query = (
        people.union_all(pets.order_by("id", "desc").limit(2).offset(1))
        .order_by("id")
        .limit(3)
        .compile()
    )
    assert query.sql == (
        'select "id" from "person" where "id" > $1 union all select * from '
        '(select "id" from "pet" where "id" < $2 order by "id" desc '
        'limit $3 offset $4) as "_pysely_set" order by "id" asc limit $5'
    )
    assert query.parameters == (0, 20, 2, 1, 3)
    chained = people.union(pets).intersect(people).compile()
    assert chained.sql == (
        'select * from (select "id" from "person" where "id" > $1 '
        'union select "id" from "pet" where "id" < $2) as "_pysely_set" '
        'intersect select "id" from "person" where "id" > $3'
    )
    assert chained.parameters == (0, 20, 0)


def test_sql_server_ordered_set_operand_has_required_offset():
    db = DatabaseSchema.connect(dialect=MssqlDialect())
    people = db.select_from("person").select("id")
    pets = db.select_from("pet").select("id").order_by("id")
    assert (
        people.union(pets)
        .compile()
        .sql.endswith(
            "union select * from (select [id] from [pet] order by [id] asc "
            "offset 0 rows) as [_pysely_set]"
        )
    )
    assert people.union(pets.limit(2)).compile().parameters == (0, 2)

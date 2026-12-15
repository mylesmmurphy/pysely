from __future__ import annotations

import sqlite3
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from pysely.introspect import (
    MYSQL_TYPES,
    POSTGRES_TYPES,
    SQLITE_TYPES,
    IntrospectedColumn,
    IntrospectedTable,
    introspect_mysql,
    introspect_postgres,
    introspect_sqlite,
    parse_overrides,
    render_tables,
)
from pysely.typgen import SchemaError, generate

ROOT = Path(__file__).parents[2]


def sqlite_fixture(path: Path) -> None:
    connection = sqlite3.connect(path)
    connection.executescript(
        """
        create table person (
            id integer primary key,
            first_name text not null,
            last_name text,
            score real not null default 0
        );
        create table pet (
            id integer primary key,
            owner_id integer not null references person(id),
            name varchar(80) not null,
            born date
        );
        """
    )
    connection.close()


def test_sqlite_introspection_reads_types_nullability_and_keys(tmp_path: Path) -> None:
    sqlite_fixture(tmp_path / "app.db")
    tables = introspect_sqlite(str(tmp_path / "app.db"))
    assert [table.name for table in tables] == ["person", "pet"]
    person, pet = tables
    assert [
        (c.name, c.sql_type, c.nullable, c.primary_key) for c in person.columns
    ] == [
        ("id", "INTEGER", False, True),
        ("first_name", "TEXT", False, False),
        ("last_name", "TEXT", True, False),
        ("score", "REAL", False, False),
    ]
    assert person.columns[3].default == "0"
    assert pet.columns[1].foreign_key == "person.id"
    source = render_tables(tables, SQLITE_TYPES, dialect="sqlite")
    assert "class PersonTable:" in source
    assert "from pysely import Generated, SchemaDefinition" in source
    assert "    id: Generated[int]  # primary key" in source
    assert "    last_name: str | None" in source
    assert "    score: Generated[float]  # default 0" in source
    assert "    owner_id: int  # references person.id" in source
    assert "    born: str | None" in source
    assert source.endswith(
        "class DatabaseSchema(SchemaDefinition):\n"
        "    person: PersonTable\n    pet: PetTable\n"
    )
    # The output feeds the generator unchanged.
    generated = generate(source)
    assert "class PersonQuery(" in generated


def test_sqlite_rowid_and_computed_columns(tmp_path: Path) -> None:
    path = tmp_path / "db.sqlite"
    connection = sqlite3.connect(path)
    try:
        connection.executescript(
            """
            create table calc (
                id integer primary key autoincrement,
                original integer not null,
                doubled integer as (original * 2) stored not null,
                optional text as (nullif(original, 0)) virtual,
                nickname text default 'guest'
            );
            create table paired (
                first_id integer not null, second_id integer not null,
                primary key(first_id, second_id)
            );
            create table explicit (custom_id integer primary key) without rowid;
            create table descending (desc_id integer primary key desc);
            create table short_type (short_id int primary key not null);
            """
        )
    finally:
        connection.close()
    tables = introspect_sqlite(str(path))
    source = render_tables(tables, SQLITE_TYPES, dialect="sqlite")
    assert "from pysely import Generated, GeneratedAlways, SchemaDefinition" in source
    assert "    id: Generated[int]  # primary key" in source
    assert "    doubled: GeneratedAlways[int]\n" in source
    assert "    optional: GeneratedAlways[str | None]\n" in source
    assert "    nickname: Generated[str | None]  # default 'guest'" in source
    for name in ("first_id", "second_id", "custom_id", "short_id"):
        assert f"    {name}: int  # primary key" in source
    # A descending inline key is a nullable, indexed column in SQLite.
    assert "    desc_id: int | None  # primary key" in source
    generate(source)


async def test_postgres_identity_and_computed_columns(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    base = {
        "table_name": "invoice",
        "data_type": "integer",
        "nullable": False,
        "column_default": None,
        "is_generated": "NEVER",
        "identity_generation": None,
    }
    rows = [
        {**base, "column_name": "id", "identity_generation": "ALWAYS"},
        {**base, "column_name": "sequence", "identity_generation": "BY DEFAULT"},
        {**base, "column_name": "amount", "column_default": "0"},
        {**base, "column_name": "tax", "is_generated": "ALWAYS", "nullable": True},
        {**base, "column_name": "customer_id"},
    ]
    connection = AsyncMock()
    connection.fetch.side_effect = [rows, [], []]
    driver = SimpleNamespace(connect=AsyncMock(return_value=connection))
    monkeypatch.setitem(sys.modules, "asyncpg", driver)
    tables = await introspect_postgres("test")
    connection.close.assert_awaited_once()
    assert "c.identity_generation" in connection.fetch.await_args_list[0].args[0]
    source = render_tables(tables, POSTGRES_TYPES, dialect="postgres")
    assert "    id: GeneratedAlways[int]\n" in source
    assert "    sequence: Generated[int]\n" in source
    assert "    amount: Generated[int]  # default 0" in source
    assert "    tax: GeneratedAlways[int | None]\n" in source
    assert "    customer_id: int\n" in source


async def test_mysql_default_generated_is_writable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = [
        ("item", "id", "int", "int", 0, None, "auto_increment", "PRI"),
        ("item", "price", "int", "int", 0, "10", "", ""),
        ("item", "rank", "int", "int", 0, None, "DEFAULT_GENERATED", ""),
        ("item", "tax", "int", "int", 1, None, "VIRTUAL GENERATED", ""),
        ("item", "total", "int", "int", 0, None, "STORED GENERATED", ""),
        ("item", "units", "int", "int", 0, None, "", ""),
    ]
    cursor = AsyncMock()
    cursor.fetchall.side_effect = [rows, []]
    manager = AsyncMock()
    manager.__aenter__.return_value = cursor
    connection = SimpleNamespace(cursor=lambda: manager, ensure_closed=AsyncMock())
    driver = SimpleNamespace(connect=AsyncMock(return_value=connection))
    monkeypatch.setitem(sys.modules, "asyncmy", driver)
    tables = await introspect_mysql("test")
    connection.ensure_closed.assert_awaited_once()
    source = render_tables(tables, MYSQL_TYPES, dialect="mysql")
    assert "    id: Generated[int]  # primary key" in source
    assert "    price: Generated[int]  # default 10" in source
    assert "    rank: Generated[int]\n" in source
    assert "    tax: GeneratedAlways[int | None]\n" in source
    assert "    total: GeneratedAlways[int]\n" in source
    assert "    units: int\n" in source


def test_render_maps_enums_defaults_and_imports() -> None:
    tables = [
        IntrospectedTable(
            "order_line",
            (
                IntrospectedColumn(
                    "id", "bigint", False, generated=True, primary_key=True
                ),
                IntrospectedColumn(
                    "status", "order_status", False, enum_values=("new", "paid")
                ),
                IntrospectedColumn("total", "numeric", True),
                IntrospectedColumn("placed_at", "timestamp with time zone", False),
                IntrospectedColumn("payload", "jsonb", True),
            ),
            "public",
        )
    ]
    source = render_tables(tables, POSTGRES_TYPES, dialect="postgres")
    assert (
        "from decimal import Decimal" in source
        and "from datetime import datetime" in source
    )
    assert "from typing import Literal" in source
    assert "class OrderLineTable:\n    # public.order_line\n" in source
    assert "    id: GeneratedAlways[int]  # primary key" in source
    assert '    status: Literal["new", "paid"]' in source
    assert "    total: Decimal | None" in source
    assert "    placed_at: datetime" in source
    assert "    payload: object" in source
    assert "    order_line: OrderLineTable" in source


def test_unknown_types_fail_unless_overridden_or_degraded() -> None:
    tables = [
        IntrospectedTable(
            "geo",
            (
                IntrospectedColumn("id", "int", False),
                IntrospectedColumn("shape", "geometry", True),
            ),
        )
    ]
    with pytest.raises(SchemaError, match="no Python type for 'geometry'"):
        render_tables(tables, MYSQL_TYPES, dialect="mysql")
    degraded = render_tables(tables, MYSQL_TYPES, dialect="mysql", unknown="object")
    assert "    shape: object" in degraded
    overridden = render_tables(
        tables, MYSQL_TYPES, dialect="mysql", overrides={"geo.shape": "bytes"}
    )
    assert "    shape: bytes | None" in overridden
    with pytest.raises(SchemaError, match="unknown columns: geo.missing"):
        render_tables(
            tables, MYSQL_TYPES, dialect="mysql", overrides={"geo.missing": "int"}
        )
    with pytest.raises(SchemaError, match="table.column=Type"):
        parse_overrides(["shape=bytes"])


def test_cli_writes_tables_from_sqlite_without_credentials(tmp_path: Path) -> None:
    sqlite_fixture(tmp_path / "app.db")
    output = tmp_path / "tables.py"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pysely.cli",
            "introspect",
            "--dialect",
            "sqlite",
            "--url",
            str(tmp_path / "app.db"),
            "--override",
            "pet.born=date",
            "-o",
            str(output),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    source = output.read_text()
    assert str(tmp_path) not in source
    assert "from datetime import date" in source and "    born: date | None" in source
    generated = subprocess.run(
        [
            sys.executable,
            "-m",
            "pysely.cli",
            "typgen",
            str(output),
            "-o",
            str(tmp_path / "tables.pyi"),
        ],
        capture_output=True,
        text=True,
    )
    assert generated.returncode == 0, generated.stderr

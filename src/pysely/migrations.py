"""SQLite schema builders and ordered, transactional migrations."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import Literal

from pysely.errors import InvalidQueryError

Storage = Literal["integer", "text", "real", "blob", "numeric"]


def _quote(name: str) -> str:
    if not name or "\x00" in name:
        raise InvalidQueryError("Invalid SQLite identifier")
    return '"' + name.replace('"', '""') + '"'


@dataclass(frozen=True)
class CreateTable:
    name: str
    columns: tuple[str, ...] = ()

    def column(
        self,
        name: str,
        storage: Storage,
        *,
        primary_key: bool = False,
        nullable: bool = False,
        unique: bool = False,
        references: tuple[str, str] | None = None,
    ) -> CreateTable:
        if storage not in {"integer", "text", "real", "blob", "numeric"}:
            raise InvalidQueryError("Unknown SQLite storage type")
        sql = f"{_quote(name)} {storage}"
        if primary_key:
            sql += " primary key"
        if not nullable:
            sql += " not null"
        if unique:
            sql += " unique"
        if references:
            sql += f" references {_quote(references[0])} ({_quote(references[1])})"
        return replace(self, columns=(*self.columns, sql))

    def compile(self) -> str:
        if not self.columns:
            raise InvalidQueryError("A table must have columns")
        return f"create table {_quote(self.name)} ({', '.join(self.columns)})"

    def index(self, name: str, *columns: str, unique: bool = False) -> str:
        if not columns:
            raise InvalidQueryError("An index must have columns")
        keys = ", ".join(map(_quote, columns))
        prefix = "create unique index" if unique else "create index"
        return f"{prefix} {_quote(name)} on {_quote(self.name)} ({keys})"

    def drop(self) -> str:
        return f"drop table {_quote(self.name)}"


@dataclass(frozen=True)
class Migration:
    name: str
    up: tuple[str, ...]
    down: tuple[str, ...]

    @property
    def checksum(self) -> str:
        return hashlib.sha256(json.dumps([self.up, self.down]).encode()).hexdigest()


def migrate(
    database: str, migrations: Sequence[Migration], *, target: int | None = None
) -> None:
    """Apply trusted, single-statement SQL steps up or down to a migration count."""
    count = len(migrations) if target is None else target
    if not 0 <= count <= len(migrations):
        raise ValueError("Invalid target migration count")
    if len({m.name for m in migrations}) != len(migrations):
        raise ValueError("Duplicate migration names")
    if any(not m.name or not m.up or not m.down for m in migrations):
        raise ValueError("Each migration needs a name, up and down steps")
    db = sqlite3.connect(database, isolation_level=None)
    try:
        db.execute("pragma foreign_keys = on")
        db.execute("begin immediate")
        db.execute(
            "create table if not exists _pysely_migrations "
            "(position integer primary key, name text unique, checksum text)"
        )
        history = db.execute(
            "select position, name, checksum from _pysely_migrations order by position"
        ).fetchall()
        expected = [
            (i, m.name, m.checksum) for i, m in enumerate(migrations[: len(history)])
        ]
        if history != expected:
            raise InvalidQueryError("Migration history has changed")

        def authorize(action: int, *_: object) -> int:
            if action in {sqlite3.SQLITE_TRANSACTION, sqlite3.SQLITE_SAVEPOINT}:
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        def apply(steps: tuple[str, ...]) -> None:
            db.set_authorizer(authorize)
            try:
                for sql in steps:
                    db.execute(sql)
            finally:
                db.set_authorizer(None)

        for index in reversed(range(count, len(history))):
            apply(migrations[index].down)
            db.execute("delete from _pysely_migrations where position = ?", (index,))
        for index in range(len(history), count):
            m = migrations[index]
            apply(m.up)
            db.execute(
                "insert into _pysely_migrations values (?, ?, ?)",
                (index, m.name, m.checksum),
            )
        db.execute("commit")
    finally:
        # Closing an uncommitted connection rolls back failed DDL and history.
        db.close()

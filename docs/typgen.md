# Type generation

`pysely typgen` generates **only a `.pyi` type stub**.
There is no generated runtime module, query implementation, or database implementation.

Python never loads the stub. You can leave it out of a runtime-only deployment.

## Three files, three jobs

| File | Who writes it? | Purpose |
| --- | --- | --- |
| `dbschema.py` | You | Table and column declarations |
| `dbschema.pyi` | `pysely typgen` | Editor completion and static checks |
| `db.py` | You | Dialect and connection setup |

Keep application logic outside the schema module. The generator reads declarations
without importing your code or connecting to a database.

## 1. Define the schema

```python
# dbschema.py
from pysely import Generated, SchemaDefinition


class PersonTable:
    id: Generated[int]
    name: str


class PetTable:
    id: Generated[int]
    owner_id: int
    name: str


class DatabaseSchema(SchemaDefinition):
    person: PersonTable
    pet: PetTable
```

The schema describes existing SQL tables. It does not create them.

### Declare write behavior

| Declaration | Insert | Update | Read |
| --- | --- | --- | --- |
| `name: str` | Required | Optional | `str` |
| `nickname: str \| None` | Optional | Optional | `str \| None` |
| `id: Generated[int]` | Optional | Optional | `int` |
| `size: GeneratedAlways[int]` | Excluded | Excluded | `int` |

Import `Generated` and `GeneratedAlways` from `pysely`. Use the marker on the
outside, as in `Generated[str | None]`. Choose `Generated` for defaults and
overridable IDs, and `GeneratedAlways` for computed or read-only columns.
Review the markers after introspection. The database enforces required values
and constraints at execution. Schema-backed builders also reject writes to
read-only columns at runtime.

## 2. Generate the stub

```bash
pysely typgen dbschema.py
```

This writes `dbschema.pyi` beside `dbschema.py`. Regenerate existing stubs
when upgrading. The join type parameters changed, so check helpers that
explicitly annotate `DatabaseQuery`. The generated write types use closed
`TypedDict` definitions. CI checks them with mypy 2.4.1 and Pyright 1.1.414.

- The handwritten source is never overwritten.
- With one schema, `--output` must name that same adjacent stub.
- Commit both files and regenerate after schema edits.

For multiple schemas, list their paths in one command. Each gets its own adjacent
stub. No configuration file is needed.

```bash
pysely typgen dbschema.py billing/dbschema.py
```

### Refresh on save

```bash
pysely init
pysely dev
```

Run `init` once in a new project. It creates `dbschema.py` and its stub and
refuses to overwrite either file. For existing schemas skip `init`.
`dev` watches `dbschema.py` by default. You can also list paths explicitly.

```bash
pysely typgen --watch dbschema.py billing/dbschema.py
```

The watcher checks file contents every 400 ms, leaves the last good stub
in place during invalid edits, and stops on Ctrl+C. Use `--check` separately
in CI. Query changes require no regeneration.

## 3. Configure the database

```python
# db.py
import aiosqlite

from pysely import SqliteDialect
from dbschema import DatabaseSchema

db = DatabaseSchema.connect(
    dialect=SqliteDialect(
        database=lambda: aiosqlite.connect("app.db", isolation_level=None)
    )
)
```

This factory opens the connection lazily. Close the client with `await db.destroy()`
at application shutdown.

The schema is independent of the dialect. See [Dialects](dialects.md) for pool setup.

## Write queries normally

```python
from db import db

query = (
    db.select_from("person")
    .left_join("pet", "person.id", "pet.owner_id")
    .select("person.id")
    .select_as("pet.name", "pet_name")
)
```

A result's `"id"` is `int`; `"pet_name"` is `str | None`.
Write joins and selections in Python—no predefined query configuration.

## Check freshness in CI

```bash
pysely typgen --check dbschema.py billing/dbschema.py
```

`--check` reports every missing or stale stub and exits nonzero if any need
updating. It never writes files or connects to your database.

## Regenerate stubs before a commit

If your project uses uv and [pre-commit](https://pre-commit.com/), add this
local hook to `.pre-commit-config.yaml`. Adjust `files` to match your schema
modules. Pre-commit passes the changed paths to `typgen`.

```yaml
repos:
  - repo: local
    hooks:
      - id: pysely-typgen
        name: Regenerate Pysely stubs
        entry: uv run pysely typgen
        language: system
        files: ^(dbschema|billing/dbschema)\.py$
        require_serial: true
```

Run `pre-commit install` once, then `pre-commit run pysely-typgen --all-files`
to refresh all matching stubs. Review and stage any changed `.pyi` files with
your schemas before committing.

## Start from an existing database

`introspect` is a separate, optional scaffolding command:

```bash
pysely introspect --dialect sqlite --url app.db --output dbschema.py
pysely typgen dbschema.py
```

Unlike `typgen`, `introspect` writes a Python source file.
Choose a new output path; introspection overwrites an existing output file.

PostgreSQL and MySQL are also supported. Run `pysely introspect --help` for
connection options, type overrides, and unknown-type handling.

## What goes in the stub?

It repeats table declarations and adds typed client and query interfaces.
mypy and Pyright read these instead of the module's runtime annotations.

Import `DatabaseSchema` normally. Generated query classes are annotation-only;
see [query helpers](typing.md#advanced-query-helpers) before importing them.

A large schema can still produce a large stub. That affects type checking and
editor speed, not runtime imports. See [typing limits and performance](typing.md).

<nav class="pysely-page-nav" aria-label="Page navigation" markdown="1">

[← Schema and typing](typing.md){ .md-button }
[Dialects →](dialects.md){ .md-button .md-button--primary }

</nav>

# Pysely

Pysely is an async-first, typed Python SQL query builder inspired by Kysely.

Documentation: [pysely.dev](https://pysely.dev)

The project is in active development. The current implementation supports immutable
typed table metadata, select construction, predicates, aliases, and offline SQL
compilation for PostgreSQL, MySQL, SQLite, SQL Server, and PGlite binding profiles.
PostgreSQL, MySQL and SQLite support async execution and transaction scopes.
The string API checks insert and update payloads, filters and returning columns.
Use `Generated[int]` for an overridable ID and `GeneratedAlways[int]` for a
computed column. Both read as `int`.

```python
query = (
    db.select_from("person")
    .select("id")
    .select("first_name")
    .where("first_name", "=", "Jennifer")
)

compiled = query.compile()
```

Write tables and `DatabaseSchema(SchemaDefinition)` in `dbschema.py`, then generate
its adjacent type stub:

```bash
pysely typgen dbschema.py
```

```python
from dbschema import DatabaseSchema

db = DatabaseSchema.connect(dialect=dialect)
```

Python runs your handwritten schema and Pysely's shared runtime; mypy and
Pyright read `dbschema.pyi`. **Only type stubs are generated—no massive generated
runtime file.** Python never imports the stub, and it can be left out of runtime
deployments. No checker plugin. See [Type generation](https://pysely.dev/typgen/).

For a new project run `pysely init`, then `pysely dev` for automatic refresh.
Existing projects can run `pysely typgen --watch dbschema.py`. See the
[advanced guide](docs/advanced.md) for aggregates, derived queries, keyset
streaming, bulk upserts and SQLite migrations.

Regenerate the stub after upgrading or changing a schema. Query edits need no
generation. Check freshness in CI with `pysely typgen --check dbschema.py`.
The repository's optional pre-commit hook refreshes changed example schemas.

The docs track `main`, including the new `typgen` command. Install the current
source with the driver extra for your database:

```bash
pip install "pysely[postgres] @ git+https://github.com/mylesmmurphy/pysely.git@main"
```

The available extras are `postgres`, `mysql`, and `sqlite`.

See `docs/ROADMAP.md` for implementation stages and current acceptance targets.

See [examples/stubs](examples/stubs/README.md) for the three-file setup.

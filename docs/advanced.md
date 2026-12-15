# Aggregates, derived queries and writes

These examples use the [person and pet schema](assets/examples/schema.py).
Run them inside an async function with a connected `db`.

## Aggregate a group

```python
counts = (
    db.select_from("pet")
    .select("owner_id")
    .aggregate("count", "*", "pets")
    .group_by("owner_id")
)
rows = await counts.execute()
```

Each aggregate takes a function, a column and a result key. Use `count` with
`"*"` to count rows or a column to count non-null values. It returns an `int`.

`min` and `max` retain the input type and allow `None`. Numeric `sum` and
`avg` can return decimal values depending on the database. They also allow
`None` for an empty input.

[Open in Playground ↗](playground.md?example=aggregate){ .md-button }

## Filter a result with a CTE or subquery

```python
popular = counts.as_cte("pet_counts").where("pets", ">", 1)
single = counts.as_subquery("pet_counts").where("pets", "=", 1)
```

Both wrap the selected columns in a new query. A common table expression
uses `WITH`. A subquery places the inner statement in `FROM`. The result
keeps its selected key types.

The editor checks outer comparisons against the eight most recent projected
keys and their types. Pysely validates all outer column names at runtime.
Choose distinct output names. This API covers a single derived source and
does not support recursive CTEs.

[Open in Playground ↗](playground.md?example=cte){ .md-button }

## Page and stream rows

```python
people = db.select_from("person").select("id").select("first_name")
page = await people.page("id", after=42, size=25).execute()

async for row in people.stream("id", batch_size=100):
    print(row["first_name"])
```

Choose a unique, non-null key and select it without an alias. Pages start
strictly after the supplied key in ascending order. Omit `after` for the
first page. Start with an unordered query without grouping, set operations,
limit or offset.

Streaming fetches one page per statement. It releases the connection between
batches outside a connection or transaction scope. Concurrent changes may
affect later pages. Choose an appropriate transaction isolation level when
a consistent snapshot matters.

## Insert a batch or resolve conflicts

```python
await (
    db.insert_into("person")
    .values_many([
        {"id": 1, "first_name": "Ada", "status": "active"},
        {"id": 2, "first_name": "Grace", "status": "active"},
    ])
    .on_conflict("id", update=["first_name", "status"])
    .execute()
)
```

Supply a nonempty iterable with the same keys in every row. This creates
one statement, so split large inputs to stay within your driver's bind limit.
Use `.values({})` for one row with all database defaults when your schema
allows every key to be omitted.

On SQLite and PostgreSQL, `on_conflict("id")` skips a conflicting row.
Specify `update` to copy the incoming values into those columns instead.
The target must be a unique key. MySQL's duplicate-key syntax cannot target
a particular constraint, so this method rejects it.

[Open in Playground ↗](playground.md?example=upsert){ .md-button }

## Manage a SQLite schema

```python
from pysely.migrations import CreateTable, Migration, migrate

people = (
    CreateTable("person")
    .column("id", "integer", primary_key=True)
    .column("first_name", "text")
    .column("last_name", "text", nullable=True)
    .column("status", "text")
)
steps = [
    Migration(
        "create_person",
        up=(people.compile(), people.index("by_name", "first_name")),
        down=(people.drop(),),
    )
]
migrate("example.db", steps)
```

Run this synchronous setup separately from async requests. Supply trusted
SQL, one statement per step. The runner takes a SQLite write lock, verifies
the recorded order and checksums, and commits the batch with its history.
A failed batch rolls back. Append new migrations without editing applied ones.

`target` is the number of migrations to keep applied. Decreasing it runs
the remaining `down` steps in reverse order. The example's rollback drops
the person table and its data. Back up real databases first.

<nav class="pysely-page-nav" aria-label="Page navigation" markdown="1">

[← Queries](queries.md){ .md-button }
[Schema and typing →](typing.md){ .md-button .md-button--primary }

</nav>

# Schema and typing

Pysely checks table names, column names, filter values, and selected result types.
Generate a stub with [`pysely typgen`](typgen.md) to enable these checks.

| When | What runs |
| --- | --- |
| In your editor or CI | mypy/Pyright reads `dbschema.pyi` |
| When your app runs | Python reads `dbschema.py` and uses shared Pysely code |

The stub is never imported by Python. No checker plugin is needed.

## Exact result types

“Exact” means the checker knows both the selected key and its value type.

```python
row = await (
    db.select_from("person")
    .select("id")
    .execute_take_first_or_throw()
)

person_id = row["id"]  # int
# row["first_name"]   # type error: not selected
```

Use one `select` call per column. With `select(["id", "first_name"])`,
column names are checked, but result values are typed as `object`.

[Try an invalid filter in the playground ↗](playground.md?example=error){ .md-button }

## Column names and scope

A column is “in scope” if its table is part of the query.

- Before a join, `"id"` and `"person.id"` both work.
- After a join, qualify names shared by multiple schema tables: `"person.id"`.
- Columns from tables you have not joined are rejected.

The static rule is conservative: after a join, a bare name must be unique in
the whole schema, not just among the joined tables.

## Aliases

```python
query = db.select_from("person").select_as("id", "person_id")
```

The result has a `"person_id"` key of type `int`.
Use a literal alias; dynamic aliases have [checker-specific limits](#dynamic-aliases).

The combined string `"id as person_id"` is supported at runtime, not for exact static typing.

## Nullable values

Declare a nullable column as `str | None`, `int | None`, or another optional type.

| Join | Result typing |
| --- | --- |
| Inner | Keeps declared column types |
| Left | Joined-table values may also be `None` |
| Right or full | Every value may be `None` (conservative) |

Use `where("column", "is", None)` for SQL `NULL`, not `= None`.
See [filter operators](queries.md#filter-rows) for accepted values.

## Working with rows

Typed reads return `FlatRow`, an immutable mapping.

- `row["id"]`: read a known key with its exact type.
- `row.get("missing")`: unknown keys are allowed, as with ordinary mappings.
- `row.to_dict()`: copy all fields into a `dict[str, object]`.

Exact lookup covers the **64 most recent selections**. Use `to_dict()` for
older fields. The regression suite checks every type in a mixed 50-field result.

Avoid duplicate result names. Runtime validation rejects duplicate output names;
static alias inference alone does not guarantee a valid SQL result.

## Current limits

| Feature | Boundary |
| --- | --- |
| String-based writes | Table-specific insert and partial update keys and values, including defaults and computed columns |
| Write results | Metadata without `returning`, precise dictionary keys with chained single-column `returning` calls |
| Table aliases, such as `"person as p"` | Runtime only |
| Aggregates | Typed count, sum, average, minimum and maximum with literal aliases |
| CTEs and subqueries | Single derived source with typed result keys. Outer comparisons check the 8 most recent projected fields |
| Selected aliases in `order_by` | The 8 most recent selected fields |
| `select_from(table)` with `table: str` | Rejected by the generated interface |
| PyCharm | Not verified |

For dynamic table names, use `Pysely(schema=DatabaseSchema, dialect=dialect)`.
That runtime-only path returns dictionary rows without schema-specific static checks.

### Dynamic aliases

Prefer `select_as("id", "person_id")` over an alias computed at runtime.

- Pyright falls back to `object` values for a plain `str` alias.
- mypy does not enforce `LiteralString` here and can infer keys too broadly.
- A union alias such as `Literal["a", "b"]` exposes both keys statically,
  although only one exists at runtime.

These are known limitations, not guarantees of full safety for dynamic aliases.

### Editor messages and suggestions

Enum suggestions may include values from unrelated columns. Invalid values still
produce type errors in both checkers.

An invalid call can produce an error on the whole query chain as well as the
argument. Pyright's `strict` mode may add “unknown type” errors on later calls.

The playground uses Pyright `standard` mode. Choose the same mode in Pylance
for comparable diagnostics; Pysely does not filter them.

## Advanced: query helpers

Generated query class names exist only in the stub. Use postponed annotations
and import these names under `TYPE_CHECKING`.

```python
from __future__ import annotations

from typing import TYPE_CHECKING, TypeVarTuple

if TYPE_CHECKING:
    from dbschema import PersonQuery

FieldsT = TypeVarTuple("FieldsT")


def first_ten(query: PersonQuery[*FieldsT]) -> PersonQuery[*FieldsT]:
    return query.limit(10)
```

The field pack preserves the caller's selected keys and types.
Do not instantiate generated query classes or use them with `isinstance`.

## Performance

The stub can still be large. That costs editor and type-checker time, not runtime imports.

Local comparison against `b36e1e1` on macOS ARM with Python 3.11.4,
mypy 2.4.1 and Pyright 1.1.414. Each run used one cold check and five
warm completion rounds. The updated stubs include write and aggregate typing.

| Tables | Stub bytes before → after | Cold mypy | Median three-table completion |
| --- | --- | --- | --- |
| 20 (333 columns) | 557,334 → 619,240 | 8.48 → 2.44 s | 222 → 135 ms |
| 40 (673 columns) | 1,114,525 → 1,222,552 | 32.70 → 6.85 s | 469 → 243 ms |

These timings vary by machine and workload. Joined projections now use one
signature per column. Table-specific source types carry the extra nullability
from a left join.

Reproduce the benchmark with the same script on both revisions.

```bash
uv run python scripts/benchmark_typing.py --tables 20 40 --rounds 5
```

See [the design decision](adr/0007-type-only-typgen.md) for implementation details.

<nav class="pysely-page-nav" aria-label="Page navigation" markdown="1">

[← Queries](queries.md){ .md-button }
[Type generation →](typgen.md){ .md-button .md-button--primary }

</nav>

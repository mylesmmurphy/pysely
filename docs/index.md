---
hide:
  - navigation
  - toc
---

<div class="py-home">
<div class="py-intro">
<div class="py-eyebrow"><span></span> PYSELY &nbsp; / &nbsp; PYTHON 3.11+ &nbsp; / &nbsp; PRE-ALPHA</div>
<h1>Write SQL in Python.<br><em>Know what comes back.</em></h1>
<p>Build async queries with the column names you already know. Get autocomplete as you type and catch mistakes before a query reaches your database.</p>
<div class="py-actions"><a href="getting-started/">Get started →</a><a href="playground/">Open interactive editor ↗</a></div>
</div>
<div class="py-preview">
<div class="py-choices" role="group" aria-label="Query example"><button data-sample="select" aria-pressed="true">Select</button><button data-sample="join" aria-pressed="false">Left join</button><button data-sample="aggregate" aria-pressed="false">Count</button><button data-sample="error" aria-pressed="false">Type error</button><a href="playground/?example=select">Try this query ↗</a></div>
<div class="py-codepair">
<section><b>Python</b><pre id="py-python">db.select_from("person")
    .select("id")
    .select("first_name")
    .where("status", "=", "active")</pre></section>
<section><b>PostgreSQL</b><pre id="py-sql">select "id", "first_name"
from "person"
where "status" = $1</pre></section>
</div>
<div class="py-hint" aria-live="polite"><code>id: int · first_name: str</code><button id="py-demo">▶ See autocomplete</button></div>
</div>
<div id="py-live" hidden></div>
<div class="py-section">
<h2>From a schema to a typed result</h2>
<div class="py-flow">
<section><b>01 &nbsp; Describe</b><h3>Define your tables</h3><p>Write annotated Python classes or start from a live database with <code>pysely introspect</code>.</p><a href="typgen/">Explore schemas →</a></section>
<section><b>02 &nbsp; Check</b><h3>Get editor feedback</h3><p>Run <code>pysely dev</code> to keep the adjacent type stub current. Pyright and mypy check your queries without plugins.</p><a href="typing/">See what gets checked →</a></section>
<section><b>03 &nbsp; Execute</b><h3>Use your async driver</h3><p>Python runs your schema and Pysely’s shared runtime. The stub stays in development.</p><a href="./queries/">Read the query guide →</a></section>
</div>
</div>
</div>

## Choose a database

| Database | Async driver | Try it |
| --- | --- | --- |
| PostgreSQL | `asyncpg` | [Inspect a left join](playground.md?example=join) |
| MySQL | `asyncmy` | [Browse dialect support](dialects.md) |
| SQLite | `aiosqlite` | [Run an insert in your browser](playground.md?example=insert) |

Pysely is inspired by [Kysely](https://kysely.dev). It’s in early development
and APIs may change. Check [project status](project-status.md) before adopting
it. SQL Server and PGlite currently support offline compilation only.

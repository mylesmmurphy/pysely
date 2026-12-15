import json
import sys
import traceback
import types

from pysely import Dialect
from pysely.dialect.dialect import MYSQL_PROFILE, POSTGRES_PROFILE, SQLITE_PROFILE
from pysely.typgen import generate

SQL_CLAUSES = (
    "delete from",
    "insert into",
    "inner join",
    "left join",
    "right join",
    "full join",
    "group by",
    "order by",
    "returning",
    "select",
    "update",
    "values",
    "from",
    "where",
    "having",
    "limit",
    "offset",
    "output",
    "set",
)


def format_sql(sql):
    breaks = []
    quote = None
    depth = 0
    index = 0

    while index < len(sql):
        character = sql[index]
        if quote:
            if character == quote:
                if index + 1 < len(sql) and sql[index + 1] == quote:
                    index += 2
                    continue
                quote = None
            index += 1
            continue
        if character in {'"', "'", "`"}:
            quote = character
            index += 1
            continue
        if character == "[":
            quote = "]"
            index += 1
            continue
        if character == "(":
            depth += 1
            index += 1
            continue
        if character == ")":
            depth -= 1
            index += 1
            continue
        if depth == 0:
            lower = sql[index:].lower()
            for clause in SQL_CLAUSES:
                if not lower.startswith(clause):
                    continue
                before = sql[index - 1] if index else " "
                after_index = index + len(clause)
                after = sql[after_index] if after_index < len(sql) else " "
                if not before.isalnum() and not after.isalnum() and after != "_":
                    breaks.append((index, after_index, clause))
                    index = after_index
                    break
            else:
                index += 1
            continue
        index += 1

    if not breaks:
        return sql

    lines = []
    for position, (_, end, clause) in enumerate(breaks):
        next_start = breaks[position + 1][0] if position + 1 < len(breaks) else len(sql)
        body = sql[end:next_start].strip()
        lines.append(f"{clause} {body}".rstrip())
    return "\n".join(lines)


PROFILES = {
    "postgres": POSTGRES_PROFILE,
    "mysql": MYSQL_PROFILE,
    "sqlite": SQLITE_PROFILE,
}


def compilation_dialect(name):
    return Dialect(PROFILES[name])


def sample_results(compiled):
    import sqlite3

    db = sqlite3.connect(":memory:")
    try:
        db.executescript("""
            create table person(id integer primary key, first_name text not null,
                last_name text, status text not null);
            create table pet(id integer primary key, owner_id integer not null,
                name text not null, species text not null);
            insert into person values (1,'Ada','Lovelace','active'),
                (2,'Grace','Hopper','active'),(3,'Linus',null,'inactive');
            insert into pet values (1,1,'Milo','dog'),(2,3,'Pip','cat');
        """)
        cursor = db.execute(compiled.sql, compiled.parameters)
        rows = cursor.fetchmany(101)
        return {
            "columns": [c[0] for c in cursor.description or ()],
            "rows": rows[:100],
            "truncated": len(rows) > 100,
            "affected": cursor.rowcount,
        }
    finally:
        db.close()


def evaluate_playground(tables_code, query_code, dialect_name, execute=False):
    schema_code = ""
    try:
        # Exactly what `pysely typgen` writes for these tables. The playground
        # runs the real generator so the typed schema always matches the
        # tables editor rather than a file baked in at build time.
        schema_code = generate(
            tables_code, source_name="schema.py", output="schema.pyi"
        )
        schema = types.ModuleType("schema")
        sys.modules["schema"] = schema
        exec(compile(tables_code, "schema.py", "exec"), schema.__dict__)
        environment = types.ModuleType("playground")
        environment.dialect = compilation_dialect(dialect_name)
        sys.modules["playground"] = environment
        namespace = {}
        exec(compile(query_code, "query.py", "exec"), namespace)
        compiled = namespace["compiled"]
        if execute and dialect_name != "sqlite":
            raise ValueError("Choose SQLite to run the sample")
        fields = []
        for item in getattr(compiled.query, "selections", ()) or getattr(
            compiled.query, "returning", ()
        ):
            key = getattr(item, "alias", None) or getattr(item, "column", None)
            if key:
                fields.append(key.name)
        return json.dumps(
            {
                "sql": format_sql(compiled.sql),
                "fields": fields,
                "results": sample_results(compiled) if execute else None,
                "parameters": compiled.parameters,
                "schema": schema_code,
            },
            default=str,
        )
    except Exception as error:
        filename, line = "query.py", 1
        for frame, lineno in traceback.walk_tb(error.__traceback__):
            if frame.f_code.co_filename in {"tables.py", "schema.py", "query.py"}:
                filename, line = frame.f_code.co_filename, lineno
        return json.dumps(
            {
                "error": str(error),
                "file": getattr(error, "filename", None) or filename,
                "line": getattr(error, "lineno", None) or line,
                "schema": schema_code,
            }
        )

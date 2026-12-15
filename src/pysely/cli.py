"""Command line entry point for Pysely."""

from __future__ import annotations

import argparse
import asyncio
import sys
import time
from collections.abc import Sequence
from pathlib import Path
from tempfile import NamedTemporaryFile

from pysely.typgen import SchemaError, generate


def _typgen(arguments: argparse.Namespace) -> int:
    schemas: list[Path] = arguments.schema
    if arguments.output is not None and len(schemas) != 1:
        print("pysely: --output requires exactly one schema", file=sys.stderr)
        return 2
    if arguments.watch:
        if any(path.suffix != ".py" for path in schemas) or (
            arguments.output is not None
            and arguments.output.resolve() != schemas[0].with_suffix(".pyi").resolve()
        ):
            print(
                "pysely: watch requires .py schemas and adjacent stubs", file=sys.stderr
            )
            return 2
        previous: dict[Path, bytes | None] = {}
        try:
            while True:
                for schema in schemas:
                    try:
                        content = schema.read_bytes()
                    except OSError:
                        content = None
                    if schema not in previous or previous[schema] != content:
                        previous[schema] = content
                        _typgen_schema(schema, arguments.output, check=False)
                time.sleep(0.4)
        except KeyboardInterrupt:
            return 0
    # Check every file, even after a stale stub (1) or an invalid schema (2).
    return max(
        _typgen_schema(schema, arguments.output, check=arguments.check)
        for schema in schemas
    )


def _typgen_schema(schema: Path, output: Path | None, *, check: bool) -> int:
    output = output or schema.with_suffix(".pyi")
    if (
        schema.suffix != ".py"
        or output.resolve() != schema.with_suffix(".pyi").resolve()
    ):
        print(
            "pysely: output must be the adjacent .pyi for the input .py schema",
            file=sys.stderr,
        )
        return 2
    try:
        source = schema.read_text()
        generated = generate(source, source_name=str(schema), output=str(output))
    except (OSError, UnicodeError, SchemaError, SyntaxError) as error:
        print(f"pysely: {schema}: {error}", file=sys.stderr)
        return 2

    try:
        if not check:
            if output.exists() and output.read_text() == generated:
                return 0
            _atomic_write(output, generated)
            print(f"pysely: wrote {output}", flush=True)
            return 0
        current = output.read_text() if output.exists() else None
    except (OSError, UnicodeError) as error:
        print(f"pysely: {output}: {error}", file=sys.stderr)
        return 2
    if current == generated:
        return 0
    reason = "is out of date" if current is not None else "does not exist"
    print(f"pysely: {output} {reason}. Run `pysely typgen {schema}`", file=sys.stderr)
    return 1


def _atomic_write(output: Path, generated: str) -> None:
    with NamedTemporaryFile(mode="w", dir=output.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(generated)
            stream.close()
            if output.exists():
                temporary.chmod(output.stat().st_mode & 0o777)
            temporary.replace(output)
        finally:
            temporary.unlink(missing_ok=True)


def _introspect(arguments: argparse.Namespace) -> int:
    from pysely.introspect import (
        MAPPINGS,
        introspect_mysql,
        introspect_postgres,
        introspect_sqlite,
        parse_overrides,
        render_tables,
    )

    output: Path = arguments.output
    try:
        overrides = parse_overrides(arguments.override)
        if arguments.dialect == "sqlite":
            tables = introspect_sqlite(arguments.url)
        elif arguments.dialect == "postgres":
            tables = asyncio.run(introspect_postgres(arguments.url, arguments.schema))
        else:
            tables = asyncio.run(
                introspect_mysql(arguments.schema, **_mysql_options(arguments.url))
            )
        source = render_tables(
            tables,
            MAPPINGS[arguments.dialect],
            dialect=arguments.dialect,
            overrides=overrides,
            unknown=arguments.unknown,
        )
    except SchemaError as error:
        print(f"pysely: {error}", file=sys.stderr)
        return 2
    except ImportError as error:
        print(f"pysely: {error}; install pysely[{arguments.dialect}]", file=sys.stderr)
        return 2
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(source)
    print(f"pysely: wrote {output} ({len(tables)} tables)")
    return 0


def _mysql_options(url: str) -> dict[str, object]:
    """``mysql://user:password@host:port`` -> asyncmy connect keywords."""
    from urllib.parse import urlsplit

    parts = urlsplit(url)
    options: dict[str, object] = {}
    if parts.hostname:
        options["host"] = parts.hostname
    if parts.port:
        options["port"] = parts.port
    if parts.username:
        options["user"] = parts.username
    if parts.password:
        options["password"] = parts.password
    return options


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pysely")
    commands = parser.add_subparsers(dest="command", required=True)
    typgen = commands.add_parser(
        "typgen",
        help="write adjacent type stubs for one or more handwritten schemas",
    )
    typgen.add_argument(
        "schema", type=Path, nargs="+", help="Python modules containing table classes"
    )
    typgen.add_argument(
        "-o",
        "--output",
        type=Path,
        help="explicit adjacent .pyi path (single schema only)",
    )
    init = commands.add_parser("init", help="create a starter schema and stub")
    init.add_argument("path", type=Path, nargs="?", default=Path("dbschema.py"))
    dev = commands.add_parser("dev", help="watch schemas and refresh their stubs")
    dev.add_argument("schema", type=Path, nargs="*", default=[Path("dbschema.py")])
    dev.set_defaults(watch=True, check=False, output=None)
    mode = typgen.add_mutually_exclusive_group()
    mode.add_argument("--watch", action="store_true", help="refresh on schema edits")
    mode.add_argument(
        "--check",
        action="store_true",
        help="report all missing or stale stubs without writing files",
    )
    introspect = commands.add_parser(
        "introspect",
        help="write annotated table classes from a live database",
    )
    introspect.add_argument(
        "--dialect", choices=["sqlite", "postgres", "mysql"], required=True
    )
    introspect.add_argument(
        "--url",
        required=True,
        help="SQLite file path, PostgreSQL DSN, or mysql://user:pass@host:port",
    )
    introspect.add_argument(
        "--schema",
        default="public",
        help="PostgreSQL schema or MySQL database to read (default: public)",
    )
    introspect.add_argument(
        "-o", "--output", type=Path, required=True, help="tables module to write"
    )
    introspect.add_argument(
        "--override",
        action="append",
        default=[],
        metavar="TABLE.COLUMN=TYPE",
        help="annotation to use for a column instead of the mapped type",
    )
    introspect.add_argument(
        "--unknown",
        choices=["fail", "object"],
        default="fail",
        help="what to do with a SQL type that has no Python mapping",
    )
    arguments = parser.parse_args(argv)
    if arguments.command == "init":
        path = Path(arguments.path)
        if path.suffix != ".py" or path.with_suffix(".pyi").exists():
            parser.error("choose a new .py schema with no existing stub")
        try:
            with path.open("x") as stream:
                stream.write(
                    "from pysely import Generated, SchemaDefinition\n\n\n"
                    "class PersonTable:\n    id: Generated[int]\n    name: str\n\n\n"
                    "class DatabaseSchema(SchemaDefinition):\n    person: PersonTable\n"
                )
        except OSError as error:
            parser.error(str(error))
        return _typgen_schema(path, None, check=False)
    if arguments.command in {"typgen", "dev"}:
        return _typgen(arguments)
    if arguments.command == "introspect":
        return _introspect(arguments)
    parser.error(f"unknown command: {arguments.command}")  # pragma: no cover


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

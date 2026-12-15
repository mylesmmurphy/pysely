from pathlib import Path

import pytest

from pysely.cli import main
from pysely.typgen import generate

SCHEMA = """from pysely import SchemaDefinition

class CustomerTable:
    id: int

class DatabaseSchema(SchemaDefinition):
    customer: CustomerTable
"""


def test_multiple_schemas_and_read_only_check(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    first = tmp_path / "dbschema.py"
    second = tmp_path / "billing" / "dbschema.py"
    second.parent.mkdir()
    first.write_text(SCHEMA)
    second.write_text(SCHEMA.replace("Customer", "Invoice"))
    args = ["typgen", str(first), str(second)]
    assert main(args) == 0
    for path in (first, second):
        assert path.with_suffix(".pyi").read_text() == generate(
            path.read_text(), source_name=str(path)
        )
    assert main([*args, "--check"]) == 0

    first.with_suffix(".pyi").write_text("stale")
    second.with_suffix(".pyi").unlink()
    assert main(["typgen", "--check", *args[1:]]) == 1
    errors = capsys.readouterr().err
    assert f"{first.with_suffix('.pyi')} is out of date" in errors
    assert f"{second.with_suffix('.pyi')} does not exist" in errors
    assert first.with_suffix(".pyi").read_text() == "stale"
    assert not second.with_suffix(".pyi").exists()


def test_invalid_schema_does_not_hide_later_stale_stubs(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "missing.py"
    valid = tmp_path / "dbschema.py"
    valid.write_text(SCHEMA)
    assert main(["typgen", "--check", str(missing), str(valid)]) == 2
    errors = capsys.readouterr().err
    assert str(missing) in errors
    assert f"{valid.with_suffix('.pyi')} does not exist" in errors
    assert not valid.with_suffix(".pyi").exists()


def test_explicit_output_requires_one_schema(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    first = tmp_path / "one.py"
    second = tmp_path / "two.py"
    for path in (first, second):
        path.write_text(SCHEMA)
    output = str(first.with_suffix(".pyi"))
    assert main(["typgen", str(first), str(second), "-o", output]) == 2
    assert "--output requires exactly one schema" in capsys.readouterr().err
    assert not list(tmp_path.glob("*.pyi"))
    assert main(["typgen", str(first), "--output", output]) == 0
    assert main(["typgen", str(first), "-o", output, "--check"]) == 0


def test_init_and_watch_recover_from_incomplete_save(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["init"]) == 0
    path = Path("dbschema.py")
    initial = path.read_text()
    stub = path.with_suffix(".pyi")
    original = stub.read_text()
    with pytest.raises(SystemExit):
        main(["init"])
    assert path.read_text() == initial
    steps = iter(["class Broken(", initial.replace("name: str", "email: str"), None])

    def save(delay):
        value = next(steps)
        if value is None:
            raise KeyboardInterrupt
        assert stub.read_text() == original
        path.write_text(value)

    monkeypatch.setattr("pysely.cli.time.sleep", save)
    assert main(["dev"]) == 0
    assert "email: str" in stub.read_text()
    with pytest.raises(SystemExit):
        main(["typgen", "--check", "--watch", str(path)])


def test_watch_rejects_an_invalid_output_before_polling(tmp_path):
    schema = tmp_path / "db.py"
    assert (
        main(["typgen", "--watch", str(schema), "-o", str(tmp_path / "wrong.pyi")]) == 2
    )

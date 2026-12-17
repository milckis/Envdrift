from envdrift.cli import main
from envdrift.parser import parse_env
from envdrift.scanner import scan


def test_parse_env_handles_quotes_comments_export():
    text = 'A=1\n# c\nexport B="x # y"\nC=z # note\nbad line\nD=\n'
    assert parse_env(text) == {"A": "1", "B": "x # y", "C": "z", "D": ""}


def test_scan_finds_multiple_languages(tmp_path):
    (tmp_path / "a.py").write_text('import os\nos.environ["PY_VAR"]\nos.getenv("PY_GET")\n')
    (tmp_path / "b.ts").write_text("const x = process.env.TS_VAR;\n")
    (tmp_path / "c.go").write_text('os.Getenv("GO_VAR")\n')
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "d.js").write_text("process.env.IGNORED\n")
    found = scan(tmp_path)
    assert set(found) == {"PY_VAR", "PY_GET", "TS_VAR", "GO_VAR"}
    assert found["PY_VAR"] == ["a.py:2"]


def test_cli_detects_undocumented(tmp_path, capsys):
    (tmp_path / "app.py").write_text('import os\nos.getenv("SECRET_KEY")\n')
    (tmp_path / ".env.example").write_text("OTHER=1\n")
    assert main([str(tmp_path)]) == 1
    assert "SECRET_KEY" in capsys.readouterr().out


def test_cli_clean_project(tmp_path):
    (tmp_path / "app.py").write_text('import os\nos.getenv("A")\n')
    (tmp_path / ".env.example").write_text("A=\n")
    (tmp_path / ".env").write_text("A=1\n")
    assert main([str(tmp_path)]) == 0


def test_unset_in_local_env_fails_and_strict_flags_unused(tmp_path):
    (tmp_path / "app.py").write_text('import os\nos.getenv("A")\n')
    (tmp_path / ".env.example").write_text("A=\nB=\n")
    (tmp_path / ".env").write_text("B=1\n")
    assert main([str(tmp_path)]) == 1
    (tmp_path / ".env").write_text("A=1\nB=1\n")
    assert main([str(tmp_path)]) == 0
    assert main([str(tmp_path), "--strict"]) == 1  # B is unused
    assert main([str(tmp_path), "--strict", "--ignore", "B"]) == 0

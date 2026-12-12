from pathlib import Path

import pytest

from impact_shift.cli import main

DATA = Path(__file__).parent.parent / "data"
KPIS = str(DATA / "sample_kpis.csv")
IMPACTS = str(DATA / "sample_impacts.csv")


def test_report_writes_a_file(tmp_path):
    out = tmp_path / "report.md"
    assert main(["report", "--kpis", KPIS, "--impacts", IMPACTS, "-o", str(out)]) == 0
    assert out.read_text(encoding="utf-8").startswith("# impact-shift report")


def test_audit_prints_to_the_terminal(capsys):
    assert main(["audit", KPIS]) == 0
    assert "Where your KPIs sit" in capsys.readouterr().out


def test_score_uses_the_threshold(capsys):
    assert main(["score", IMPACTS, "--threshold", "4"]) == 0
    out = capsys.readouterr().out
    # at 4 only the three severity-4 impacts count as material
    assert out.count("| yes |") == 3


def test_threshold_outside_the_scale_is_refused():
    with pytest.raises(SystemExit):
        main(["score", IMPACTS, "--threshold", "9"])


def test_bad_row_gives_a_message_not_a_traceback(tmp_path, capsys):
    bad = tmp_path / "kpis.csv"
    bad.write_text("id,name,standard\nK1,Audits,S1\n", encoding="utf-8")
    assert main(["audit", str(bad)]) == 2
    assert "kpis.csv row 2" in capsys.readouterr().err


def test_missing_file_gives_a_message(tmp_path, capsys):
    assert main(["audit", str(tmp_path / "nope.csv")]) == 2
    assert "not found" in capsys.readouterr().err


def test_a_custom_catalog_is_used(tmp_path, capsys):
    catalog = tmp_path / "mine.toml"
    catalog.write_text(
        'reference = "my own"\n'
        '[[topic]]\nid = "water"\nstandard = "S3"\nkind = "rights"\nname = "My water topic"\nkeywords = []\n',
        encoding="utf-8",
    )
    assert main(["audit", KPIS, "--catalog", str(catalog)]) == 0
    assert "My water topic" in capsys.readouterr().out


def test_a_broken_catalog_gives_a_message(tmp_path, capsys):
    catalog = tmp_path / "broken.toml"
    catalog.write_text("= = =", encoding="utf-8")
    assert main(["audit", KPIS, "--catalog", str(catalog)]) == 2
    assert "not valid TOML" in capsys.readouterr().err

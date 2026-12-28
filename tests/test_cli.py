from drift_lint.cli import main


def _write(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p


VULN_TF = (
    'resource "aws_security_group" "web" {\n'
    '  ingress { cidr_blocks = ["0.0.0.0/0"] }\n'
    "}\n"
    'resource "aws_db" "db" {\n'
    '  password = "supersecret123"\n'
    "}\n"
)


def test_scan_reports_and_exit_code(tmp_path, capsys):
    p = _write(tmp_path, "main.tf", VULN_TF)
    assert main(["scan", str(p)]) == 1
    out = capsys.readouterr().out
    assert "DR001" in out and "DR002" in out


def test_scan_clean_exit_zero(tmp_path, capsys):
    p = _write(tmp_path, "main.tf", (
        'resource "aws_instance" "web" {\n'
        '  tags = { Name = "web" }\n'
        "}\n"
    ))
    assert main(["scan", str(p)]) == 0
    assert "no findings" in capsys.readouterr().out


def test_missing_file_exit_two(tmp_path, capsys):
    assert main(["scan", str(tmp_path / "gone.tf")]) == 2
    assert "no such file" in capsys.readouterr().err


def test_rules_subcommand(tmp_path, capsys):
    assert main(["rules"]) == 0
    out = capsys.readouterr().out
    assert "DR001" in out and "DR005" in out


def test_no_command_is_usage_error(capsys):
    import pytest

    with pytest.raises(SystemExit):
        main([])

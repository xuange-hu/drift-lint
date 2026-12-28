import pytest

from drift_lint.model import ConfigError, IaCConfig, load


def test_load_hcl(tmp_path):
    p = tmp_path / "main.tf"
    p.write_text(
        'resource "aws_security_group" "web" {\n'
        '  ingress { cidr_blocks = ["0.0.0.0/0"] }\n'
        "}\n",
        encoding="utf-8",
    )
    cfg = load(p)
    assert isinstance(cfg, IaCConfig)
    assert len(cfg.resources) == 1
    assert cfg.resources[0].cidr_blocks == ["0.0.0.0/0"]


def test_load_missing_file(tmp_path):
    with pytest.raises(ConfigError):
        load(tmp_path / "gone.tf")


def test_load_ansible_yaml(tmp_path):
    p = tmp_path / "playbook.yaml"
    p.write_text("- hosts: all\n  tasks:\n    - name: install\n      apt:\n", encoding="utf-8")
    cfg = load(p)
    assert isinstance(cfg, IaCConfig)

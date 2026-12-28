from drift_lint.model import IaCConfig, Resource
from drift_lint.rules import RULES, check_config


def _cfg(resources=None, backend=""):
    return IaCConfig(path="t.tf", resources=resources or [], backend=backend)


def test_clean_config_is_silent():
    cfg = _cfg([
        Resource("aws_instance", "web", has_state=True, has_tags=True),
    ])
    assert check_config(cfg) == []


def test_dr001_open_ingress():
    cfg = _cfg([Resource("aws_security_group", "web", cidr_blocks=["0.0.0.0/0"])])
    assert any(i.rule == "DR001" for i in check_config(cfg))


def test_dr002_secret_plain():
    cfg = _cfg([Resource("aws_db", "db", has_secret=True)])
    assert any(i.rule == "DR002" for i in check_config(cfg))


def test_dr003_no_state():
    cfg = _cfg([Resource("aws_instance", "web")])
    assert any(i.rule == "DR003" for i in check_config(cfg))


def test_dr004_no_tags():
    cfg = _cfg([Resource("aws_instance", "web", has_state=True)])
    assert any(i.rule == "DR004" for i in check_config(cfg))


def test_dr005_local_backend():
    cfg = _cfg(backend="local")
    assert any(i.rule == "DR005" for i in check_config(cfg))


def test_rules_table_complete():
    ids = {r[0] for r in RULES}
    assert {"DR001", "DR002", "DR003", "DR004", "DR005"} == ids

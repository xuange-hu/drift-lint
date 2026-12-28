"""Rules: DR001 open ingress, DR002 secret in plain text, DR003 no state,
DR004 no tags, DR005 local backend."""
from __future__ import annotations

from dataclasses import dataclass

from .model import IaCConfig, Resource


@dataclass
class Issue:
    rule: str
    severity: str
    message: str
    fix: str
    where: str = ""


def check_config(cfg: IaCConfig) -> list[Issue]:
    out: list[Issue] = []

    # DR001 — security group ingress from 0.0.0.0/0
    for r in cfg.resources:
        if "0.0.0.0/0" in r.cidr_blocks:
            out.append(Issue(
                "DR001", "critical",
                f"security group '{r.name}' has ingress from 0.0.0.0/0",
                "restrict ingress to a known CIDR or security group",
                cfg.path,
            ))

    # DR002 — secret in plain text
    for r in cfg.resources:
        if r.has_secret:
            out.append(Issue(
                "DR002", "high",
                f"secret in plain text in resource '{r.name}'",
                "use a variable with sensitive = true or a secrets manager",
                cfg.path,
            ))

    # DR003 — resource without state (drift risk)
    for r in cfg.resources:
        if not r.has_state:
            out.append(Issue(
                "DR003", "high",
                f"resource '{r.name}' ({r.type}) has no terraform state block (drift risk)",
                "ensure the resource is managed by terraform state",
                cfg.path,
            ))

    # DR004 — resource without tags
    for r in cfg.resources:
        if not r.has_tags:
            out.append(Issue(
                "DR004", "medium",
                f"resource '{r.name}' ({r.type}) has no tags (unmanaged, drift risk)",
                "add tags to the resource for management and cost allocation",
                cfg.path,
            ))

    # DR005 — local backend (no remote state locking)
    if cfg.backend == "local":
        out.append(Issue(
            "DR005", "medium",
            "terraform backend is 'local' (no remote state locking)",
            "switch to a remote backend (s3, azurerm, gcs) for state locking",
            cfg.path,
        ))

    return out


RULES = [
    ("DR001", "critical", "security group ingress from 0.0.0.0/0"),
    ("DR002", "high", "secret in plain text"),
    ("DR003", "high", "resource without terraform state (drift risk)"),
    ("DR004", "medium", "resource without tags (drift risk)"),
    ("DR005", "medium", "terraform backend is local"),
]

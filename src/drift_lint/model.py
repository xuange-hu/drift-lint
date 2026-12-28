"""IaC config model: parse Terraform HCL / Ansible YAML into resources."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


class ConfigError(ValueError):
    """Raised when an IaC config cannot be parsed."""


@dataclass
class Resource:
    type: str
    name: str
    cidr_blocks: list = field(default_factory=list)
    has_secret: bool = False
    has_state: bool = False
    has_tags: bool = False
    backend: str = ""


@dataclass
class IaCConfig:
    path: str = ""
    resources: list = field(default_factory=list)
    backend: str = ""


def _extract_hcl(text: str) -> IaCConfig:
    cfg = IaCConfig()
    # resource blocks
    for m in re.finditer(r"resource\s+\"(\w+)\"\s+\"(\w+)\"", text):
        cfg.resources.append(Resource(type=m.group(1), name=m.group(2)))
    # security group ingress
    for m in re.finditer(r"cidr_blocks\s*=\s*\[\"([^\"]+)\"", text):
        for r in cfg.resources:
            if "security_group" in r.type or "sg" in r.type.lower():
                r.cidr_blocks.append(m.group(1))
    # secrets in plain text
    for m in re.finditer(r"(password|secret|token|key)\s*=\s*\"([^\"]+)\"", text, re.I):
        for r in cfg.resources:
            r.has_secret = True
    # tags
    for m in re.finditer(r"tags\s*=\s*\{", text):
        for r in cfg.resources:
            r.has_tags = True
    # terraform state (managed by terraform = has state)
    for r in cfg.resources:
        r.has_state = True  # if it's a resource block, it's managed by terraform
    # terraform block
    m = re.search(r"backend\s*=\s*\"(\w+)\"", text)
    if m:
        cfg.backend = m.group(1)
    return cfg


def _extract_ansible(text: str) -> IaCConfig:
    cfg = IaCConfig()
    for m in re.finditer(r"-?\s*(\w+):", text):
        cfg.resources.append(Resource(type=m.group(1), name=""))
    return cfg


def load(path: str | Path) -> IaCConfig:
    p = Path(path)
    if not p.exists():
        raise ConfigError(f"no such file: {p}")
    try:
        text = p.read_text(encoding="utf-8-sig")
    except OSError as exc:
        raise ConfigError(f"unreadable: {exc}") from exc
    if ".tf" in p.suffix.lower() or "resource" in text[:500]:
        return _extract_hcl(text)
    return _extract_ansible(text)

# drift-lint

Audit **IaC configs** (Terraform HCL, Ansible YAML) for configuration drift
and security issues: resources without state tracking, security groups with
open ingress (`0.0.0.0/0`), secrets in plain text, and unmanaged resources
(drift risk).

Configuration drift is the silent killer of IaC. `drift-lint` is the lint
for it.

## Install

```bash
pip install drift-lint
```

## Quick start (中文)

```bash
# 审计一个 IaC 配置（Terraform HCL 或 Ansible YAML）
drift-lint scan infra/main.tf

# 列出规则
drift-lint rules
```

退出码：0 干净 · 1 有发现 · 2 解析错误。

## Usage (English)

```bash
# audit one IaC config
drift-lint scan infra/main.tf

# list the rule set
drift-lint rules
```

Exit codes: 0 clean · 1 findings · 2 parse error.

## Rules

| ID | Severity | What it catches |
|----|----------|-----------------|
| DR001 | critical | Security group ingress from `0.0.0.0/0` (open to the world) |
| DR002 | high | Secret/key in plain text (no variable/sensitive reference) |
| DR003 | high | Resource has no `terraform` state block (drift risk) |
| DR004 | medium | Resource has no tags (unmanaged, drift risk) |
| DR005 | medium | `terraform` backend is `local` (no remote state locking) |

## Example

```text
$ drift-lint scan infra/main.tf
DR001  critical  security group 'web-sg' has ingress from 0.0.0.0/0
        fix: restrict ingress to a known CIDR or security group
DR002  high     secret 'db_password' is in plain text
        fix: use a variable with sensitive = true or a secrets manager
2 findings (1 high, 1 critical)  max high
```

## Test

```bash
python -m pytest -q
```

## Known limits

- Audits the *config text*, not the deployed state: it cannot see actual
  drift.
- HCL/YAML parsing is regex-based; complex multi-line constructs may need
  a mapping file (planned).

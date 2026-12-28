"""drift-lint — IaC configuration drift auditor."""
__version__ = "0.1.0"

from drift_lint.model import ConfigError, IaCConfig, Resource, load
from drift_lint.rules import RULES, check_config
from drift_lint.engine import Report, exit_code, scan_file, scan_paths, summary_line

__all__ = [
    "ConfigError", "IaCConfig", "Resource", "load",
    "RULES", "check_config",
    "Report", "exit_code", "scan_file", "scan_paths", "summary_line",
]

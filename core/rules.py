"""
core/rules.py
Behavior rules — the AI's custom instruction set that grows from your corrections.
Stored as a simple JSON list so you can also edit it directly.
"""

import json
from pathlib import Path
from config import RULES_FILE


def _load() -> list:
    RULES_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not RULES_FILE.exists():
        RULES_FILE.write_text("[]")
    return json.loads(RULES_FILE.read_text())


def _save(rules: list):
    RULES_FILE.write_text(json.dumps(rules, indent=2))


def save_rule(rule: str):
    """Add a new behavioral rule from user correction."""
    rules = _load()
    if rule not in rules:
        rules.append(rule)
        _save(rules)
        print(f"[Rules] New rule saved: {rule}")
    else:
        print(f"[Rules] Rule already exists.")


def get_all_rules() -> str:
    """Return all rules as a formatted string for the system prompt."""
    rules = _load()
    if not rules:
        return ""
    return "\n".join(f"- {r}" for r in rules)


def delete_rule(index: int):
    """Remove a rule by its index (0-based)."""
    rules = _load()
    if 0 <= index < len(rules):
        removed = rules.pop(index)
        _save(rules)
        print(f"[Rules] Deleted: {removed}")


def list_rules():
    """Print all current rules."""
    rules = _load()
    if not rules:
        print("[Rules] No rules set yet.")
        return
    for i, r in enumerate(rules):
        print(f"  [{i}] {r}")

"""Render a private staging directory without touching the active profiles."""

import argparse
import json
import re
from pathlib import Path
from string import Template


def render(identity, output):
    root = Path(__file__).resolve().parent
    output = output.resolve()
    if output.is_relative_to(root.parents[1]):
        raise ValueError("Choose a private output directory outside the checkout.")
    patterns = {
        "group_id": r"-[1-9][0-9]{4,18}",
        "owner": r"[A-Za-z]{1,32}",
        "telegram_dm": r"[A-Za-z0-9_]{5,32}",
        "bot_suffix": r"[a-z0-9_]{0,25}bot",
    }
    if not isinstance(identity, dict) or set(identity) != set(patterns):
        raise ValueError("Expected only group_id, owner, telegram_dm and bot_suffix.")
    for name, pattern in patterns.items():
        if not isinstance(identity[name], str) or not re.fullmatch(pattern, identity[name]):
            raise ValueError(f"Invalid {name}")
    values = dict(identity, owner_lower=identity["owner"].lower())
    output.mkdir(mode=0o700, exist_ok=False)
    for template in sorted(root.glob("*/**/*.in")):
        target = output / template.relative_to(root).with_suffix("")
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        target.write_text(Template(template.read_text(encoding="utf-8")).substitute(values), encoding="utf-8")
        target.chmod(0o600)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("identity", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(json.loads(args.identity.read_text(encoding="utf-8")), args.output)

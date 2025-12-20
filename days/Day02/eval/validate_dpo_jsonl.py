from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List


def _expect(condition: bool, msg: str) -> None:
    if not condition:
        raise ValueError(msg)


def _is_message_list(x: Any) -> bool:
    return (
        isinstance(x, list)
        and all(isinstance(m, dict) and "role" in m and "content" in m for m in x)
        and all(isinstance(m.get("role"), str) and isinstance(m.get("content"), str) for m in x)
    )


def validate_row(row: Dict[str, Any]) -> None:
    _expect("input" in row, "missing input")
    _expect("preferred_output" in row, "missing preferred_output")
    _expect("non_preferred_output" in row, "missing non_preferred_output")

    _expect(_is_message_list(row["input"]), "input must be a list of messages")
    _expect(_is_message_list(row["preferred_output"]), "preferred_output must be a list of messages")
    _expect(_is_message_list(row["non_preferred_output"]), "non_preferred_output must be a list of messages")

    _expect(len(row["preferred_output"]) >= 1, "preferred_output must have >= 1 message")
    _expect(len(row["non_preferred_output"]) >= 1, "non_preferred_output must have >= 1 message")

    allowed_out_roles = {"assistant", "tool"}
    for msg in row["preferred_output"] + row["non_preferred_output"]:
        _expect(msg["role"] in allowed_out_roles, f"output role must be one of {allowed_out_roles}")

    _expect(any(m["role"] == "assistant" for m in row["preferred_output"]), "preferred_output missing assistant")
    _expect(any(m["role"] == "assistant" for m in row["non_preferred_output"]), "non_preferred_output missing assistant")


def main(argv: List[str]) -> None:
    if len(argv) < 2:
        print("Usage: python validate_dpo_jsonl.py path/to/dpo.jsonl")
        raise SystemExit(2)

    path = Path(argv[1]).expanduser().resolve()
    with path.open("r", encoding="utf-8-sig") as f:
        for i, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            try:
                validate_row(row)
            except Exception as e:
                raise ValueError(f"Row {i} invalid: {e}") from e

    print("OK:", path)


if __name__ == "__main__":
    main(sys.argv)


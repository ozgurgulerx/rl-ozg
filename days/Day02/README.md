# Day 02 — DPO on Azure AI Foundry (preference optimization, Azure-first)

Day 02 is about **Direct Preference Optimization (DPO)** in Azure AI Foundry: dataset contract, model support, beta, job ops, and how to evaluate results with a repeatable harness.

This day intentionally builds on Day 01’s *same task* (support ticket routing) so you can compare **RLFT vs DPO** later — but today you only ship DPO artifacts.

<details>
<summary><strong>Quick navigation</strong></summary>

- [What you ship](#what-you-ship-commit-these)
- [Pass/fail](#passfail)
- [Core concepts](#core-concepts-dpo-only)
- [Dataset contract](#dataset-contract-what-foundry-validates)
- [One-day schedule](#one-day-schedule)
- [Ready-made Python scripts](#ready-made-python-scripts-already-in-repo-also-shown-here)
- [References](#references-dpo-only)
</details>

---

## What you ship (commit these)

```
days/Day02/
├─ README.md
├─ TIER01.log
├─ TIER02.log
├─ TIER03.log
├─ bootstrap_day02_dpo.py
├─ data/
│  ├─ dpo_train.jsonl
│  └─ dpo_valid.jsonl
└─ eval/
   └─ validate_dpo_jsonl.py
```

Evidence to capture (screenshots/exports under `days/Day02/eval/`):

- [ ] DPO job id + model version + region/tier
- [ ] training curves/metrics exposed by Foundry for the run
- [ ] (optional) checkpoint list + which checkpoint you would deploy

---

## Pass/fail

You **pass Day 02** only if all are true:

- [ ] Foundry accepts `data/dpo_train.jsonl` and `data/dpo_valid.jsonl` (validator passes).
- [ ] You launched a DPO job **or** documented the blocker precisely (model/region access), including region/tier and attempted model versions. ([Microsoft Learn][1])
- [ ] You can explain `beta` in one sentence and justify your chosen value. ([Microsoft Learn][1])

You **fail Day 02** if any are true:

- [ ] Your dataset violates the contract (not exactly two outputs, wrong roles, missing assistant message). ([Microsoft Learn][1])
- [ ] You can’t reproduce dataset generation from a script.

---

## Core concepts (DPO only)

### DPO in one sentence

DPO updates a policy so that, for the same input, the **preferred output becomes more likely than the non-preferred output**, with a `beta` term controlling how tightly you anchor to a reference. ([Microsoft Learn][1])

### When DPO is the right tool

- subjective preferences (tone, style, safety posture) where there isn’t a single “correct” label
- you already have A/B logs, preference votes, or synthetic preference data
- you need a simpler/cheaper alternative to RLFT in regions/models where RLFT isn’t available

---

## Dataset contract (what Foundry validates)

Each JSONL line has:

- `input`: list of messages (roles like `developer`, `user`, and tool-related fields allowed per doc)
- `preferred_output`: list of messages (roles restricted; must include at least one `assistant` message)
- `non_preferred_output`: list of messages (same constraints; exactly one competing output)

Strict rules (don’t negotiate with the validator): ([Microsoft Learn][1])

- exactly two outputs: preferred vs non-preferred
- outputs roles are limited to `(assistant, tool)` and include at least one assistant message
- if tool calls are present, they must follow the documented constraints

---

## One-day schedule

### Block 0 — Model/region pre-flight (10–20m)

- Confirm a DPO-supported model is selectable in your region/tier. ([Microsoft Learn][1])
- Record the exact model/version string you will use.

### Block 1 — Generate DPO data (30–45m)

Run:

- `python3 days/Day02/bootstrap_day02_dpo.py`
- `python3 days/Day02/eval/validate_dpo_jsonl.py days/Day02/data/dpo_train.jsonl`

This generator builds pairs from Day 01’s routing labels:

- preferred: correct JSON route
- non-preferred: wrong-but-valid JSON route

### Block 2 — Launch DPO job in Foundry (30–45m)

- Upload train + valid JSONL. ([Microsoft Learn][1])
- Start with `beta` in a conservative range (doc guidance is typically ~0.1–0.5). ([Microsoft Learn][2])
- Kick the job and record job id + settings in `TIER01.log`.

### Block 3 — Inspect results (30–45m)

- Capture the run curves/metrics visible in Foundry.
- Decide which checkpoint you would deploy (and why).

---

## Ready-made Python scripts (already in repo, also shown here)

<details>
<summary><code>days/Day02/bootstrap_day02_dpo.py</code></summary>

```python
from __future__ import annotations

import json
import os
import random
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple


REPO_ROOT = Path(__file__).resolve().parents[2]
DAY02_DIR = REPO_ROOT / "days" / "Day02"
DAY01_TRAIN = REPO_ROOT / "days" / "Day01" / "data" / "rft_train.jsonl"
DAY01_VALID = REPO_ROOT / "days" / "Day01" / "data" / "rft_valid.jsonl"


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: Iterable[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def make_pair(item: Dict[str, Any], rng: random.Random) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    preferred = {
        "category": item["label_category"],
        "priority": item["label_priority"],
        "route_to": item["label_route_to"],
        "needs_human": item["label_needs_human"],
    }

    # Wrong-but-valid negative: flip category to a different allowed value and set a plausible route.
    allowed_categories = list(item.get("allowed_categories", []))
    bad_category = next(c for c in allowed_categories if c != item["label_category"])
    non_preferred = {**preferred, "category": bad_category}

    return preferred, non_preferred


def item_to_dpo_row(item: Dict[str, Any], rng: random.Random) -> Dict[str, Any]:
    preferred, non_preferred = make_pair(item, rng)
    return {
        "input": item["messages"],
        "preferred_output": [{"role": "assistant", "content": json.dumps(preferred, separators=(",", ":"))}],
        "non_preferred_output": [
            {"role": "assistant", "content": json.dumps(non_preferred, separators=(",", ":"))}
        ],
    }


def main() -> None:
    rng = random.Random(13)
    train_items = read_jsonl(DAY01_TRAIN)
    valid_items = read_jsonl(DAY01_VALID)

    train_rows = [item_to_dpo_row(item, rng) for item in train_items]
    valid_rows = [item_to_dpo_row(item, rng) for item in valid_items]

    write_jsonl(DAY02_DIR / "data" / "dpo_train.jsonl", train_rows)
    write_jsonl(DAY02_DIR / "data" / "dpo_valid.jsonl", valid_rows)
    print("Wrote:", DAY02_DIR / "data" / "dpo_train.jsonl")
    print("Wrote:", DAY02_DIR / "data" / "dpo_valid.jsonl")


if __name__ == "__main__":
    os.chdir(REPO_ROOT)
    main()
```

</details>

<details>
<summary><code>days/Day02/eval/validate_dpo_jsonl.py</code></summary>

```python
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List


def _expect(condition: bool, msg: str) -> None:
    if not condition:
        raise ValueError(msg)


def _is_message_list(x: Any) -> bool:
    return isinstance(x, list) and all(isinstance(m, dict) and "role" in m and "content" in m for m in x)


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
            validate_row(row)
    print("OK:", path)


if __name__ == "__main__":
    main(sys.argv)
```

</details>

---

## References (DPO only)

- DPO how-to (dataset format, model support, UI/REST steps): [Microsoft Learn][1]
- Fine-tuning workflow (artifacts, pause/resume, checkpoints): [Microsoft Learn][2]
- Cost management guidance: [Microsoft Learn][3]

[1]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning-direct-preference-optimization?view=foundry-classic "Direct preference optimization - Azure OpenAI | Microsoft Learn"
[2]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning?view=foundry-classic "Customize a model with Microsoft Foundry fine-tuning - Azure OpenAI | Microsoft Learn"
[3]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning-cost-management?view=foundry-classic "Fine-tuning cost management - Azure OpenAI | Microsoft Learn"

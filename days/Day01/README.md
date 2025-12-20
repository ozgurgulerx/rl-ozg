# Day 01 — The Gom Jabbar of Alignment (pass/fail, no excuses)

Ozgur — I re-checked the docs, and yes: **to cover RLFT (Azure “Reinforcement Fine-Tuning / RFT”) comprehensively in one Day 01**, you must explicitly hit **(a)** model + region constraints, **(b)** dataset rules, **(c)** *all* grader types + templating, **(d)** response_format JSON schema, **(e)** RLFT-specific hyperparams + metrics + auto-evals, **(f)** job lifecycle (pause/resume/checkpoints), **(g)** cost controls + the $5k auto-pause, and **(h)** how DPO fits + when it wins. This Day 01 below includes all of that, end-to-end. ([Microsoft Learn][1])

---

## Day 01 — RLFT on Azure AI Foundry (RFT + DPO, fully scoped)

### Outputs by end of Day 01 (ship these)

1. **RFT**: train/valid JSONL + **grader stack** (at least Python, ideally multigrader) + launched RLFT job on `o4-mini-2025-04-16` (or `gpt-5-2025-08-07` *if* you’re in private preview). ([Microsoft Learn][1])
2. **DPO**: preference JSONL (preferred vs non-preferred) + launched DPO job on a supported model (`gpt-4o-2024-08-06`, `gpt-4.1-2025-04-14`, `gpt-4.1-mini-2025-04-14`). ([Microsoft Learn][2])
3. **Evidence**: a simple eval harness + a 3-way comparison (base vs RFT vs DPO) + screenshots/exports of key curves/metrics. ([Microsoft Learn][1])
4. **Blog draft**: “RFT vs DPO on Azure Foundry: what becomes possible, what breaks, and how to debug.”

---

## What you must learn today (the full RLFT scope)

### Azure AI Foundry RLFT capabilities you must internalize

- **Model support**: RFT supports `o4-mini-2025-04-16`; `gpt-5-2025-08-07` is preview/private. ([Microsoft Learn][1])
- **RFT data requirements**: JSONL, `messages` array; last message must be `user`; must provide both train and validation; you can include extra fields for graders. ([Microsoft Learn][1])
- **RFT grader types (all of them)**:
  - text comparison (`string_check`, `text_similarity` + supported metrics list),
  - model graders (`score_model`, with supported grading models + “no deployment needed”),
  - code graders (`python` with strict sandbox + included libs),
  - multigrader (combine graders via arithmetic expression),
  - endpoint grader (preview). ([Microsoft Learn][1])
- **Templating**: `{{ item.* }}` and `{{ sample.* }}` including `sample.output_text` and `sample.output_json`. ([Microsoft Learn][1])
- **Response format**: optional `json_schema` with strict mode; makes grading easier using `sample.output_json`. ([Microsoft Learn][1])
- **RLFT hyperparams + what they do**: `eval_interval`, `eval_samples`, `compute_multiplier`, `reasoning_effort`. ([Microsoft Learn][1])
- **Training signals & debugging**: reward curves + reasoning-token curves; divergence = likely reward hacking → redesign grader. ([Microsoft Learn][1])
- **Auto-evals**: Foundry creates evaluations automatically during RLFT at `eval_interval`, visible via UI. ([Microsoft Learn][1])
- **Cost & safety gates**: preprocessing includes safety checks (not billed), post-training safety steps (not billed); RFT billed mainly by training hours + model-grader tokens; service auto-pauses at $5k total training cost. ([Microsoft Learn][3])
- **Job ops**: checkpoints, pause/resume, events, results.csv, and that Foundry keeps recent deployable checkpoints. ([Microsoft Learn][4])

### DPO (as the sibling technique) you must learn today

- **When DPO wins**: subjective preference alignment (tone/style/content choices) where there’s no single “correct”. ([Microsoft Learn][2])
- **Dataset format**: `{ input, preferred_output, non_preferred_output }`; exactly two completions; role constraints for outputs; tools/parallel_tool_calls allowed in `input`. ([Microsoft Learn][2])
- **Model support & reuse**: supported base models listed above; can DPO from base or from an SFT-finetuned model if it’s a supported version. ([Microsoft Learn][2])
- **Key knob**: `Beta` controls attention to reference; smaller beta → more drift from reference (typical 0.1–0.5). ([Microsoft Learn][4])

---

## The one-day schedule (cram + build + launch)

### Block 0 — Minimal setup (Foundry mechanics) (30–45m)

**Goal:** you can upload data, start jobs, inspect metrics, pause/resume.

- Confirm you can reach **Build → Fine-tune** in Foundry and that validation checks run on upload. ([Microsoft Learn][4])
- Internalize file constraints: **JSONL, UTF-8 with BOM, <512MB**; for large files prefer import from Blob. ([Microsoft Learn][4])
- Pick training tier (capability): Standard vs Global vs Developer (preview) depending on residency/cost/queue. ([Microsoft Learn][4])

**Read now (only what matters):**

- Foundry fine-tuning workflow basics (data upload, checkpoints, pause/resume, results.csv). ([Microsoft Learn][4])

### Block 1 — Choose the RLFT task (must be verifiable) (10m)

Pick a task where success can be checked *algorithmically* (this is RLFT’s sweet spot). ([OpenAI Platform][5])

**Use the official-style Day 01 example (recommended):**
“Fill `?` operators to reach target = 100” (Countdown-style). It’s perfect because:

- grader is deterministic (no human preference needed),
- RLFT learns search/exploration pressure,
- and Foundry’s Python sandbox includes **sympy** to parse/evaluate safely. ([Microsoft Learn][1])

### Block 2 — Build the RFT dataset (train + validation) (45–60m)

RFT requires both train & validation, last message must be `user`, and you can carry extra fields for graders. ([Microsoft Learn][1])

**One JSONL line (pattern):**

```json
{
  "messages": [
    {"role":"developer","content":"Solve the puzzle. Replace ? with + - * / to make the equation true. Return JSON."},
    {"role":"user","content":"1 ? 2 ? 3 ? 4 ? 5 ? 6 ? 7 ? 8 ? 9 = 100"}
  ],
  "target": 100,
  "allowed_ops": ["+","-","*","/"],
  "numbers": [1,2,3,4,5,6,7,8,9]
}
```

You’ll create:

- `rft_train.jsonl` (200–500 items)
- `rft_valid.jsonl` (50–100 items)

**Learn while doing:**

- `messages` and `tools` are the only reserved keys in reinforcement examples; extra fields become `item.*` for grading. ([OpenAI Platform][6])

### Block 3 — Define graders (this is the RLFT moat) (90–120m)

#### 3A) Templating rules (must memorize)

You can reference:

- model output as `{{ sample.output_text }}` or `{{ sample.output_json }}`
- your ground truth fields as `{{ item.target }}`, `{{ item.numbers }}`, etc. ([Microsoft Learn][1])

#### 3B) Implement the deterministic Python grader (required)

Why: deterministic rewards beat vibes, and debugging becomes mechanical.

**What you must match from Foundry:**

- Your code must define `grade(sample, item)` and return a numeric score. ([Microsoft Learn][1])
- Sandbox limits (must design for them): no network, 2 min runtime, 1 CPU, 2GB RAM; code <256KB. ([Microsoft Learn][1])
- Useful built-ins available (exploit these): `sympy`, `jsonschema`, `pydantic`, `rapidfuzz`, etc. ([Microsoft Learn][1])

**What your grader should do (minimum spec):**

1. Parse model output (JSON schema or fallback to text).
2. Extract proposed expression/solution.
3. Validate it uses allowed ops and the exact numbers in order.
4. Evaluate expression safely (sympy) and check equals target.
5. Return:
   - `1.0` if correct
   - `0.0` otherwise
   - *(optional)* partial credit (e.g., correct format but wrong math = 0.2)

#### 3C) Add an optional model grader for “style” or explanation quality

Foundry model graders:

- take a prompt + model output and produce a numeric score (`score_model`). ([Microsoft Learn][1])
- allowed grader models include `gpt-4o-2024-08-06` and `o3-mini-2025-01-31`, and they don’t require deployments. ([Microsoft Learn][1])

#### 3D) Combine with a multigrader (recommended)

Multigrader combines sub-scores via `calculate_output` expression and supports arithmetic + functions (`min/max/sqrt/log/...`). ([Microsoft Learn][1])

**When multigrader is worth it (rule):**
If you care about both hard correctness and soft quality. (Hard correctness alone → Python grader alone is usually enough.)

### Block 4 — Force structured output with `response_format` JSON schema (30–45m)

This dramatically stabilizes training + grading because you can grade `sample.output_json`. ([Microsoft Learn][1])

For the puzzle task, require:

```json
{ "solution": "1 + 2 + ... = 100" }
```

Use strict JSON schema in the RFT job config. ([Microsoft Learn][1])

### Block 5 — Launch the RFT job and learn to debug it (30–45m to launch + then monitor)

#### Choose model

- RFT supports `o4-mini-2025-04-16` (and `gpt-5-2025-08-07` preview/private). ([Microsoft Learn][1])

#### Set RLFT-specific hyperparams (know what each does)

- `eval_interval`, `eval_samples`, `compute_multiplier`, `reasoning_effort`. Defaults (`auto`) are heuristic-driven; start there unless you have a reason. ([Microsoft Learn][1])

#### Read the metrics like a pro

You MUST track:

- `train_reward_mean` and `valid_reward_mean` (trend matters more than step-to-step values) ([Microsoft Learn][1])
- `train_reasoning_tokens_mean` and `valid_reasoning_tokens_mean` (behavioral shift; can go up or down) ([Microsoft Learn][1])

**The one RLFT debugging rule you need Day 01:**
If rewards diverge hard (train ↑, valid flat/↓), assume reward hacking → fix grader (tighten parsing, add anti-cheat checks, add penalties for malformed shortcuts). ([Microsoft Learn][1])

#### Know the Foundry special behaviors

- RFT auto-pauses when total training cost hits $5,000; you can deploy checkpoint or resume. ([Microsoft Learn][1])
- RFT costs include hourly core training + (if using model grader) grading tokens billed separately. ([Microsoft Learn][3])
- Foundry creates automatic evaluations during training; inspect them for early stopping decisions. ([Microsoft Learn][1])

### Block 6 — Build DPO data from your RLFT grader (bridge the two methods) (60–90m)

DPO format is strict:

- `input`, `preferred_output`, `non_preferred_output`
- only two completions
- outputs roles limited to `(assistant, tool)` and each must include at least one assistant message. ([Microsoft Learn][2])

**Fast, clean way to generate pairs (no humans):**

1. Sample K outputs per prompt from the base model.
2. Score each output with the same logic you used in your RLFT python grader (locally).
3. Pick:
   - preferred = best-scoring
   - non-preferred = worst-scoring
4. Save as `dpo_train.jsonl` / `dpo_valid.jsonl`.

This single trick makes Day 01 coherent: one spec → two training methods.

### Block 7 — Launch the DPO job and learn the knobs (30–45m)

DPO model support in Foundry (as of the doc):

- `gpt-4o-2024-08-06`, `gpt-4.1-2025-04-14`, `gpt-4.1-mini-2025-04-14` (regional availability varies; check models page). ([Microsoft Learn][2])

Key parameter:

- Beta ~ 0.1–0.5; smaller beta → more drift from reference. ([Microsoft Learn][4])

You can run DPO via Foundry UI (steps listed in doc) or REST; doc includes a curl example using `/openai/v1/fine_tuning/jobs` with `method.type:"dpo"`. ([Microsoft Learn][2])

### Block 8 — Ops + governance: checkpoints, pause/resume, events, results (30–45m)

You need this to operate RLFT in real projects:

- Checkpoints: created each epoch; deployable; can be used for subsequent fine-tuning; Foundry retains recent deployable versions. ([Microsoft Learn][4])
- Pause/resume: usable from UI and REST; pause yields a deployable checkpoint after safety evals complete. ([Microsoft Learn][4])
- Events: list job events via REST; essential for debugging. ([Microsoft Learn][4])
- results.csv: downloadable job artifact for analysis (loss/accuracy for standard FT; RFT has reward/reasoning metrics + auto-evals). ([Microsoft Learn][4])

### Block 9 — “What problems become reachable” (keep this as your consulting framing)

#### Use RFT when:

- Task is verifiable (pass/fail or scalar from code), labels are scarce, and you need better multi-step behavior. ([Microsoft Learn][1])

**Concrete RFT-able examples (enterprise-applicable):**

- Tool call reliability: include `tools` in training items; grade whether the produced tool JSON is valid and meets constraints (tools are reserved key alongside messages). ([OpenAI Platform][6])
- Schema extraction: enforce `response_format` JSON schema; grade parsing + required fields. ([Microsoft Learn][1])
- Rule-heavy compliance: code grader checks rule satisfaction; model grader checks explanation clarity. ([Microsoft Learn][1])
- Math/logic/coding tasks: Countdown/MedMCQ/legal clause matching are listed as example datasets/projects in the RFT doc. ([Microsoft Learn][1])

#### Use DPO when:

- No single correct answer; you want the model to prefer certain styles/tones/choices.
- You have A/B logs or preference signals and want fast alignment. ([Microsoft Learn][2])

---

## The “inner workings” you must be able to explain after Day 01

### RFT (RLFT) in plain engineering terms

Platform loop: sample multiple candidate answers → grade each with your grader → apply policy-gradient-style update to increase probability of higher-scoring answers, repeated over dataset/epochs. ([OpenAI Platform][7])

Your job is not “RL math.” Your job is reward design + anti-hacking + eval discipline.

### DPO in plain engineering terms

Given (prompt, preferred, non-preferred), optimize weights so preferred becomes more likely than non-preferred, with beta controlling how much it anchors to a reference. ([Microsoft Learn][2])

---

## Blog post skeleton (write as you work)

1. Why RLFT needs verifiable tasks (not vibes)
2. Dataset format traps (RFT requires validation; last message user; extra fields become `item.*`) ([Microsoft Learn][1])
3. Grader taxonomy + templating + why multigrader is the real lever ([Microsoft Learn][1])
4. Response schema enforcement (`response_format`) and why it changes everything ([Microsoft Learn][1])
5. Reading reward curves + reasoning token curves; how to detect reward hacking ([Microsoft Learn][1])
6. DPO as “pairwise compression of the same spec”; beta intuition ([Microsoft Learn][2])
7. Cost + pause/resume/checkpoints as product operations (not afterthoughts) ([Microsoft Learn][1])

---

## Sources (all official docs)

- Microsoft Learn — RFT (models, data reqs, grader types/specs, python sandbox + libs, response_format JSON schema, RFT hyperparams, reward/reasoning metrics, auto-evals, example datasets). ([Microsoft Learn][1])
- Microsoft Learn — DPO (dataset format, role constraints, tool support in input, model support, UI steps, REST example). ([Microsoft Learn][2])
- Microsoft Learn — Foundry fine-tuning workflow (file constraints, tiers, checkpoints, pause/resume behavior, results artifacts, REST ops/events). ([Microsoft Learn][4])
- Microsoft Learn — Fine-tuning cost management (RFT pricing model + what’s billed vs not; grader token billing). ([Microsoft Learn][3])
- OpenAI docs — RFT mental model (sample→grade→update) and why tasks must be verifiable. ([OpenAI Platform][7])

[1]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/reinforcement-fine-tuning?view=foundry-classic "Reinforcement fine-tuning - Microsoft Foundry | Microsoft Learn"
[2]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning-direct-preference-optimization?view=foundry-classic "Direct preference optimization - Azure OpenAI | Microsoft Learn"
[3]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning-cost-management?view=foundry-classic "Fine-tuning cost management - Azure OpenAI | Microsoft Learn"
[4]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning?view=foundry-classic "Customize a model with Microsoft Foundry fine-tuning - Azure OpenAI | Microsoft Learn"
[5]: https://platform.openai.com/docs/guides/rft-use-cases "Reinforcement fine-tuning use cases | OpenAI API"
[6]: https://platform.openai.com/docs/api-reference/fine-tuning "Fine-tuning | OpenAI API Reference"
[7]: https://platform.openai.com/docs/guides/reinforcement-fine-tuning "Reinforcement fine-tuning | OpenAI API"


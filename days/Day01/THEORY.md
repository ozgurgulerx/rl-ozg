# Day 01 — Theory (RLFT/RFT on Azure AI Foundry)

This page is the minimal mental model you should be able to recite while debugging Foundry runs.

## 1) RLFT in one sentence

RLFT/RFT is policy optimization from a programmable reward signal: the platform samples candidate outputs, your grader assigns scores, and training updates the policy to increase probability of high-scoring outputs (with guardrails). ([Microsoft Learn][1])

## 2) Why RLFT wants verifiable tasks

RLFT is strongest when reward is computable (pass/fail or scalar) and hard to game:

- deterministic graders (Python) → stable learning + mechanical debugging
- model graders → useful, but cost + judge drift + hackability goes up

Rule: if you can’t write a tight grader + an anti-cheat checklist, RLFT will Goodhart you.

## 3) The Foundry data contract (what the UI validator enforces)

- JSONL with `messages` array; last message must be `user`. ([Microsoft Learn][1])
- Provide both train + validation files. ([Microsoft Learn][1])
- Extra fields become `item.*` and are available to graders via templating. ([Microsoft Learn][1])

## 4) Graders are the moat (taxonomy + composition)

Foundry grader types you must be able to combine: ([Microsoft Learn][1])

- Python code grader (`python`): deterministic scoring, strict sandbox
- Text checks (`string_check`, `text_similarity`): fast constraints and similarity scoring
- Model grader (`score_model`): LLM-as-judge scoring without deployments
- Multigrader: combine multiple graders into one scalar via arithmetic expression
- Endpoint grader (preview): external scoring endpoint

Templating primitives to memorize: ([Microsoft Learn][1])

- `{{ item.* }}`: fields from your JSONL line
- `{{ sample.output_text }}`: raw output
- `{{ sample.output_json }}`: structured output (if you enforce `response_format`)

## 5) `response_format` (JSON schema) is a stability tool

Enforcing strict structured output makes reward computation reliable because graders can target `sample.output_json` instead of brittle text parsing. ([Microsoft Learn][1])

## 6) RLFT knobs and what they change

Hyperparams called out in Foundry docs: ([Microsoft Learn][1])

- `eval_interval`: how often auto-evals run
- `eval_samples`: how many eval rollouts are used
- `compute_multiplier`: how much training compute you buy (affects throughput/cost)
- `reasoning_effort`: changes reasoning token budget/behavior

Default `auto` is the right starting point; only override with a hypothesis + ablation.

## 7) The two curves that matter first

Track these as your first dashboard-literacy checks: ([Microsoft Learn][1])

- `train_reward_mean` vs `valid_reward_mean`
- `train_reasoning_tokens_mean` vs `valid_reasoning_tokens_mean`

Core rule: train reward up + valid flat/down is usually reward hacking or distribution shift → tighten grader + add anti-cheat checks + re-run. ([Microsoft Learn][1])

## 8) Ops + cost control are part of the algorithm

- Jobs produce checkpoints; pause/resume and events are first-class ops tools. ([Microsoft Learn][4])
- Cost is not optional: Foundry auto-pauses at $5k total training cost. ([Microsoft Learn][1])

## 9) Where DPO fits (sibling method)

DPO is preference optimization from pairs: it pushes preferred outputs above non-preferred, anchored by a beta coefficient. ([Microsoft Learn][2])

Practical division:

- Use RLFT when you can write an objective grader and want stronger multi-step behavior.
- Use DPO when the target is subjective and you can reliably produce preference pairs (human or synthetic).
- Bridge trick: use your RLFT grader locally to generate preference pairs for DPO.

[1]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/reinforcement-fine-tuning?view=foundry-classic "Reinforcement fine-tuning - Microsoft Foundry | Microsoft Learn"
[2]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning-direct-preference-optimization?view=foundry-classic "Direct preference optimization - Azure OpenAI | Microsoft Learn"
[4]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning?view=foundry-classic "Customize a model with Microsoft Foundry fine-tuning - Azure OpenAI | Microsoft Learn"


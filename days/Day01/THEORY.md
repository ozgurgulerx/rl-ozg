# Day 01 — Theory (RLFT/RFT on Azure AI Foundry)

This is the minimum mental model you should be able to explain while looking at Foundry RLFT curves.

Companion: deeper concepts and use-case map in `planning/rlft_concepts.md`.

<details>
<summary><strong>Quick navigation</strong></summary>

- [RLFT in one sentence](#rlft-in-one-sentence)
- [Why verifiable tasks](#why-verifiable-tasks-are-the-sweet-spot)
- [The three contracts](#the-three-contracts-what-makes-rlft-operational)
- [The two curves](#the-two-curves-you-read-first)
- [Ops + cost](#ops--cost-are-part-of-the-algorithm)
</details>

## RLFT in one sentence

RLFT/RFT optimizes a policy to produce outputs that score higher under your **grader-defined reward**: the platform samples candidate answers, grades them, and updates the model to increase the probability of high-reward outputs. ([Microsoft Learn][1])

## Why “verifiable tasks” are the sweet spot

RLFT is easiest to debug when reward is:

- deterministic (Python grader / rule checks)
- hard to game (anti-cheat checks, strict schemas)
- aligned with your real success metric (pass/fail, constraint satisfaction)

If reward is vague, RLFT will Goodhart it. Your job is to design reward so “high score” means “actually correct.”

## The three contracts (what makes RLFT operational)

1) **Data contract** (validator enforced) ([Microsoft Learn][1])

- JSONL with `messages` array; last message must be `user`
- train + validation required
- extra fields become `item.*`

2) **Output contract** (`response_format`) ([Microsoft Learn][1])

- strict JSON schema makes grading reliable (`sample.output_json`)
- remove hack surface: `additionalProperties: false`, tight `required`

3) **Reward contract** (graders) ([Microsoft Learn][1])

- Python grader for correctness (deterministic)
- optional text/model graders for soft preferences, but gate them behind correctness

## The two curves you read first

From Foundry metrics: ([Microsoft Learn][1])

- `train_reward_mean` vs `valid_reward_mean`
- `train_reasoning_tokens_mean` vs `valid_reasoning_tokens_mean`

Fast triage:

> [!TIP]
> - train↑, valid↓/flat → reward hacking or valid OOD → tighten grader + align valid distribution
> - reasoning tokens↑, reward flat → you’re paying for thinking without signal → fix reward or task
> - reward oscillation → unstable updates or inconsistent grading → simplify reward / increase eval samples

## Ops + cost are part of the algorithm

- Checkpoints + pause/resume + events are how you operate RLFT safely. ([Microsoft Learn][4])
- Cost guardrails are mandatory; Foundry can auto-pause at $5k total training cost. ([Microsoft Learn][3])

[1]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/reinforcement-fine-tuning?view=foundry-classic "Reinforcement fine-tuning - Microsoft Foundry | Microsoft Learn"
[3]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning-cost-management?view=foundry-classic "Fine-tuning cost management - Azure OpenAI | Microsoft Learn"
[4]: https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/fine-tuning?view=foundry-classic "Customize a model with Microsoft Foundry fine-tuning - Azure OpenAI | Microsoft Learn"

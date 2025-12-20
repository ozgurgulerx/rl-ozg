# Day 01 – REINFORCE + Logging That Transfers to RLFT

## Why this day exists (high leverage)

If you can’t make sense of:

- reward curves
- entropy collapse
- “policy drift” (KL)
- mode collapse / reward hacking

…you can’t debug RLFT/GRPO later. Today you build a tiny system where those signals are **not abstract**: you can force them to happen on demand.

## Is Day 01 too heavy?

No—**Tier 1 is the day**. Tier 2/3 are optional extensions.

- If you only have **45–60 min**: do Tier 1 with **two runs** (baseline off/on) + **two plots** (reward + entropy).
- If you have more time/energy: use Tier 2/3 to preview reward hacking + KL stability knobs.

If you want the deeper explanations without cluttering the lab, use:

- `days/Day01/THEORY.md`

## Learning Goals (mapped to the 100-day outcome)

- Build a **minimal, reusable RL experiment scaffold** with logs + plots you can diff between runs.
- Refresh **text-relevant policy gradient intuition**: REINFORCE, advantage, baselines, entropy.
- Start your “RLFT dashboard literacy”: learn what it *looks like* when training is:
  - improving
  - collapsing (entropy → 0, action histogram spikes)
  - stuck (advantage noise, no consistent drift)

## Key concepts (short + practical)

### REINFORCE in one sentence

You push up the log-prob of actions that produced higher-than-expected returns:

`grad ~ (R - baseline) * ∇ log π(a)`

In RL-for-LLMs, this is the DNA inside PPO/GRPO-style updates—just with sequences/tokens and extra regularizers.

### Baseline / Advantage (variance control)

`advantage = return - baseline` is **not** for biasing learning toward “better” actions (the return already does that). It’s for **reducing gradient variance** so updates don’t thrash.

Practical mental model:

- **No baseline**: learning works, but is noisy; you’ll see jagged reward and unstable action selection.
- **With baseline**: you should see smoother improvements and less oscillation.

### Entropy (anti-collapse pressure)

Policy entropy is your “are we still exploring?” gauge.

- Too high entropy: you’re not committing; reward plateaus.
- Too low entropy too early: you collapsed to a mode; in LLM RLFT this often couples with reward hacking.

### “KL” intuition (policy drift)

In RLFT/RLHF, you almost always control drift away from an SFT/reference policy with a KL penalty. In this toy bandit, you can log a **KL-ish proxy**:

- keep a frozen copy of the initial policy distribution `π_ref`
- compute `KL(π || π_ref)` over arms each episode

If KL grows too fast, you’re “moving too far, too fast” — the same instability you’ll later see with RLFT collapse.

## Labs (do the smallest thing that teaches the most)

### Tier 1 (Must Do): N-armed bandit + REINFORCE + baseline + plots

**What you implement**

- N-armed Bernoulli bandit
- Softmax policy over arms (trainable logits)
- REINFORCE updates
- EMA (or running-mean) baseline
- Logging to `metrics.csv` (or `metrics.jsonl`)
- Plots: reward + entropy (and optionally KL-proxy)

**What you log (this is the point)**

- `episode`, `reward`
- `baseline`, `advantage`
- `policy_entropy`
- `p_best_arm` (or top-1 action frequency) as a collapse proxy
- optional: `kl_to_init`

**Recommended run matrix (fast + informative)**

Run these two first:

- Baseline OFF (expect noisy learning)
- Baseline ON (expect smoother learning)

Then one “break it on purpose” run:

- Baseline ON + too-large LR or reward scale (expect collapse / oscillation)

**Expected artifacts (commit these)**

- `days/Day01/bandit_reinforce_baseline.py`
- `days/Day01/out/metrics.csv`
- `days/Day01/out/reward_curve.png`
- `days/Day01/out/entropy_curve.png`

### Tier 2 (Deepen): Contextual bandit + diagnose a reward shortcut

You create “prompt types” (contexts) and a spurious feature that makes a shortcut arm look good.

**Why this matters for RLHF/RLFT**

This is the toy version of:

- length bias (longer answers score better)
- template hacks (model learns a pattern that the reward likes)
- distribution shift (reward model trained on one data distribution, used on another)

**Artifacts**

- `days/Day01/contextual_bandit_diag.py` (or extend Tier 1 file)
- `days/Day01/out/context_action_heatmap.png`

### Tier 3 (Stretch): Toy sequence policy + KL penalty knob

Implement a tiny “token policy” that generates short sequences and gets scored by a programmable grader.

**Why it matters**

It’s the closest small-scale mirror of RLFT you can do without spinning up an LLM:

- sequence-level reward
- entropy/length coupling
- KL coefficient as a stability knob

**Artifacts**

- `days/Day01/toy_seq_pg_kl.py`
- `days/Day01/out/kl_sweep.png`

## What “good” looks like (diagnostic expectations)

- Reward should trend upward *somewhat* under reasonable LR.
- Entropy should decline gradually (commitment) but not instantly (collapse).
- With baseline ON:
  - advantage variance should look smaller
  - reward curve should be smoother
- If you crank LR/reward scale:
  - entropy collapses quickly
  - action histogram spikes
  - reward can oscillate (overshooting)

## Reading (off-hours only)

- DeepMind: “Understanding Learning from Human Preferences” — objective + optimization sections; connect preference learning to REINFORCE-like gradients.
- OpenAI RFT / RLFT docs (overview level) — map today’s metrics to real RLFT dashboards.



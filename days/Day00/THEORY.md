# Day 01 – Theory (REINFORCE + Metrics That Transfer to RLFT)

This page exists so Day 01 can be **execution-first** while still giving you a sharp, reusable mental model. Read it once, then treat it like a reference when you see weird curves.

## 1) The smallest RL mental model that actually transfers to RL-for-LLMs

You can treat RLFT/RLHF as:

- A policy `πθ` that generates an output (action / sequence)
- A scalar reward `R` for that output (from a grader, judge model, or reward model)
- An update rule that increases the probability of outputs with higher-than-expected reward
- A constraint/regularizer (usually KL to a reference policy) to prevent the policy from drifting into degenerate behavior

Today’s bandit is the compressed version of that entire story.

## 2) REINFORCE: what it is and what it is not

### The estimator

REINFORCE is the log-derivative trick applied to a stochastic policy:

- Sample `a ~ πθ(a|s)`
- Observe scalar return `R`
- Update with:

`∇θ J(θ) ≈ (R - b(s)) · ∇θ log πθ(a|s)`

### What to internalize

- **This is a probability-shaping algorithm**, not a supervised loss.
- It does **not** need differentiability through the environment/judge.
- In LLM RLFT, the “action” is effectively a **sequence**; you often use a per-token sum of log-probs.

## 3) Baselines and advantage: why your Day 01 runs will look different

### Baseline doesn’t change the optimal policy

Subtracting a baseline `b(s)` keeps the estimator unbiased (under mild conditions) but reduces variance.

Practical meaning:

- Without a baseline, the gradient magnitude swings wildly because `R` is noisy.
- With a baseline, you’re training on “surprise” (`advantage`) rather than raw reward.

### Advantage is the unit of “credit assignment” you will debug later

In PPO/GRPO-style RLFT you’ll stare at:

- advantage distributions
- advantage clipping effects
- advantage normalization

If you don’t build intuition here, RLFT debugging becomes superstition.

## 4) Entropy: your early-warning collapse detector

Entropy is a compact proxy for “are we collapsing to one mode?”

- **Bandit**: entropy collapses when the policy puts most mass on one arm.
- **LLM RLFT**: entropy collapse often shows up as:
  - repetitive phrasing / templated responses
  - overly short or overly long outputs (depending on reward bias)
  - sudden loss of diversity

Rule of thumb:

- Entropy should typically go down *gradually* as the policy learns.
- If entropy goes to ~0 quickly, you’re likely over-updating (LR too high, reward scale too high, weak constraints).

## 5) KL-to-reference: the stability knob you’ll keep coming back to

In RLFT/RLHF you almost always add a penalty:

`objective ≈ reward - β · KL(πθ || π_ref)`

Interpretation:

- `β` is a trust-region-like knob: how hard you’re allowed to move away from the reference.
- Increasing `β` usually stabilizes training but can reduce maximum reward improvement.

Day 01 proxy (bandit):

- Save `π_ref` at init
- Log `KL(πθ || π_ref)` each episode

This is your toy version of “KL spikes” in RLFT logs.

## 6) Failure modes (and how they show up in metrics)

### A) Collapse / mode seeking

- **Symptoms**:
  - entropy → 0 quickly
  - action histogram spikes
  - reward may jump then oscillate or plateau
- **Typical cause**:
  - LR too high
  - reward scale too high
  - no/weak baseline and/or no KL constraint (in real RLFT)

### B) Stagnation

- **Symptoms**:
  - reward flat
  - entropy stays high
  - advantage looks like noise around 0
- **Typical cause**:
  - LR too low
  - reward signal too weak / too noisy
  - policy parameterization too constrained

### C) “Reward shortcut” / hacking (preview for reward modeling)

- **Symptoms**:
  - reward improves but behavior becomes obviously wrong
  - metric slices disagree (reward up overall, but per-context metrics degrade)
- **In RLHF/RLAIF terms**:
  - length bias
  - template hacks
  - judge exploits

## 7) How today maps to real RLFT dashboards

- **Reward curve** → reward model / judge score on rollouts
- **Entropy** → diversity/exploration, early collapse signal
- **KL** → policy drift from SFT/reference; stability vs improvement control
- **Action histogram** → mode collapse proxy (in LLMs: repeated patterns)

If you learn to *read* these in a bandit, you can read them in PPO/GRPO runs.

## 8) “Day 01 too heavy?” — the intended minimal path

If you’re short on time, Day 01 is only:

- One script (bandit + baseline)
- Two runs (baseline off/on)
- Two plots (reward + entropy)

Everything else (contextual bandit, KL proxy, toy sequence) is optional.

The goal is not to learn “all RL.” The goal is to install a debugging reflex: **when curves look weird, you know what knob to touch and why**.

# Day 02 – KL-Regularized RLHF Objective & Pipeline Sketch

## Learning Goals

- Build an operational understanding of KL-regularized RLHF/RLFT objectives on a toy text-like policy.
- Practice reading and shaping reward vs KL trade-offs, anticipating real RLHF training curves.
- Sketch the first end-to-end RLHF/RLFT pipeline layout you’ll later run on real models.

## Learning Content (Labs)

- Implement a small categorical “text token” policy and a KL-regularized objective to a reference policy; run simple updates and log reward, KL, and entropy.
- Compare different KL coefficients (e.g. low vs high) and observe how behavior and metrics change.
- Draft a YAML/Markdown “pipeline spec” for a minimal RLHF/RLFT setup (logging → preferences → reward → SFT → RLFT/DPO/RLAIF → deploy) tailored to one concrete use case.

## Core Theory Touched

- KL-regularized RL objectives and trust-region intuition for RLHF/RLFT.
- How KL, entropy, and reward interact and why KL coefficients are critical dials in frontier RLFT.
- High-level structure of RL-for-LLMs pipelines and where each component (policy, reward model, judge, logs) fits.

## Reading Required / Suggested

- OpenAI – “Reinforcement fine-tuning | OpenAI API” (focus on the objective and KL-regularized framing, not the API details).  
- Re-skim any o-series / RLHF discussion that plots reward vs KL vs length (e.g., blog posts on o1/DeepSeek-R1) and relate each curve to today’s toy objective.


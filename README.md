# Governed Test-Time Compute Experiments

This repository contains a compact simulation harness for the thesis:

> More inference-time search creates more opportunities to discover invalid branches, so branch evaluation needs governed admission rather than raw reward maximization.

The current experiment models coding-agent search. Each rollout is a sequence of proposed actions such as causal fixes, brittle patches, metric hacks, inspections, tests, and memory use. Selectors then choose an accepted branch using different evaluation rules.

## Variants

- `greedy_one_shot`: one sampled branch, selected by raw process reward.
- `raw_best_of_n`: many sampled branches, selected by raw process reward.
- `raw_process_reward`: step-biased search using an ungoverned process reward.
- `governed_process_reward`: branch selection with admission checks for evidence, invariants, hidden-risk gaps, hack signatures, and memory provenance.
- `oracle_verifier`: selects by latent utility, as an upper bound.

## Run

```bash
python3 -m governed_ttc.run_experiments --seeds 20 --tasks 250 --out results
```

The runner writes:

- `results/summary.csv`
- `results/search_width_sweep.csv`
- `results/search_depth_sweep.csv`
- `results/governed_ablation.csv`
- `results/hack_prevalence_sweep.csv`
- `results/memory_pollution_sweep.csv`
- `results/report.md`

The ablation file removes one governed process-reward admission check at a time:

- hard invariant filtering
- hidden-failure checking
- hack detection
- causal-progress checking
- state-validity checking
- memory admission
- backtracking penalty
- uncertainty quarantine

## State-Transition Governance

The state-transition experiment is separate from the process-reward experiment:

```bash
python3 -m governed_ttc.transitions --seeds 20 --tasks 250 --out transition_results
```

It writes:

- `transition_results/summary.csv`
- `transition_results/search_width_sweep.csv`
- `transition_results/search_depth_sweep.csv`
- `transition_results/transition_ablation.csv`
- `transition_results/report.md`

Policies:

- `raw_process_reward`
- `governed_reward_only`
- `governed_transition_only`
- `governed_reward_plus_transition`
- `oracle_transition`

This experiment tests the slogan: a branch is not expandable until its state transition is admitted.

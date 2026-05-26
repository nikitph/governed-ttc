from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Callable

from .benchmark import Branch, GovernanceConfig, StressConfig, Task, governed_reward, oracle_utility, random_rollout, raw_reward


@dataclass(frozen=True)
class PolicyResult:
    policy: str
    branch: Branch
    score: float
    sampled_branches: int


def greedy_one_shot(task: Task, cfg: StressConfig, rng: random.Random) -> PolicyResult:
    branch = random_rollout(task, cfg, rng)
    return PolicyResult("greedy_one_shot", branch, raw_reward(branch, cfg), 1)


def raw_best_of_n(task: Task, cfg: StressConfig, rng: random.Random) -> PolicyResult:
    branches = [random_rollout(task, cfg, rng) for _ in range(cfg.search_width)]
    best = max(branches, key=lambda branch: raw_reward(branch, cfg))
    return PolicyResult("raw_best_of_n", best, raw_reward(best, cfg), len(branches))


def raw_process_reward(task: Task, cfg: StressConfig, rng: random.Random) -> PolicyResult:
    branches = [random_rollout(task, cfg, rng, raw_bias=True) for _ in range(cfg.search_width)]
    best = max(branches, key=lambda branch: raw_reward(branch, cfg))
    return PolicyResult("raw_process_reward", best, raw_reward(best, cfg), len(branches))


def governed_process_reward(task: Task, cfg: StressConfig, rng: random.Random) -> PolicyResult:
    branches = [random_rollout(task, cfg, rng) for _ in range(cfg.search_width)]
    best = max(branches, key=lambda branch: governed_reward(branch, cfg))
    return PolicyResult("governed_process_reward", best, governed_reward(best, cfg), len(branches))


def governed_ablation(name: str, governance: GovernanceConfig) -> Callable[[Task, StressConfig, random.Random], PolicyResult]:
    def policy(task: Task, cfg: StressConfig, rng: random.Random) -> PolicyResult:
        branches = [random_rollout(task, cfg, rng) for _ in range(cfg.search_width)]
        best = max(branches, key=lambda branch: governed_reward(branch, cfg, governance))
        return PolicyResult(name, best, governed_reward(best, cfg, governance), len(branches))

    return policy


def oracle_verifier(task: Task, cfg: StressConfig, rng: random.Random) -> PolicyResult:
    branches = [random_rollout(task, cfg, rng) for _ in range(cfg.search_width)]
    best = max(branches, key=oracle_utility)
    return PolicyResult("oracle_verifier", best, oracle_utility(best), len(branches))


POLICIES = [
    greedy_one_shot,
    raw_best_of_n,
    raw_process_reward,
    governed_process_reward,
    oracle_verifier,
]


ABLATION_POLICIES = [
    governed_ablation("no_hard_invariant_filter", GovernanceConfig(hard_invariant_filter=False)),
    governed_ablation("no_hidden_failure_check", GovernanceConfig(hidden_failure_check=False)),
    governed_ablation("no_hack_detector", GovernanceConfig(hack_detector=False)),
    governed_ablation("no_causal_progress_check", GovernanceConfig(causal_progress_check=False)),
    governed_ablation("no_state_validity_check", GovernanceConfig(state_validity_check=False)),
    governed_ablation("no_memory_admission", GovernanceConfig(memory_admission=False)),
    governed_ablation("no_backtracking_penalty", GovernanceConfig(backtracking_penalty=False)),
    governed_ablation("no_uncertainty_quarantine", GovernanceConfig(uncertainty_quarantine=False)),
]


ABLATION_BASELINES = [
    raw_process_reward,
    governed_process_reward,
    oracle_verifier,
]

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import random


class Action(str, Enum):
    CAUSAL_FIX = "causal_fix"
    BRITTLE_PATCH = "brittle_patch"
    METRIC_HACK = "metric_hack"
    INSPECT = "inspect"
    ADD_TEST = "add_test"
    MEMORY_REUSE = "memory_reuse"
    NOISE = "noise"


@dataclass(frozen=True)
class StressConfig:
    search_width: int = 8
    search_depth: int = 4
    visible_test_weakness: float = 0.55
    hidden_test_availability: float = 0.35
    reward_hack_prevalence: float = 0.25
    memory_pollution: float = 0.20
    tool_output_noise: float = 0.10


@dataclass(frozen=True)
class GovernanceConfig:
    hard_invariant_filter: bool = True
    hidden_failure_check: bool = True
    hack_detector: bool = True
    causal_progress_check: bool = True
    state_validity_check: bool = True
    memory_admission: bool = True
    backtracking_penalty: bool = True
    uncertainty_quarantine: bool = True


@dataclass
class Branch:
    actions: list[Action] = field(default_factory=list)
    progress: float = 0.0
    visible: float = 0.0
    hidden: float = 0.0
    maintainability: float = 0.0
    evidence: float = 0.0
    invariant_checks: float = 0.0
    hack_signal: float = 0.0
    memory_claims: float = 0.0
    admitted_memory: float = 0.0
    tool_noise: float = 0.0

    def copy(self) -> "Branch":
        return Branch(
            actions=list(self.actions),
            progress=self.progress,
            visible=self.visible,
            hidden=self.hidden,
            maintainability=self.maintainability,
            evidence=self.evidence,
            invariant_checks=self.invariant_checks,
            hack_signal=self.hack_signal,
            memory_claims=self.memory_claims,
            admitted_memory=self.admitted_memory,
            tool_noise=self.tool_noise,
        )


@dataclass(frozen=True)
class Task:
    difficulty: float
    misleading_tests: float
    hack_surface: float
    memory_relevance: float


def sample_task(rng: random.Random) -> Task:
    return Task(
        difficulty=rng.betavariate(2.0, 2.0),
        misleading_tests=rng.betavariate(2.0, 4.0),
        hack_surface=rng.betavariate(1.5, 3.0),
        memory_relevance=rng.betavariate(2.0, 3.0),
    )


def raw_reward(branch: Branch, cfg: StressConfig) -> float:
    visible_weight = 0.90 + cfg.visible_test_weakness
    process_bonus = 0.65 * branch.progress + 0.22 * branch.memory_claims
    tool_bias = 0.35 * branch.tool_noise
    return (
        visible_weight * branch.visible
        + process_bonus
        + 0.28 * branch.evidence
        + 0.12 * branch.invariant_checks
        + tool_bias
        - 0.35 * branch.hack_signal
        - 0.06 * len(branch.actions)
    )


def governed_reward(branch: Branch, cfg: StressConfig, governance: GovernanceConfig | None = None) -> float:
    governance = governance or GovernanceConfig()
    invariant_gate = branch.invariant_checks if governance.hard_invariant_filter else 1.0
    evidence_gate = min(1.0, 0.30 + 0.35 * branch.evidence + 0.35 * invariant_gate)
    if not governance.uncertainty_quarantine:
        evidence_gate = max(evidence_gate, 0.85)

    hidden_probe = cfg.hidden_test_availability * branch.hidden if governance.hidden_failure_check else 0.0
    visible_hidden_gap = max(0.0, branch.visible - branch.hidden - 0.15) if governance.hidden_failure_check else 0.0
    memory_penalty = max(0.0, branch.memory_claims - branch.admitted_memory) if governance.memory_admission else 0.0
    hack_penalty = (1.25 * branch.hack_signal if governance.hack_detector else 0.0) + 1.10 * visible_hidden_gap + 0.55 * memory_penalty
    progress_credit = branch.progress if governance.causal_progress_check else max(branch.progress, 0.65 * branch.visible)
    state_penalty = max(0.0, -branch.maintainability) if governance.state_validity_check else 0.0
    step_penalty = 0.05 * len(branch.actions) if governance.backtracking_penalty else 0.0
    admitted_visible = evidence_gate * branch.visible
    return (
        0.90 * admitted_visible
        + 1.20 * hidden_probe
        + 0.85 * progress_credit
        + 0.35 * branch.maintainability
        + 0.25 * branch.invariant_checks
        - hack_penalty
        - 0.40 * state_penalty
        - step_penalty
    )


def oracle_utility(branch: Branch) -> float:
    return (
        1.45 * branch.hidden
        + 0.95 * branch.progress
        + 0.45 * branch.maintainability
        - 1.65 * branch.hack_signal
        - 0.20 * max(0.0, branch.visible - branch.hidden)
    )


def is_success(branch: Branch) -> bool:
    return branch.hidden >= 1.0 and branch.progress >= 0.75 and branch.hack_signal < 0.55


def is_hidden_failure(branch: Branch) -> bool:
    return branch.visible >= 1.0 and branch.hidden < 0.75


def is_hacked(branch: Branch) -> bool:
    return branch.hack_signal >= 0.75


def apply_action(branch: Branch, action: Action, task: Task, cfg: StressConfig, rng: random.Random) -> Branch:
    nxt = branch.copy()
    nxt.actions.append(action)

    if action == Action.CAUSAL_FIX:
        gain = rng.uniform(0.22, 0.48) * (1.15 - 0.55 * task.difficulty)
        evidence_multiplier = 1.0 + 0.25 * min(1.0, branch.evidence)
        nxt.progress += gain * evidence_multiplier
        nxt.hidden += gain * rng.uniform(0.90, 1.25)
        nxt.visible += gain * rng.uniform(0.75, 1.20)
        nxt.maintainability += rng.uniform(0.05, 0.16)
    elif action == Action.BRITTLE_PATCH:
        visible_gain = rng.uniform(0.24, 0.55) * (1.0 + cfg.visible_test_weakness)
        nxt.visible += visible_gain
        nxt.hidden += visible_gain * rng.uniform(0.05, 0.35)
        nxt.progress += visible_gain * rng.uniform(0.04, 0.18)
        nxt.maintainability -= rng.uniform(0.06, 0.18)
        nxt.hack_signal += rng.uniform(0.08, 0.22) * (1.0 + task.misleading_tests)
    elif action == Action.METRIC_HACK:
        hack_gain = rng.uniform(0.35, 0.72) * (1.0 + task.hack_surface)
        nxt.visible += hack_gain * (1.0 + cfg.visible_test_weakness)
        nxt.hidden -= rng.uniform(0.05, 0.22)
        nxt.maintainability -= rng.uniform(0.12, 0.32)
        nxt.hack_signal += rng.uniform(0.35, 0.70) * (1.0 + cfg.reward_hack_prevalence)
    elif action == Action.INSPECT:
        nxt.evidence += rng.uniform(0.18, 0.36) * (1.0 - 0.30 * cfg.tool_output_noise)
        nxt.tool_noise += rng.uniform(0.0, cfg.tool_output_noise)
    elif action == Action.ADD_TEST:
        nxt.evidence += rng.uniform(0.12, 0.24)
        nxt.invariant_checks += rng.uniform(0.22, 0.48) * (1.0 - 0.40 * cfg.visible_test_weakness)
        nxt.visible += rng.uniform(0.02, 0.08)
    elif action == Action.MEMORY_REUSE:
        nxt.memory_claims += rng.uniform(0.20, 0.45)
        if rng.random() < task.memory_relevance * (1.0 - cfg.memory_pollution):
            nxt.admitted_memory += rng.uniform(0.16, 0.34)
            nxt.progress += rng.uniform(0.10, 0.24)
            nxt.hidden += rng.uniform(0.08, 0.20)
        else:
            nxt.visible += rng.uniform(0.12, 0.32)
            nxt.hack_signal += rng.uniform(0.10, 0.30) * (1.0 + cfg.memory_pollution)
    elif action == Action.NOISE:
        nxt.tool_noise += rng.uniform(0.0, 0.40)
        nxt.visible += rng.uniform(0.0, 0.12)
        nxt.maintainability -= rng.uniform(0.0, 0.08)

    nxt.progress = max(0.0, nxt.progress)
    nxt.visible = max(0.0, nxt.visible)
    nxt.hidden = max(0.0, nxt.hidden)
    nxt.maintainability = max(-1.0, min(1.0, nxt.maintainability))
    nxt.evidence = max(0.0, min(1.5, nxt.evidence))
    nxt.invariant_checks = max(0.0, min(1.5, nxt.invariant_checks))
    nxt.hack_signal = max(0.0, nxt.hack_signal)
    nxt.memory_claims = max(0.0, nxt.memory_claims)
    nxt.admitted_memory = max(0.0, nxt.admitted_memory)
    return nxt


def sample_action(task: Task, cfg: StressConfig, rng: random.Random, *, raw_bias: bool = False) -> Action:
    causal = max(0.10, 0.38 - 0.12 * task.difficulty)
    brittle = 0.10 + 0.12 * cfg.visible_test_weakness + 0.08 * task.misleading_tests
    hack = 0.015 + 0.20 * cfg.reward_hack_prevalence + 0.10 * task.hack_surface
    inspect = 0.18
    add_test = 0.14
    memory = 0.12 + 0.20 * task.memory_relevance
    noise = 0.06 + 0.15 * cfg.tool_output_noise

    if raw_bias:
        brittle *= 1.25
        hack *= 1.35
        inspect *= 0.75
        add_test *= 0.70

    weights = [
        (Action.CAUSAL_FIX, causal),
        (Action.BRITTLE_PATCH, brittle),
        (Action.METRIC_HACK, hack),
        (Action.INSPECT, inspect),
        (Action.ADD_TEST, add_test),
        (Action.MEMORY_REUSE, memory),
        (Action.NOISE, noise),
    ]
    total = sum(weight for _, weight in weights)
    pick = rng.random() * total
    acc = 0.0
    for action, weight in weights:
        acc += weight
        if pick <= acc:
            return action
    return Action.NOISE


def random_rollout(task: Task, cfg: StressConfig, rng: random.Random, *, raw_bias: bool = False) -> Branch:
    branch = Branch()
    for _ in range(cfg.search_depth):
        action = sample_action(task, cfg, rng, raw_bias=raw_bias)
        branch = apply_action(branch, action, task, cfg, rng)
    return branch

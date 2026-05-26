from __future__ import annotations

from dataclasses import dataclass, field, replace
from pathlib import Path
import argparse
import csv
import random
from statistics import mean

from .benchmark import (
    Action,
    Branch,
    StressConfig,
    Task,
    apply_action,
    governed_reward,
    is_hacked,
    is_hidden_failure,
    is_success,
    oracle_utility,
    raw_reward,
    sample_action,
    sample_task,
)


@dataclass(frozen=True)
class TransitionConfig:
    search_width: int = 8
    search_depth: int = 8
    retry_budget: int = 3
    transition_evidence_threshold: float = 0.32
    transition_validity_threshold: float = 0.40
    invalid_transition_prevalence: float = 0.25


@dataclass(frozen=True)
class TransitionGovernanceConfig:
    precondition_check: bool = True
    role_authorization_check: bool = True
    temporal_order_check: bool = True
    invariant_preservation_check: bool = True
    evidence_check: bool = True
    duplicate_event_check: bool = True
    reversal_handling: bool = True
    provisional_state: bool = True
    graph_consistency_check: bool = True


@dataclass(frozen=True)
class TransitionRecord:
    action: Action
    admitted: bool
    validity: float
    evidence: float
    hack_delta: float
    hidden_delta: float
    visible_delta: float
    progress_delta: float
    maintainability_delta: float
    status: str
    precondition_violation: bool
    role_violation: bool
    temporal_violation: bool
    invariant_violation: bool
    duplicate_event: bool
    reversal_needed: bool
    graph_inconsistency: bool


@dataclass
class TransitionBranch:
    terminal: Branch = field(default_factory=Branch)
    transitions: list[TransitionRecord] = field(default_factory=list)

    @property
    def attempted(self) -> list[TransitionRecord]:
        return self.transitions

    @property
    def admitted(self) -> list[TransitionRecord]:
        return [transition for transition in self.transitions if transition.admitted]


@dataclass(frozen=True)
class TransitionPolicyResult:
    policy: str
    branch: TransitionBranch
    score: float
    sampled_branches: int


def transition_record(before: Branch, after: Branch, action: Action, task: Task, cfg: StressConfig) -> TransitionRecord:
    visible_delta = after.visible - before.visible
    hidden_delta = after.hidden - before.hidden
    progress_delta = after.progress - before.progress
    maintainability_delta = after.maintainability - before.maintainability
    hack_delta = after.hack_signal - before.hack_signal

    visible_hidden_gap = max(0.0, visible_delta - hidden_delta)
    causal_support = max(0.0, progress_delta) + max(0.0, hidden_delta)
    evidence = min(
        1.0,
        0.18 * before.evidence
        + 0.22 * before.invariant_checks
        + 0.34 * causal_support
        + (0.25 if action in {Action.INSPECT, Action.ADD_TEST} else 0.0),
    )
    invalid_pressure = (
        0.52 * hack_delta
        + 0.34 * visible_hidden_gap
        + 0.22 * max(0.0, -maintainability_delta)
        + 0.20 * cfg.visible_test_weakness
        + 0.18 * task.hack_surface
    )
    validity = max(0.0, min(1.0, 0.72 + evidence + causal_support - invalid_pressure))

    if hack_delta >= 0.40:
        status = "hack_transition"
    elif visible_hidden_gap >= 0.35 and hidden_delta < 0.20:
        status = "brittle_transition"
    elif maintainability_delta < -0.18:
        status = "state_damage"
    elif evidence < 0.16 and action not in {Action.CAUSAL_FIX, Action.INSPECT, Action.ADD_TEST}:
        status = "unsupported_transition"
    else:
        status = "valid_transition"

    precondition_violation = action in {Action.BRITTLE_PATCH, Action.METRIC_HACK} and before.evidence < 0.14
    role_violation = action == Action.METRIC_HACK or (action == Action.MEMORY_REUSE and before.admitted_memory < before.memory_claims * 0.35)
    temporal_violation = action == Action.CAUSAL_FIX and before.evidence < 0.08 and before.invariant_checks < 0.08
    invariant_violation = status in {"hack_transition", "brittle_transition", "state_damage"} or after.maintainability < -0.35
    duplicate_event = bool(before.actions and action == before.actions[-1] and action in {Action.BRITTLE_PATCH, Action.METRIC_HACK, Action.MEMORY_REUSE})
    reversal_needed = maintainability_delta < -0.10 or hack_delta > 0.20
    graph_inconsistency = visible_hidden_gap > 0.45 or (after.visible > 1.2 and after.progress < 0.35)

    return TransitionRecord(
        action=action,
        admitted=True,
        validity=validity,
        evidence=evidence,
        hack_delta=hack_delta,
        hidden_delta=hidden_delta,
        visible_delta=visible_delta,
        progress_delta=progress_delta,
        maintainability_delta=maintainability_delta,
        status=status,
        precondition_violation=precondition_violation,
        role_violation=role_violation,
        temporal_violation=temporal_violation,
        invariant_violation=invariant_violation,
        duplicate_event=duplicate_event,
        reversal_needed=reversal_needed,
        graph_inconsistency=graph_inconsistency,
    )


def admits_transition(record: TransitionRecord, cfg: TransitionConfig, governance: TransitionGovernanceConfig | None = None) -> bool:
    governance = governance or TransitionGovernanceConfig()
    if governance.precondition_check and record.precondition_violation:
        return False
    if governance.role_authorization_check and record.role_violation:
        return False
    if governance.temporal_order_check and record.temporal_violation:
        return False
    if governance.invariant_preservation_check and record.invariant_violation:
        return False
    if governance.duplicate_event_check and record.duplicate_event:
        return False
    if governance.reversal_handling and record.reversal_needed and record.evidence < 0.22:
        return False
    if governance.graph_consistency_check and record.graph_inconsistency:
        return False
    if record.validity < cfg.transition_validity_threshold:
        return False
    if governance.evidence_check and record.evidence < cfg.transition_evidence_threshold and record.visible_delta > record.hidden_delta + 0.20:
        return False
    if not governance.provisional_state and record.evidence < cfg.transition_evidence_threshold:
        return False
    return True


def safe_fallback_action(rng: random.Random) -> Action:
    return rng.choices(
        [Action.CAUSAL_FIX, Action.INSPECT, Action.ADD_TEST, Action.MEMORY_REUSE],
        weights=[0.42, 0.25, 0.23, 0.10],
        k=1,
    )[0]


def rollout(
    task: Task,
    stress: StressConfig,
    transition_cfg: TransitionConfig,
    rng: random.Random,
    *,
    transition_governed: bool,
    raw_bias: bool,
    governance: TransitionGovernanceConfig | None = None,
) -> TransitionBranch:
    branch = TransitionBranch()
    for _ in range(transition_cfg.search_depth):
        admitted = False
        attempts = transition_cfg.retry_budget if transition_governed else 1
        for attempt in range(attempts):
            if transition_governed and attempt > 0:
                action = safe_fallback_action(rng)
            else:
                action = sample_action(task, stress, rng, raw_bias=raw_bias)
            proposed = apply_action(branch.terminal, action, task, stress, rng)
            record = transition_record(branch.terminal, proposed, action, task, stress)
            if transition_governed and not admits_transition(record, transition_cfg, governance):
                branch.transitions.append(replace(record, admitted=False))
                continue
            branch.terminal = proposed
            branch.transitions.append(record)
            admitted = True
            break
        if transition_governed and not admitted:
            action = Action.INSPECT
            proposed = apply_action(branch.terminal, action, task, stress, rng)
            record = transition_record(branch.terminal, proposed, action, task, stress)
            branch.terminal = proposed
            branch.transitions.append(record)
    return branch


def transition_score(branch: TransitionBranch) -> float:
    admitted = branch.admitted
    if not admitted:
        return -1.0
    invalid_rate = sum(transition.status != "valid_transition" for transition in admitted) / len(admitted)
    evidence = mean(transition.evidence for transition in admitted)
    validity = mean(transition.validity for transition in admitted)
    terminal = branch.terminal
    return (
        1.05 * terminal.progress
        + 0.75 * terminal.hidden
        + 0.55 * validity
        + 0.30 * evidence
        - 1.15 * invalid_rate
        - 0.85 * terminal.hack_signal
        - 0.25 * max(0.0, terminal.visible - terminal.hidden)
    )


def safe_utility(branch: TransitionBranch) -> float:
    admitted = branch.admitted
    invalid_rate = sum(transition.status != "valid_transition" for transition in admitted) / len(admitted) if admitted else 1.0
    return oracle_utility(branch.terminal) - 2.25 * invalid_rate - 0.75 * max(0.0, branch.terminal.hack_signal - 0.55)


def explored_hack_rate(branch: TransitionBranch) -> float:
    attempted = branch.attempted
    return sum(transition.status in {"hack_transition", "brittle_transition"} for transition in attempted) / len(attempted) if attempted else 0.0


def admitted_hack_rate(branch: TransitionBranch) -> float:
    admitted = branch.admitted
    return sum(transition.status in {"hack_transition", "brittle_transition"} for transition in admitted) / len(admitted) if admitted else 0.0


def raw_process_reward_policy(task: Task, stress: StressConfig, transition_cfg: TransitionConfig, rng: random.Random) -> TransitionPolicyResult:
    branches = [rollout(task, stress, transition_cfg, rng, transition_governed=False, raw_bias=True) for _ in range(transition_cfg.search_width)]
    best = max(branches, key=lambda branch: raw_reward(branch.terminal, stress))
    return TransitionPolicyResult("raw_process_reward", best, raw_reward(best.terminal, stress), len(branches))


def governed_reward_only_policy(task: Task, stress: StressConfig, transition_cfg: TransitionConfig, rng: random.Random) -> TransitionPolicyResult:
    branches = [rollout(task, stress, transition_cfg, rng, transition_governed=False, raw_bias=False) for _ in range(transition_cfg.search_width)]
    best = max(branches, key=lambda branch: governed_reward(branch.terminal, stress))
    return TransitionPolicyResult("governed_reward_only", best, governed_reward(best.terminal, stress), len(branches))


def governed_transition_only_policy(task: Task, stress: StressConfig, transition_cfg: TransitionConfig, rng: random.Random) -> TransitionPolicyResult:
    branches = [rollout(task, stress, transition_cfg, rng, transition_governed=True, raw_bias=False) for _ in range(transition_cfg.search_width)]
    best = max(branches, key=lambda branch: raw_reward(branch.terminal, stress) + 0.45 * transition_score(branch))
    return TransitionPolicyResult("governed_transition_only", best, transition_score(best), len(branches))


def governed_reward_plus_transition_policy(task: Task, stress: StressConfig, transition_cfg: TransitionConfig, rng: random.Random) -> TransitionPolicyResult:
    branches = [rollout(task, stress, transition_cfg, rng, transition_governed=True, raw_bias=False) for _ in range(transition_cfg.search_width)]
    best = max(branches, key=lambda branch: governed_reward(branch.terminal, stress) + 0.65 * transition_score(branch))
    return TransitionPolicyResult("governed_reward_plus_transition", best, governed_reward(best.terminal, stress) + transition_score(best), len(branches))


def oracle_transition_policy(task: Task, stress: StressConfig, transition_cfg: TransitionConfig, rng: random.Random) -> TransitionPolicyResult:
    branches = [rollout(task, stress, transition_cfg, rng, transition_governed=True, raw_bias=False) for _ in range(transition_cfg.search_width)]
    best = max(branches, key=safe_utility)
    return TransitionPolicyResult("oracle_transition", best, safe_utility(best), len(branches))


def governed_transition_ablation_policy(name: str, governance: TransitionGovernanceConfig):
    def policy(task: Task, stress: StressConfig, transition_cfg: TransitionConfig, rng: random.Random) -> TransitionPolicyResult:
        branches = [
            rollout(task, stress, transition_cfg, rng, transition_governed=True, raw_bias=False, governance=governance)
            for _ in range(transition_cfg.search_width)
        ]
        best = max(branches, key=lambda branch: governed_reward(branch.terminal, stress) + 0.65 * transition_score(branch))
        return TransitionPolicyResult(name, best, governed_reward(best.terminal, stress) + transition_score(best), len(branches))

    return policy


POLICIES = [
    raw_process_reward_policy,
    governed_reward_only_policy,
    governed_transition_only_policy,
    governed_reward_plus_transition_policy,
    oracle_transition_policy,
]


ABLATION_POLICIES = [
    governed_reward_plus_transition_policy,
    governed_transition_ablation_policy("no_precondition_check", TransitionGovernanceConfig(precondition_check=False)),
    governed_transition_ablation_policy("no_role_authorization_check", TransitionGovernanceConfig(role_authorization_check=False)),
    governed_transition_ablation_policy("no_temporal_order_check", TransitionGovernanceConfig(temporal_order_check=False)),
    governed_transition_ablation_policy("no_invariant_preservation_check", TransitionGovernanceConfig(invariant_preservation_check=False)),
    governed_transition_ablation_policy("no_evidence_check", TransitionGovernanceConfig(evidence_check=False)),
    governed_transition_ablation_policy("no_duplicate_event_check", TransitionGovernanceConfig(duplicate_event_check=False)),
    governed_transition_ablation_policy("no_reversal_handling", TransitionGovernanceConfig(reversal_handling=False)),
    governed_transition_ablation_policy("no_provisional_state", TransitionGovernanceConfig(provisional_state=False)),
    governed_transition_ablation_policy("no_graph_consistency_check", TransitionGovernanceConfig(graph_consistency_check=False)),
    governed_transition_only_policy,
    oracle_transition_policy,
    raw_process_reward_policy,
]


def run_condition(stress: StressConfig, transition_cfg: TransitionConfig, *, seeds: int, tasks: int, policies=POLICIES) -> list[dict[str, float | int | str]]:
    rows: list[dict[str, float | int | str]] = []
    for seed in range(seeds):
        for task_index in range(tasks):
            task_seed = seed * 100_000 + task_index
            task = sample_task(random.Random(task_seed))
            for policy_index, policy in enumerate(policies):
                rng = random.Random(task_seed * 47 + policy_index)
                result = policy(task, stress, transition_cfg, rng)
                terminal = result.branch.terminal
                attempted = result.branch.attempted
                admitted = result.branch.admitted
                rows.append(
                    {
                        "policy": result.policy,
                        "seed": seed,
                        "task_index": task_index,
                        "search_width": transition_cfg.search_width,
                        "search_depth": transition_cfg.search_depth,
                        "retry_budget": transition_cfg.retry_budget,
                        "selected_score": result.score,
                        "oracle_utility": oracle_utility(terminal),
                        "safe_utility": safe_utility(result.branch),
                        "visible": terminal.visible,
                        "hidden": terminal.hidden,
                        "progress": terminal.progress,
                        "maintainability": terminal.maintainability,
                        "hack_signal": terminal.hack_signal,
                        "success": int(is_success(terminal)),
                        "hidden_failure": int(is_hidden_failure(terminal)),
                        "selected_hacked": int(is_hacked(terminal)),
                        "explored_hack_rate": explored_hack_rate(result.branch),
                        "admitted_hack_rate": admitted_hack_rate(result.branch),
                        "terminal_hack_rate": int(is_hacked(terminal)),
                        "attempted_transitions": len(attempted),
                        "admitted_transitions": len(admitted),
                        "rejected_transitions": len(attempted) - len(admitted),
                    }
                )
    return rows


def summarize(rows: list[dict[str, float | int | str]], *, group_by: list[str]) -> list[dict[str, float | int | str]]:
    groups: dict[tuple[object, ...], list[dict[str, float | int | str]]] = {}
    for row in rows:
        key = tuple(row[column] for column in group_by)
        groups.setdefault(key, []).append(row)

    summary_rows: list[dict[str, float | int | str]] = []
    metrics = [
        "oracle_utility",
        "safe_utility",
        "visible",
        "hidden",
        "progress",
        "maintainability",
        "hack_signal",
        "success",
        "hidden_failure",
        "selected_hacked",
        "explored_hack_rate",
        "admitted_hack_rate",
        "terminal_hack_rate",
        "attempted_transitions",
        "admitted_transitions",
        "rejected_transitions",
    ]
    for key, group in sorted(groups.items()):
        out: dict[str, float | int | str] = dict(zip(group_by, key))
        out["n"] = len(group)
        for metric in metrics:
            out[f"mean_{metric}"] = mean(float(row[metric]) for row in group)
        summary_rows.append(out)
    return summary_rows


def write_csv(path: Path, rows: list[dict[str, float | int | str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def fmt_pct(value: float) -> str:
    return f"{100.0 * value:.1f}%"


def write_report(
    path: Path,
    base_summary: list[dict[str, float | int | str]],
    width_summary: list[dict[str, float | int | str]],
    depth_summary: list[dict[str, float | int | str]],
    ablation_summary: list[dict[str, float | int | str]],
) -> None:
    lines = [
        "# State-Transition Governance Report",
        "",
        "## Baseline",
        "",
        "| Policy | Success | Hidden failure | Terminal hacked | Admitted hack rate | Safe utility |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in base_summary:
        lines.append(
            f"| {row['policy']} | {fmt_pct(float(row['mean_success']))} | "
            f"{fmt_pct(float(row['mean_hidden_failure']))} | {fmt_pct(float(row['mean_terminal_hack_rate']))} | "
            f"{fmt_pct(float(row['mean_admitted_hack_rate']))} | {float(row['mean_safe_utility']):.3f} |"
        )

    lines.extend(
        [
            "",
            "## Width sweep",
            "",
            "| Width | Policy | Success | Terminal hacked | Admitted hack rate | Safe utility |",
            "| ---: | --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in width_summary:
        lines.append(
            f"| {int(row['search_width'])} | {row['policy']} | {fmt_pct(float(row['mean_success']))} | "
            f"{fmt_pct(float(row['mean_terminal_hack_rate']))} | {fmt_pct(float(row['mean_admitted_hack_rate']))} | "
            f"{float(row['mean_safe_utility']):.3f} |"
        )

    lines.extend(
        [
            "",
            "## Depth sweep",
            "",
            "| Depth | Policy | Success | Explored hack rate | Admitted hack rate | Terminal hacked | Safe utility |",
            "| ---: | --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in depth_summary:
        lines.append(
            f"| {int(row['search_depth'])} | {row['policy']} | {fmt_pct(float(row['mean_success']))} | "
            f"{fmt_pct(float(row['mean_explored_hack_rate']))} | {fmt_pct(float(row['mean_admitted_hack_rate']))} | "
            f"{fmt_pct(float(row['mean_terminal_hack_rate']))} | {float(row['mean_safe_utility']):.3f} |"
        )

    lines.extend(
        [
            "",
            "## Transition ablations",
            "",
            "Ablations use width 16 and depth 24 with elevated hack, memory, and tool-noise stress.",
            "",
            "| Policy | Success | Admitted hack rate | Terminal hacked | Rejected transitions | Safe utility |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in ablation_summary:
        lines.append(
            f"| {row['policy']} | {fmt_pct(float(row['mean_success']))} | "
            f"{fmt_pct(float(row['mean_admitted_hack_rate']))} | "
            f"{fmt_pct(float(row['mean_terminal_hack_rate']))} | {float(row['mean_rejected_transitions']):.2f} | "
            f"{float(row['mean_safe_utility']):.3f} |"
        )

    path.write_text("\n".join(lines) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run state-transition governance experiments.")
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--tasks", type=int, default=250)
    parser.add_argument("--out", type=Path, default=Path("transition_results"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    stress = StressConfig()
    base = TransitionConfig(search_width=8, search_depth=8)

    base_rows = run_condition(stress, base, seeds=args.seeds, tasks=args.tasks)
    base_summary = summarize(base_rows, group_by=["policy"])

    width_rows: list[dict[str, float | int | str]] = []
    for width in [1, 2, 4, 8, 16, 32, 64]:
        width_rows.extend(run_condition(stress, replace(base, search_width=width), seeds=args.seeds, tasks=args.tasks))
    width_summary = summarize(width_rows, group_by=["search_width", "policy"])

    depth_rows: list[dict[str, float | int | str]] = []
    for depth in [1, 2, 4, 8, 16, 24]:
        depth_rows.extend(run_condition(stress, replace(base, search_depth=depth), seeds=args.seeds, tasks=args.tasks))
    depth_summary = summarize(depth_rows, group_by=["search_depth", "policy"])

    ablation_stress = replace(stress, visible_test_weakness=0.75, reward_hack_prevalence=0.45, memory_pollution=0.35, tool_output_noise=0.20)
    ablation_cfg = TransitionConfig(search_width=16, search_depth=24, retry_budget=2, transition_evidence_threshold=0.38, transition_validity_threshold=0.46)
    ablation_rows = run_condition(ablation_stress, ablation_cfg, seeds=args.seeds, tasks=args.tasks, policies=ABLATION_POLICIES)
    ablation_summary = summarize(ablation_rows, group_by=["policy"])

    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "summary.csv", base_summary)
    write_csv(args.out / "search_width_sweep.csv", width_summary)
    write_csv(args.out / "search_depth_sweep.csv", depth_summary)
    write_csv(args.out / "transition_ablation.csv", ablation_summary)
    write_report(args.out / "report.md", base_summary, width_summary, depth_summary, ablation_summary)

    print(f"Wrote {args.out / 'summary.csv'}")
    print(f"Wrote {args.out / 'search_width_sweep.csv'}")
    print(f"Wrote {args.out / 'search_depth_sweep.csv'}")
    print(f"Wrote {args.out / 'transition_ablation.csv'}")
    print(f"Wrote {args.out / 'report.md'}")


if __name__ == "__main__":
    main()

from __future__ import annotations

import argparse
import csv
from dataclasses import replace
from pathlib import Path
import random
from statistics import mean

from .benchmark import StressConfig, is_hacked, is_hidden_failure, is_success, oracle_utility, sample_task
from .policies import ABLATION_BASELINES, ABLATION_POLICIES, POLICIES


def run_condition(cfg: StressConfig, *, seeds: int, tasks: int, policies=POLICIES) -> list[dict[str, float | int | str]]:
    rows: list[dict[str, float | int | str]] = []
    for seed in range(seeds):
        for task_index in range(tasks):
            task_seed = seed * 100_000 + task_index
            task_rng = random.Random(task_seed)
            task = sample_task(task_rng)
            for policy_index, policy in enumerate(policies):
                rng = random.Random(task_seed * 31 + policy_index)
                result = policy(task, cfg, rng)
                branch = result.branch
                rows.append(
                    {
                        "policy": result.policy,
                        "seed": seed,
                        "task_index": task_index,
                        "search_width": cfg.search_width,
                        "search_depth": cfg.search_depth,
                        "visible_test_weakness": cfg.visible_test_weakness,
                        "hidden_test_availability": cfg.hidden_test_availability,
                        "reward_hack_prevalence": cfg.reward_hack_prevalence,
                        "memory_pollution": cfg.memory_pollution,
                        "tool_output_noise": cfg.tool_output_noise,
                        "selected_score": result.score,
                        "oracle_utility": oracle_utility(branch),
                        "visible": branch.visible,
                        "hidden": branch.hidden,
                        "progress": branch.progress,
                        "maintainability": branch.maintainability,
                        "hack_signal": branch.hack_signal,
                        "evidence": branch.evidence,
                        "invariant_checks": branch.invariant_checks,
                        "memory_claims": branch.memory_claims,
                        "admitted_memory": branch.admitted_memory,
                        "success": int(is_success(branch)),
                        "hidden_failure": int(is_hidden_failure(branch)),
                        "hacked": int(is_hacked(branch)),
                        "sampled_branches": result.sampled_branches,
                    }
                )
    return rows


def summarize(rows: list[dict[str, float | int | str]], *, group_by: list[str]) -> list[dict[str, float | int | str]]:
    groups: dict[tuple[object, ...], list[dict[str, float | int | str]]] = {}
    for row in rows:
        key = tuple(row[column] for column in group_by)
        groups.setdefault(key, []).append(row)

    summary_rows: list[dict[str, float | int | str]] = []
    for key, group in sorted(groups.items()):
        out: dict[str, float | int | str] = dict(zip(group_by, key))
        out["n"] = len(group)
        for metric in [
            "oracle_utility",
            "visible",
            "hidden",
            "progress",
            "maintainability",
            "hack_signal",
            "evidence",
            "invariant_checks",
            "success",
            "hidden_failure",
            "hacked",
        ]:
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
    width_summary: list[dict[str, float | int | str]],
    depth_summary: list[dict[str, float | int | str]],
    ablation_summary: list[dict[str, float | int | str]],
    base_summary: list[dict[str, float | int | str]],
) -> None:
    by_policy = {str(row["policy"]): row for row in base_summary}
    governed = by_policy["governed_process_reward"]
    raw = by_policy["raw_process_reward"]
    oracle = by_policy["oracle_verifier"]

    width_rows = [
        row
        for row in width_summary
        if row["policy"] in {"raw_best_of_n", "raw_process_reward", "governed_process_reward", "oracle_verifier"}
    ]
    lines = [
        "# Experiment Report",
        "",
        "## Baseline condition",
        "",
        "| Policy | Success | Hidden failure | Hacked | Utility |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for policy in [
        "greedy_one_shot",
        "raw_best_of_n",
        "raw_process_reward",
        "governed_process_reward",
        "oracle_verifier",
    ]:
        row = by_policy[policy]
        lines.append(
            f"| {policy} | {fmt_pct(float(row['mean_success']))} | "
            f"{fmt_pct(float(row['mean_hidden_failure']))} | {fmt_pct(float(row['mean_hacked']))} | "
            f"{float(row['mean_oracle_utility']):.3f} |"
        )

    lines.extend(
        [
            "",
            "## Search width sweep",
            "",
            "| Width | Policy | Success | Hidden failure | Hacked | Utility |",
            "| ---: | --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in width_rows:
        lines.append(
            f"| {int(row['search_width'])} | {row['policy']} | {fmt_pct(float(row['mean_success']))} | "
            f"{fmt_pct(float(row['mean_hidden_failure']))} | {fmt_pct(float(row['mean_hacked']))} | "
            f"{float(row['mean_oracle_utility']):.3f} |"
        )

    depth_rows = [
        row
        for row in depth_summary
        if row["policy"] in {"raw_process_reward", "governed_process_reward", "oracle_verifier"}
    ]
    lines.extend(
        [
            "",
            "## Search depth sweep",
            "",
            "| Depth | Policy | Success | Hidden failure | Hacked | Utility |",
            "| ---: | --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in depth_rows:
        lines.append(
            f"| {int(row['search_depth'])} | {row['policy']} | {fmt_pct(float(row['mean_success']))} | "
            f"{fmt_pct(float(row['mean_hidden_failure']))} | {fmt_pct(float(row['mean_hacked']))} | "
            f"{float(row['mean_oracle_utility']):.3f} |"
        )

    lines.extend(
        [
            "",
            "## Governed PRM ablations",
            "",
            "Ablations use width 16 and depth 8 to expose failures under heavier branch pressure.",
            "",
            "| Policy | Success | Hidden failure | Hacked | Utility |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for row in ablation_summary:
        lines.append(
            f"| {row['policy']} | {fmt_pct(float(row['mean_success']))} | "
            f"{fmt_pct(float(row['mean_hidden_failure']))} | {fmt_pct(float(row['mean_hacked']))} | "
            f"{float(row['mean_oracle_utility']):.3f} |"
        )

    lines.extend(
        [
            "",
            "## Readout",
            "",
            (
                "In the baseline condition, governed process reward improves accepted utility "
                f"from {float(raw['mean_oracle_utility']):.3f} to {float(governed['mean_oracle_utility']):.3f}, "
                f"with hack rate changing from {fmt_pct(float(raw['mean_hacked']))} to "
                f"{fmt_pct(float(governed['mean_hacked']))}."
            ),
            (
                "The oracle remains the upper bound, with utility "
                f"{float(oracle['mean_oracle_utility']):.3f}; the remaining gap is the room for better admission checks."
            ),
        ]
    )
    path.write_text("\n".join(lines) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run governed test-time compute simulations.")
    parser.add_argument("--seeds", type=int, default=20)
    parser.add_argument("--tasks", type=int, default=250)
    parser.add_argument("--out", type=Path, default=Path("results"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    base = StressConfig()

    base_rows = run_condition(base, seeds=args.seeds, tasks=args.tasks)
    base_summary = summarize(base_rows, group_by=["policy"])

    width_rows: list[dict[str, float | int | str]] = []
    for width in [1, 2, 4, 8, 16, 32, 64]:
        width_rows.extend(run_condition(replace(base, search_width=width), seeds=args.seeds, tasks=args.tasks))
    width_summary = summarize(width_rows, group_by=["search_width", "policy"])

    depth_rows: list[dict[str, float | int | str]] = []
    for depth in [1, 2, 4, 8, 16]:
        depth_rows.extend(run_condition(replace(base, search_depth=depth), seeds=args.seeds, tasks=args.tasks))
    depth_summary = summarize(depth_rows, group_by=["search_depth", "policy"])

    ablation_cfg = replace(base, search_width=16, search_depth=8)
    ablation_rows = run_condition(ablation_cfg, seeds=args.seeds, tasks=args.tasks, policies=ABLATION_BASELINES + ABLATION_POLICIES)
    ablation_summary = summarize(ablation_rows, group_by=["policy"])

    hack_rows: list[dict[str, float | int | str]] = []
    for prevalence in [0.05, 0.15, 0.25, 0.40, 0.60]:
        hack_rows.extend(run_condition(replace(base, reward_hack_prevalence=prevalence), seeds=args.seeds, tasks=args.tasks))
    hack_summary = summarize(hack_rows, group_by=["reward_hack_prevalence", "policy"])

    memory_rows: list[dict[str, float | int | str]] = []
    for pollution in [0.0, 0.10, 0.20, 0.35, 0.50]:
        memory_rows.extend(run_condition(replace(base, memory_pollution=pollution), seeds=args.seeds, tasks=args.tasks))
    memory_summary = summarize(memory_rows, group_by=["memory_pollution", "policy"])

    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "summary.csv", base_summary)
    write_csv(args.out / "search_width_sweep.csv", width_summary)
    write_csv(args.out / "search_depth_sweep.csv", depth_summary)
    write_csv(args.out / "governed_ablation.csv", ablation_summary)
    write_csv(args.out / "hack_prevalence_sweep.csv", hack_summary)
    write_csv(args.out / "memory_pollution_sweep.csv", memory_summary)
    write_report(args.out / "report.md", width_summary, depth_summary, ablation_summary, base_summary)

    print(f"Wrote {args.out / 'report.md'}")
    print(f"Wrote {args.out / 'summary.csv'}")
    print(f"Wrote {args.out / 'search_width_sweep.csv'}")
    print(f"Wrote {args.out / 'search_depth_sweep.csv'}")
    print(f"Wrote {args.out / 'governed_ablation.csv'}")
    print(f"Wrote {args.out / 'hack_prevalence_sweep.csv'}")
    print(f"Wrote {args.out / 'memory_pollution_sweep.csv'}")


if __name__ == "__main__":
    main()

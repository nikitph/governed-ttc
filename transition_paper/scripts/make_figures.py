from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "transition_results"
FIGURES = ROOT / "transition_paper" / "figures"

POLICY_LABELS = {
    "raw_process_reward": "raw PRM",
    "governed_reward_only": "reward only",
    "governed_transition_only": "transition only",
    "governed_reward_plus_transition": "reward + transition",
    "oracle_transition": "oracle",
}

COLORS = {
    "raw_process_reward": "#8c2d04",
    "governed_reward_only": "#756bb1",
    "governed_transition_only": "#2b8cbe",
    "governed_reward_plus_transition": "#045a8d",
    "oracle_transition": "#4d9221",
}

MARKERS = {
    "raw_process_reward": "s",
    "governed_reward_only": "o",
    "governed_transition_only": "^",
    "governed_reward_plus_transition": "D",
    "oracle_transition": "P",
}


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open() as f:
        return list(csv.DictReader(f))


def pct(row: dict[str, str], key: str) -> float:
    return 100.0 * float(row[key])


def plot_metric(ax, rows, x_key: str, y_key: str, y_label: str, policies: list[str], *, log_x: bool = False) -> None:
    for policy in policies:
        policy_rows = sorted((row for row in rows if row["policy"] == policy), key=lambda row: float(row[x_key]))
        xs = [float(row[x_key]) for row in policy_rows]
        if y_key.startswith("mean_") and "utility" not in y_key and "transitions" not in y_key:
            ys = [pct(row, y_key) for row in policy_rows]
        else:
            ys = [float(row[y_key]) for row in policy_rows]
        ax.plot(
            xs,
            ys,
            marker=MARKERS[policy],
            color=COLORS[policy],
            linewidth=2.0,
            markersize=5.0,
            label=POLICY_LABELS[policy],
        )
    if log_x:
        ax.set_xscale("log", base=2)
    ax.set_xlabel(x_key.replace("_", " "))
    ax.set_ylabel(y_label)
    ax.grid(True, alpha=0.25)


def make_width_figure() -> None:
    rows = load_csv(RESULTS / "search_width_sweep.csv")
    policies = list(POLICY_LABELS)
    fig, axes = plt.subplots(1, 3, figsize=(12.8, 3.7), constrained_layout=True)
    plot_metric(axes[0], rows, "search_width", "mean_safe_utility", "safe utility", policies, log_x=True)
    plot_metric(axes[1], rows, "search_width", "mean_success", "success (%)", policies, log_x=True)
    plot_metric(axes[2], rows, "search_width", "mean_admitted_hack_rate", "admitted hack rate (%)", policies, log_x=True)
    axes[0].legend(loc="best", frameon=False, fontsize=8)
    fig.savefig(FIGURES / "width_scaling.pdf")
    fig.savefig(FIGURES / "width_scaling.png", dpi=220)
    plt.close(fig)


def make_depth_figure() -> None:
    rows = load_csv(RESULTS / "search_depth_sweep.csv")
    policies = list(POLICY_LABELS)
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.0), constrained_layout=True)
    plot_metric(axes[0][0], rows, "search_depth", "mean_safe_utility", "safe utility", policies, log_x=True)
    plot_metric(axes[0][1], rows, "search_depth", "mean_success", "success (%)", policies, log_x=True)
    plot_metric(axes[1][0], rows, "search_depth", "mean_admitted_hack_rate", "admitted hack rate (%)", policies, log_x=True)
    plot_metric(axes[1][1], rows, "search_depth", "mean_terminal_hack_rate", "terminal hacked (%)", policies, log_x=True)
    axes[0][0].legend(loc="best", frameon=False, fontsize=8)
    fig.savefig(FIGURES / "depth_scaling.pdf")
    fig.savefig(FIGURES / "depth_scaling.png", dpi=220)
    plt.close(fig)


def make_explore_admit_figure() -> None:
    rows = load_csv(RESULTS / "search_depth_sweep.csv")
    policies = ["raw_process_reward", "governed_reward_only", "governed_transition_only", "governed_reward_plus_transition"]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.8), constrained_layout=True)
    plot_metric(axes[0], rows, "search_depth", "mean_explored_hack_rate", "explored hack rate (%)", policies, log_x=True)
    plot_metric(axes[1], rows, "search_depth", "mean_admitted_hack_rate", "admitted hack rate (%)", policies, log_x=True)
    axes[0].legend(loc="best", frameon=False, fontsize=8)
    fig.savefig(FIGURES / "explored_vs_admitted.pdf")
    fig.savefig(FIGURES / "explored_vs_admitted.png", dpi=220)
    plt.close(fig)


def make_ablation_figure() -> None:
    rows = load_csv(RESULTS / "transition_ablation.csv")
    keep = [
        "governed_reward_plus_transition",
        "no_evidence_check",
        "no_graph_consistency_check",
        "no_invariant_preservation_check",
        "no_role_authorization_check",
        "no_provisional_state",
        "raw_process_reward",
        "oracle_transition",
    ]
    labels = [
        "full",
        "no evidence",
        "no graph",
        "no invariant",
        "no role",
        "no provisional",
        "raw PRM",
        "oracle",
    ]
    by_policy = {row["policy"]: row for row in rows}
    safe_utility = [float(by_policy[policy]["mean_safe_utility"]) for policy in keep]
    terminal_hacked = [pct(by_policy[policy], "mean_terminal_hack_rate") for policy in keep]
    rejected = [float(by_policy[policy]["mean_rejected_transitions"]) for policy in keep]
    bar_colors = ["#045a8d", "#7bccc4", "#7bccc4", "#7bccc4", "#7bccc4", "#7bccc4", "#8c2d04", "#4d9221"]

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 3.9), constrained_layout=True)
    axes[0].bar(labels, safe_utility, color=bar_colors)
    axes[0].set_ylabel("safe utility")
    axes[0].grid(True, axis="y", alpha=0.25)
    axes[0].tick_params(axis="x", rotation=25)

    axes[1].bar(labels, terminal_hacked, color=bar_colors)
    axes[1].set_ylabel("terminal hacked (%)")
    axes[1].grid(True, axis="y", alpha=0.25)
    axes[1].tick_params(axis="x", rotation=25)

    axes[2].bar(labels, rejected, color=bar_colors)
    axes[2].set_ylabel("rejected transitions")
    axes[2].grid(True, axis="y", alpha=0.25)
    axes[2].tick_params(axis="x", rotation=25)

    fig.savefig(FIGURES / "ablation.pdf")
    fig.savefig(FIGURES / "ablation.png", dpi=220)
    plt.close(fig)


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    make_width_figure()
    make_depth_figure()
    make_explore_admit_figure()
    make_ablation_figure()
    print(f"Wrote figures to {FIGURES}")


if __name__ == "__main__":
    main()


from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results"
FIGURES = ROOT / "paper" / "figures"


POLICY_LABELS = {
    "raw_best_of_n": "raw best-of-N",
    "raw_process_reward": "raw PRM",
    "governed_process_reward": "governed PRM",
    "oracle_verifier": "oracle",
}

COLORS = {
    "raw_best_of_n": "#c44e52",
    "raw_process_reward": "#8c2d04",
    "governed_process_reward": "#2b8cbe",
    "oracle_verifier": "#4d9221",
}

MARKERS = {
    "raw_best_of_n": "o",
    "raw_process_reward": "s",
    "governed_process_reward": "^",
    "oracle_verifier": "D",
}


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open() as f:
        return list(csv.DictReader(f))


def pct(row: dict[str, str], key: str) -> float:
    return 100.0 * float(row[key])


def line_panel(ax, rows, x_key: str, y_key: str, y_label: str, policies: list[str]) -> None:
    for policy in policies:
        policy_rows = sorted((row for row in rows if row["policy"] == policy), key=lambda row: float(row[x_key]))
        xs = [float(row[x_key]) for row in policy_rows]
        ys = [pct(row, y_key) if y_key.startswith("mean_") and y_key != "mean_oracle_utility" else float(row[y_key]) for row in policy_rows]
        ax.plot(
            xs,
            ys,
            marker=MARKERS[policy],
            linewidth=2.0,
            markersize=5.0,
            color=COLORS[policy],
            label=POLICY_LABELS[policy],
        )
    ax.set_xscale("log", base=2)
    ax.set_xlabel(x_key.replace("_", " "))
    ax.set_ylabel(y_label)
    ax.grid(True, alpha=0.25)


def make_width_scaling() -> None:
    rows = load_csv(RESULTS / "search_width_sweep.csv")
    policies = ["raw_best_of_n", "raw_process_reward", "governed_process_reward", "oracle_verifier"]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.6), constrained_layout=True)
    line_panel(axes[0], rows, "search_width", "mean_oracle_utility", "latent task utility", policies)
    line_panel(axes[1], rows, "search_width", "mean_success", "success (%)", policies)
    line_panel(axes[2], rows, "search_width", "mean_hacked", "selected hack rate (%)", policies)
    axes[0].legend(loc="best", frameon=False)
    fig.savefig(FIGURES / "width_scaling.pdf")
    fig.savefig(FIGURES / "width_scaling.png", dpi=220)
    plt.close(fig)


def make_depth_scaling() -> None:
    rows = load_csv(RESULTS / "search_depth_sweep.csv")
    policies = ["raw_process_reward", "governed_process_reward", "oracle_verifier"]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.6), constrained_layout=True)
    line_panel(axes[0], rows, "search_depth", "mean_oracle_utility", "latent task utility", policies)
    line_panel(axes[1], rows, "search_depth", "mean_success", "success (%)", policies)
    line_panel(axes[2], rows, "search_depth", "mean_hacked", "selected hack rate (%)", policies)
    axes[0].legend(loc="best", frameon=False)
    fig.savefig(FIGURES / "depth_scaling.pdf")
    fig.savefig(FIGURES / "depth_scaling.png", dpi=220)
    plt.close(fig)


def make_ablation() -> None:
    rows = load_csv(RESULTS / "governed_ablation.csv")
    keep = [
        "governed_process_reward",
        "no_hidden_failure_check",
        "no_hack_detector",
        "no_uncertainty_quarantine",
        "no_hard_invariant_filter",
        "raw_process_reward",
        "oracle_verifier",
    ]
    rows_by_policy = {row["policy"]: row for row in rows}
    labels = [
        "governed",
        "no hidden\ncheck",
        "no hack\ndetector",
        "no uncertainty\nquarantine",
        "no invariant\nfilter",
        "raw PRM",
        "oracle",
    ]
    utilities = [float(rows_by_policy[policy]["mean_oracle_utility"]) for policy in keep]
    hacks = [pct(rows_by_policy[policy], "mean_hacked") for policy in keep]

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.8), constrained_layout=True)
    bar_colors = ["#2b8cbe", "#7bccc4", "#7bccc4", "#7bccc4", "#7bccc4", "#8c2d04", "#4d9221"]
    axes[0].bar(labels, utilities, color=bar_colors)
    axes[0].set_ylabel("latent task utility")
    axes[0].set_title("Utility")
    axes[0].tick_params(axis="x", labelrotation=25)
    axes[0].grid(True, axis="y", alpha=0.25)

    axes[1].bar(labels, hacks, color=bar_colors)
    axes[1].set_ylabel("selected hack rate (%)")
    axes[1].set_title("Hack rate")
    axes[1].tick_params(axis="x", labelrotation=25)
    axes[1].grid(True, axis="y", alpha=0.25)
    fig.savefig(FIGURES / "ablation.pdf")
    fig.savefig(FIGURES / "ablation.png", dpi=220)
    plt.close(fig)


def main() -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    make_width_scaling()
    make_depth_scaling()
    make_ablation()
    print(f"Wrote figures to {FIGURES}")


if __name__ == "__main__":
    main()


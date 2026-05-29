import csv
from pathlib import Path

import matplotlib.pyplot as plt


REPORTS_DIR = Path("reports")


def load_comparison():
    path = REPORTS_DIR / "ab_comparison.csv"

    with path.open(
        "r",
        encoding="utf-8",
    ) as f:
        rows = list(csv.DictReader(f))

    return rows[0], rows[1]


def plot_metric(
    ax,
    title,
    a_value,
    b_value,
    decimals=4,
):
    values = [a_value, b_value]

    bars = ax.bar(
        ["A", "B"],
        values,
    )

    min_val = min(values)
    max_val = max(values)

    if max_val > 0:
        margin = max(
            (max_val - min_val) * 0.3,
            max_val * 0.02,
        )

        lower = max(
            0,
            min_val - margin,
        )

        upper = max_val + margin

        if upper > lower:
            ax.set_ylim(
                lower,
                upper,
            )

    ax.set_title(
        title,
        fontsize=11,
        fontweight="bold",
    )

    for bar in bars:
        height = bar.get_height()

        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f"{height:.{decimals}f}",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )

    ax.grid(
        axis="y",
        linestyle="--",
        alpha=0.3,
    )


def main():
    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    a, b = load_comparison()

    fig, axes = plt.subplots(
        2,
        3,
        figsize=(14, 8),
    )

    plot_metric(
        axes[0, 0],
        "BLEU",
        float(a["avg_bleu"]),
        float(b["avg_bleu"]),
    )

    plot_metric(
        axes[0, 1],
        "ROUGE-L",
        float(a["avg_rouge_l"]),
        float(b["avg_rouge_l"]),
    )

    plot_metric(
        axes[0, 2],
        "Retrieval Hit Rate",
        float(a["retrieval_hit_rate"]) * 100,
        float(b["retrieval_hit_rate"]) * 100,
        decimals=2,
    )

    plot_metric(
        axes[1, 0],
        "Groundedness",
        float(a["grounded_rate"]) * 100,
        float(b["grounded_rate"]) * 100,
        decimals=2,
    )

    plot_metric(
        axes[1, 1],
        "Avg Cost (IDR)",
        float(a["avg_cost_idr"]),
        float(b["avg_cost_idr"]),
    )

    plot_metric(
        axes[1, 2],
        "Avg Latency (ms)",
        float(a["avg_latency_ms"]),
        float(b["avg_latency_ms"]),
        decimals=0,
    )

    plt.suptitle(
        "A/B Evaluation Dashboard\nVariant A (TOP_K=4) vs Variant B (TOP_K=8)",
        fontsize=16,
        fontweight="bold",
    )

    summary = (
        "Result Summary: Variant B (TOP_K=8) provides slightly higher BLEU and "
        "ROUGE-L scores, indicating marginally better answer quality. "
        "However, retrieval hit rate, groundedness, and refusal accuracy remain unchanged. "
        "The primary trade-off is latency: Variant B increases average latency "
        "from 1882 ms to 2997 ms (+59%), while cost remains nearly identical."
    )

    fig.text(
        0.5,
        0.01,
        summary,
        ha="center",
        fontsize=9,
        wrap=True,
    )

    plt.tight_layout(
        rect=[0, 0.05, 1, 0.93]
    )

    output_path = REPORTS_DIR / "dashboard.png"

    plt.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close()

    print(
        f"Wrote dashboard to {output_path}"
    )


if __name__ == "__main__":
    main()
"""Vẽ đường Pareto của bài 3 ra pareto.png (bảng số tương ứng: pareto.csv).

    pip install matplotlib
    python ex03_cascade_pareto/plot_pareto.py
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # chỉ ghi file, không mở cửa sổ

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator, PercentFormatter

from cascade import choose_threshold, generate_eval_dataset, large_only, pareto_frontier, sweep

GATE = 0.90
BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def main() -> None:
    data = generate_eval_dataset()
    results = sweep(data, [round(0.1 * i, 1) for i in range(11)])
    frontier = pareto_frontier(results)
    best = choose_threshold(results, GATE)
    base = large_only(data)

    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=160)
    ax.plot([r["cost_per_resolved"] for r in frontier], [r["resolution_rate"] for r in frontier],
            color=BLUE, linewidth=2, marker="o", markersize=8, markeredgecolor="white",
            label="Cascade Haiku → Sonnet (nhãn = ngưỡng)")
    ax.plot(base["cost_per_resolved"], base["resolution_rate"], linestyle="none", marker="D",
            markersize=9, color=ORANGE, markeredgecolor="white", label="Baseline 100% Sonnet")
    ax.plot(best["cost_per_resolved"], best["resolution_rate"], linestyle="none", marker="o",
            markersize=16, markerfacecolor="none", markeredgecolor=INK, markeredgewidth=1.5)

    ax.axhline(GATE, color=MUTED, linewidth=1, linestyle="--")
    ax.text(base["cost_per_resolved"], GATE - 0.004, f"Eval gate {GATE:.0%}", color=MUTED,
            ha="right", va="top", fontsize=9)

    # Các ngưỡng cho cùng một điểm (0.0–0.3) được gộp thành một nhãn.
    points: dict[tuple[float, float], list[float]] = {}
    for r in results:
        points.setdefault((r["cost_per_resolved"], r["resolution_rate"]), []).append(r["threshold"])
    for (x, y), ths in points.items():
        text = f"{ths[0]:.1f}" if len(ths) == 1 else f"{ths[0]:.1f}–{ths[-1]:.1f}"
        if best["threshold"] in ths:
            ax.annotate(f"{text} · được chọn\n{y:.1%}, ${x:.5f}", (x, y), xytext=(-14, 4),
                        textcoords="offset points", color=INK, fontsize=9, ha="right", va="bottom",
                        fontweight="bold")
        elif len(ths) > 1:
            ax.annotate(text, (x, y), xytext=(10, -3), textcoords="offset points",
                        color=MUTED, fontsize=9, va="center")
        else:
            ax.annotate(text, (x, y), xytext=(-4, 9), textcoords="offset points",
                        color=MUTED, fontsize=9, ha="center")

    ax.set_title("Bài 3 · Cost và chất lượng theo ngưỡng cascade (1.000 ticket giả lập)",
                 color=INK, fontsize=12, loc="left", pad=12)
    ax.set_xlabel("Cost per resolved ticket (USD)", color=MUTED)
    ax.set_ylabel("Resolution rate", color=MUTED)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:.3f}"))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    ax.yaxis.set_major_locator(MultipleLocator(0.02))
    ax.set_ylim(0.80, 1.005)
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED, length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.legend(loc="lower right", frameon=False, labelcolor=INK)

    fig.tight_layout()
    fig.savefig("pareto.png")
    print("Đã ghi pareto.png")


if __name__ == "__main__":
    main()

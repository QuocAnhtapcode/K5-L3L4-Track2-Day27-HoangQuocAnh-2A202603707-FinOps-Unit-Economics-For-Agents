"""Số liệu bổ sung cho các câu hỏi của bài 3 trong ANSWERS.md.

    python ex03_cascade_pareto/analysis.py
"""

from __future__ import annotations

from cascade import choose_threshold, evaluate_cascade, generate_eval_dataset, large_only, sweep

GATE = 0.90

data = generate_eval_dataset()
grid = [round(0.1 * i, 1) for i in range(11)]

for human in (0.0, 1.5):
    base = large_only(data, human)
    results = sweep(data, grid, human)
    best = choose_threshold(results, GATE)
    change = best["cost_per_resolved"] / base["cost_per_resolved"] - 1
    print(f"human_cost_usd={human}")
    print(f"  100% Sonnet     : ${base['cost_per_resolved']:.5f}/resolved, {base['resolution_rate']:.1%}")
    print(f"  Ngưỡng được chọn: {best['threshold']} -> ${best['cost_per_resolved']:.5f}/resolved, "
          f"{best['resolution_rate']:.1%} ({change:+.1%} so với Sonnet)")
    for r in results:
        print(f"    th {r['threshold']:.1f}: ${r['cost_per_resolved']:.5f}")

fine = sweep(data, [i / 100 for i in range(101)])
base = large_only(data)
pricier = next(r["threshold"] for r in fine if r["cost_per_resolved"] > base["cost_per_resolved"])
passing = next(r["threshold"] for r in fine if r["resolution_rate"] >= GATE)
print(f"\nBước 0.01: cascade đắt hơn Sonnet từ ngưỡng {pricier}; qua gate từ ngưỡng {passing}")

for th in (0.6, 0.7):
    rates = [evaluate_cascade(generate_eval_dataset(seed=s), th)["resolution_rate"] for s in range(100)]
    print(f"Ngưỡng {th} trên 100 seed: qua gate {sum(r >= GATE for r in rates)}/100, "
          f"resolution {min(rates):.1%}–{max(rates):.1%}")

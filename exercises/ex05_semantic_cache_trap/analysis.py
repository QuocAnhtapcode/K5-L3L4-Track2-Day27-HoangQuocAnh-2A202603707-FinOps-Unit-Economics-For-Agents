"""Số liệu bổ sung cho các câu hỏi của bài 5 trong ANSWERS.md.

    python ex05_semantic_cache_trap/analysis.py
"""

from __future__ import annotations

import trap as t

THRESHOLD = 0.85
# Các cặp KHÁC đáp án nhưng không có từ nào chứa chữ số để entity guard so sánh.
PROBES = [
    ("Tôi muốn hủy đơn hàng", "Tôi không muốn hủy đơn hàng"),
    ("Giao hàng vào thứ hai được không?", "Giao hàng vào thứ ba được không?"),
    ("Áo này còn size M không?", "Áo này còn size L không?"),
]

scored = t.score_pairs(t.load_pairs())
for guard, name in ((None, "không guard"), (t.entity_guard, "có entity guard")):
    r = t.evaluate_threshold(scored, THRESHOLD, guard=guard)
    print(f"Ngưỡng {THRESHOLD}, {name}: {r['hits']} hit, {r['false_hits']} sai, "
          f"false-hit rate {r['false_hit_rate']:.1%}, hit rate {r['hit_rate']:.1%}")

best_false = max(s["similarity"] for s in scored if not s["same_answer"])
best_true = max(s["similarity"] for s in scored if s["same_answer"])
print(f"Near-miss giống nhất {best_false:.3f}, paraphrase giống nhất {best_true:.3f}")
for same, name in ((False, "near-miss"), (True, "paraphrase")):
    values = [s["similarity"] for s in scored if s["same_answer"] is same]
    print(f"Trung bình {name}: {sum(values) / len(values):.3f}")

print("\nCặp lọt qua entity guard:")
for cached, incoming in PROBES:
    similarity = t.cosine(t.embed(cached), t.embed(incoming))
    print(f"  {similarity:.3f}  guard cho qua={t.entity_guard(cached, incoming)}  {cached}  ||  {incoming}")

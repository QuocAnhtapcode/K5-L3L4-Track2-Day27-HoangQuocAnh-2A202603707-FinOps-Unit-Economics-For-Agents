"""Bài 5, câu 4: đo bẫy near-miss bằng embedding thật của OpenAI.

    pip install openai python-dotenv
    python ex05_semantic_cache_trap/real_embeddings.py

Cần OPENAI_API_KEY trong file .env ở thư mục gốc repo (hoặc biến môi trường).
Các câu trong data/near_miss.jsonl được gửi tới OpenAI để lấy embedding.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

import trap as t

load_dotenv(Path(__file__).resolve().parents[2] / ".env", encoding="utf-8-sig")
if not os.environ.get("OPENAI_API_KEY"):
    sys.exit("Chưa có OPENAI_API_KEY: hãy dán key vào file .env ở thư mục gốc.")

MODEL = os.environ.get("OPENAI_EMBED_MODEL") or "text-embedding-3-small"
client = OpenAI()

# Các cặp KHÁC đáp án, không có chữ số nên lọt qua entity guard (giống analysis.py).
PROBES = [
    ("Tôi muốn hủy đơn hàng", "Tôi không muốn hủy đơn hàng"),
    ("Giao hàng vào thứ hai được không?", "Giao hàng vào thứ ba được không?"),
    ("Áo này còn size M không?", "Áo này còn size L không?"),
]


def embed(text: str) -> np.ndarray:
    return np.array(client.embeddings.create(model=MODEL, input=text).data[0].embedding)


scored = t.score_pairs(t.load_pairs(), embed_fn=embed)
print(f"Model embedding: {MODEL}\n")
for s in sorted(scored, key=lambda x: -x["similarity"]):
    tag = "cùng đáp án" if s["same_answer"] else "KHÁC đáp án"
    print(f"{s['similarity']:.3f}  {tag:<12} {s['cached']}  ||  {s['incoming']}")

print(f"\n{'ngưỡng':>6} | {'hits':>4} | {'false hits':>10} | {'false-hit rate':>14} | với entity guard")
for th in (0.50, 0.60, 0.70, 0.80, 0.85, 0.90, 0.95):
    r = t.evaluate_threshold(scored, th)
    g = t.evaluate_threshold(scored, th, guard=t.entity_guard)
    print(f"{th:>6.2f} | {r['hits']:>4} | {r['false_hits']:>10} | {r['false_hit_rate']:>14.1%} | "
          f"{g['hits']} hits, {g['false_hits']} false")

same = [s["similarity"] for s in scored if s["same_answer"]]
different = [s["similarity"] for s in scored if not s["same_answer"]]
print(f"\nParaphrase : {min(same):.3f}–{max(same):.3f}, trung bình {np.mean(same):.3f}")
print(f"Near-miss  : {min(different):.3f}–{max(different):.3f}, trung bình {np.mean(different):.3f}")

print("\nCặp không có chữ số (entity guard cho qua):")
for cached, incoming in PROBES:
    print(f"  {t.cosine(embed(cached), embed(incoming)):.3f}  {cached}  ||  {incoming}")

"""Số liệu bổ sung cho các câu hỏi của bài 4 trong ANSWERS.md.

    python ex04_prompt_caching/analysis.py
"""

from __future__ import annotations

import caching as c

S = "claude-sonnet-5-5"
base = c.expected_request_cost(S, 8_000, 200, 500)
print(f"Không cache : ${base:.5f}/request")
for hit in (0.0, 0.2, 0.8):
    cost = c.expected_request_cost(S, 8_000, 200, 500, hit_rate=hit)
    print(f"Hit rate {hit:.0%}: ${cost:.5f}/request ({cost / base - 1:+.1%} so với không cache)")

total = c.expected_request_cost(S, 8_000, 200, 500, hit_rate=0.8)
output = c.expected_request_cost(S, 0, 0, 500)
suffix = c.expected_request_cost(S, 0, 200, 0)
print(f"\nCơ cấu cost ở hit 80%: output {output / total:.0%}, "
      f"prefix {(total - output - suffix) / total:.0%}, suffix {suffix / total:.0%}")

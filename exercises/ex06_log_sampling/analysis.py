"""Số liệu bổ sung cho các câu hỏi của bài 6 trong ANSWERS.md.

    python ex06_log_sampling/analysis.py
"""

from __future__ import annotations

import sampler as s

traces = s.generate_traces()
summary = s.summarize(traces)
must = [t for t in traces if s.must_keep_trace(t)]
must_logs = sum(len(t["logs"]) for t in must)
print(f"Trace bắt buộc giữ: {len(must):,}/{len(traces):,} ({len(must) / len(traces):.1%}), "
      f"{must_logs:,}/{summary['kept_logs']:,} log được giữ ({must_logs / summary['kept_logs']:.0%})")
print(f"Mức giảm tối đa nếu bỏ hết trace thường: {summary['total_logs'] / must_logs:.1f}x")

slow = [t for t in traces if t["latency_s"] > s.SLOW_SECONDS or t["cost_usd"] > s.EXPENSIVE_USD]
head = sum(s.bucket(t["trace_id"]) < 0.10 for t in slow)
print(f"Head sampling 10%: chỉ giữ {head}/{len(slow)} trace chậm hoặc đắt")

s.KEEP_RATE["DEBUG"] = 0.03
more = s.summarize(traces)
s.KEEP_RATE["DEBUG"] = 0.01
for name, kept in (("hiện tại (DEBUG 1%)", summary["kept_logs"]), ("DEBUG 3%", more["kept_logs"])):
    per_day = 1_000_000 * kept / summary["total_logs"]
    print(f"{name}: giữ {kept:,} log, giảm {summary['total_logs'] / kept:.1f}x, "
          f"${s.log_cost(per_day, 4.0):.2f}/ngày")

# Ingest toàn bộ (lưu archive), chỉ index phần đã lấy mẫu.
archive = s.log_cost(1_000_000, 4.0, index_per_million=0.0)
index = s.log_cost(1_000_000 * summary["kept_logs"] / summary["total_logs"], 4.0, ingest_per_gb=0.0)
print(f"Ingest 100% + index phần lấy mẫu: ${archive + index:.2f}/ngày")

# Bài làm Ngày 27 · FinOps

Họ tên: Hoàng Quốc Anh
Mã sinh viên: 2A202603707

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.

## Bài 1 · Unit economics

1. Per call, B (Haiku) rẻ hơn A (Sonnet) **20 lần** ($0.0005 so với $0.0100). Per resolved ticket, B lại đắt hơn khoảng **3,9 lần** ($0.6486 so với $0.1652). Term chiếm phần lớn cost của B là escalation sang người: 30 ticket × $1.50 = $45 trên tổng $45.40, khoảng **99%**.
2. Gọi H là chi phí mỗi lần escalate. A = (3.2 + 8H) / 92 và B = (0.4 + 30H) / 70. Cho A = B được **H ≈ $0.085**. H thấp hơn mức này thì B rẻ hơn, cao hơn thì A rẻ hơn. Giả định $1.50 cao gấp khoảng 18 lần điểm hoà vốn, nên kết luận "A rẻ hơn per ticket" không phụ thuộc nhiều vào con số chính xác.
3. "Requests served" và "per token" tính cả những câu trả lời không giải quyết được vấn đề. Chúng bỏ qua số call mỗi ticket (B cần 4, A cần 3) và chi phí người xử lý phần thất bại. Đội vận hành sẽ thấy B "rẻ hơn 20 lần" và chuyển sang B, trong khi số ticket phải escalate tăng từ 8 lên 30 trên 100 và tổng chi phí tăng.

## Bài 2 · Visibility & attribution

1. Theo report (chỉ prod, log mẫu ngày 2026-12-01), **acme** tốn nhất: $0.1320 (40,8%), sau đó là lawfirm $0.1160 (35,8%) và startup_x $0.0487 (15,1%). Nhóm `(untagged)` là $0.0270 (8,3%, request req-012 không có tag tenant lẫn team_id). Khoản này lớn hơn khoảng cách acme – lawfirm ($0.0160), nên **chưa thể khẳng định** acme đứng đầu: nếu nó thuộc lawfirm thì lawfirm là $0.1430. Chỉ số `untagged_share` 5,8% không bắt được trường hợp này, vì req-012 có đủ 3 tag bắt buộc; 5,8% đến từ req-007 (thiếu user_id) và req-008 (thiếu feature).
2. Luật đề xuất:
   - Mỗi tenant dùng một virtual key riêng, gateway tự gắn `tenant` và `env` theo key, client không phải tự khai.
   - Request prod thiếu `user_id` hoặc `feature` bị từ chối (HTTP 400), thông báo lỗi nêu rõ tag thiếu.
   - Để không chặn nhầm: job hệ thống hoặc batch dùng service account (ví dụ `user_id=svc_batch`), khách chưa đăng nhập dùng `anon:<session_id>`.
   - Chạy chế độ chỉ cảnh báo trước, sửa hết client còn thiếu tag rồi mới bật chặn.
3. Bắt đầu bằng **showback**, vì 8,3% spend chưa biết thuộc tenant nào, thu tiền lúc này dễ gây tranh chấp. Rủi ro: không ai bị tính tiền nên các team có thể xem report rồi không tối ưu. Chỉ chuyển sang chargeback khi `(untagged)` gần 0 qua vài chu kỳ và số liệu gateway đã đối soát khớp với invoice của provider.

## Bài 3 · Routing & cascade theo Pareto

Số liệu: `pareto.csv`, `pareto.png`, `ex03_cascade_pareto/analysis.txt`.

1. Với gate 90%, ngưỡng **0.6** được chọn: resolution 90,5% (escalate 17,4%), $0.00199 mỗi ticket giải quyết được, so với $0.00819 khi gọi thẳng Sonnet, tức tiết kiệm khoảng **76%**. Đổi lại, resolution giảm từ 98,3% xuống 90,5%.
2. Với `human_cost_usd=1.5`, ngưỡng tối ưu tăng lên **1.0** (98,3%, $0.03454), nhưng vẫn đắt hơn gọi thẳng Sonnet 1,2% ($0.03413). Nghĩa là không nên cascade. Lý do: một lần escalate sang người ($1.50) đắt gấp khoảng 186 lần một lần gọi Sonnet, nên mỗi ticket Haiku trả lời sai tốn hơn nhiều so với tiền tiết kiệm được. Gate chỉ nhìn resolution rate sẽ không thấy điều này.
3. Với `human_cost_usd=0`, cascade đắt hơn Sonnet từ ngưỡng **0.98** (bước quét 0.01); trên lưới 0.1 là ở 1.0 ($0.00860 so với $0.00819, +5%). Ticket bị escalate trả cả Haiku lẫn Sonnet. Khi gần như mọi ticket đều escalate, tiền gọi Haiku là phần trả thêm mà resolution không tăng (vẫn 98,3%). Haiku bằng 5% giá Sonnet, nên cascade chỉ rẻ hơn khi tỉ lệ escalate thấp hơn khoảng 95%.
4. Ngưỡng 0.6 chỉ cao hơn gate 0,5 điểm và **rất mong manh**: chạy lại trên 100 seed dữ liệu thì chỉ **32/100** lần qua gate (resolution 87,1%–92,0%). Ngưỡng 0.7 qua gate **100/100** (90,4%–93,9%), giá $0.00249, vẫn tiết kiệm khoảng 70%, nên tôi đề xuất đưa **0.7** vào production. Trước đó cần kiểm thêm:
   - Tập eval từ ticket thật đã gắn nhãn, yêu cầu cận dưới khoảng tin cậy ≥ 90%.
   - Confidence của Haiku có được hiệu chỉnh đúng không, và kết quả theo từng loại ticket.
   - Latency khi phải gọi hai model.
   - Rollout canary có rollback và theo dõi drift.

## Bài 4 · Prompt caching

Số liệu: `ex04_prompt_caching/analysis.txt`.

1. Với Sonnet 5.5, hit rate hoà vốn là **20,8%** cho TTL 5 phút và **51,3%** cho TTL 1 giờ. TTL 1 giờ đáng tiền khi request dùng chung prefix đến thưa (cách nhau hơn 5 phút nhưng dưới 1 giờ), khiến cache 5 phút hay hết hạn. Cụ thể, TTL 1 giờ rẻ hơn khi h₁ₕ > 0,385 + 0,615 × h₅ₘ; ví dụ cache 5 phút chỉ hit 40% thì TTL 1 giờ phải hit trên 63%.
2. Prefix cache so khớp từ đầu prompt. Order ID nằm đầu làm mỗi đơn hàng có một prefix khác nhau, nên 8.000 token ổn định phía sau không được tái sử dụng: request miss và lại ghi cache với giá 1,25×. Mô phỏng chỉ hit 2/10 (các mã đơn lặp lại), dưới mức hoà vốn 20,8%: $0.02156/request, đắt hơn không cache ($0.0214). Khi mã đơn không lặp lại, hit rate về 0 và cost là $0.0254/request (+19%).
3. Ở hit rate 80%, output tốn $0.005 trên $0.01004, khoảng **50%** (prefix 46%, suffix 4%). Đòn bẩy tiếp theo là giảm output và reasoning tokens (trả lời ngắn, có cấu trúc, đặt `max_tokens`), route ticket dễ sang model rẻ (bài 3), và dùng Batch API (giảm 50%) cho việc không cần realtime.
4. (tuỳ chọn) Chưa thực hiện thí nghiệm trên llama.cpp.

## Bài 5 · Semantic-cache trap

Số liệu: `ex05_semantic_cache_trap/analysis.txt`.

1. Ở ngưỡng 0.85 có 8 hit, trong đó 7 hit sai: false-hit rate **87,5%**, chỉ 1 hit đúng. Một false hit khiến khách nhận câu trả lời của đơn khác (trạng thái giao, hoàn tiền, đổi địa chỉ), thông tin sai về mã giảm giá, hoặc lộ đơn hàng gắn với số điện thoại của người khác. Khách có thể hành động theo thông tin sai, và đó còn là sự cố quyền riêng tư.
2. Ở 0.95 không còn hit nào, tức là cache vô dụng. Không có ngưỡng nào tách được hai nhóm: cặp giống nhất lại là near-miss (SALE50/SALE20, 0.930), cao hơn paraphrase tốt nhất (0.924).
3. Entity guard chỉ so các từ có chữ số, nên bỏ sót khác biệt về phủ định, thời gian viết bằng chữ, size, màu, địa điểm. Đo thử, cả ba cặp sau đều vượt 0.85 và lọt qua guard:
   - "muốn hủy đơn" / "**không** muốn hủy đơn" (0.871)
   - "thứ **hai**" / "thứ **ba**" (0.862)
   - "size **M**" / "size **L**" (0.875)

   Guard còn làm số hit ở 0.85 giảm còn 1/16. Nên chỉ cache câu hỏi FAQ tĩnh, không cache câu hỏi gắn với đơn hàng hay dữ liệu cá nhân.
4. Đo với OpenAI `text-embedding-3-small` (`ex05_semantic_cache_trap/real_embeddings.txt`): bẫy **nặng thêm**. Paraphrase đúng là có điểm cao hơn (trung bình 0.747 → 0.848), nhưng near-miss còn tăng mạnh hơn (0.898 → 0.968, cao nhất 0.990).
   - Ở 0.85: 11 hit, 8 sai (72,7%). Ở 0.90–0.95: 8 hit, 7 sai (87,5%). Tăng ngưỡng làm tệ hơn vì paraphrase bị loại trước near-miss.
   - Không ngưỡng nào đã thử đưa false-hit rate xuống dưới 50%.
   - Entity guard ở ngưỡng 0.50–0.70 giữ đủ 8 paraphrase với 0 hit sai. Nhưng ba cặp không có chữ số (phủ định, thứ trong tuần, size) đạt 0.899–0.944 và vẫn lọt.

   Ngưỡng phải hiệu chỉnh lại cho từng model embedding, và embedding tốt hơn không thay được guard.

## Bài 6 · Log sampling

Số liệu: `ex06_log_sampling/analysis.txt`.

1. Đo được mức giảm **5,9×** (50.000 → 8.538 log), giữ đủ 98/98 ERROR; với 1M log/ngày, 4 KB/log, cost giảm từ $2.10 xuống $0.36/ngày. Thấp hơn "10–100×" vì 11,3% trace (567/5.000) thuộc diện bắt buộc giữ và chiếm **66%** số log còn lại. Kể cả bỏ hết trace thường, mức giảm tối đa trên dữ liệu này cũng chỉ 8,8×. Muốn đạt 10× trở lên thì phải có tỉ lệ trace lỗi, chậm, đắt thấp hơn, hoặc mỗi trace thường có nhiều log hơn hẳn.
2. Dùng chung một bucket để giữ hoặc bỏ theo cả trace: trace được chọn vẫn đủ các bước để đọc lại agent loop. Tung đồng xu cho từng log sẽ ra những trace vụn, thiếu bước, không debug được. Bucket theo hash `trace_id` cũng ổn định, nên các service khác nhau ra cùng một quyết định.
3. Head sampling quyết định lúc trace mới bắt đầu, khi chưa biết latency, cost hay có lỗi không. Với head sampling 10%, chỉ giữ được **19/217** trace chậm hoặc đắt, tức mất khoảng 91% đúng những trace cần điều tra.
4. Policy hiện tại đã giữ trọn khoảng 1% trace bình thường (cả INFO và DEBUG). Muốn xem nhiều hơn:
   - Tăng DEBUG lên 3%: giữ 8.950 log, giảm 5,6×, $0.38/ngày (thêm $0.02).
   - Chỉ tăng tạm thời cho feature đang debug, có ngày hết hạn.
   - Hoặc ingest 100% vào archive và chỉ index phần lấy mẫu: khoảng $0.69/ngày (chưa tính phí lưu trữ), vẫn thấp hơn nhiều so với $2.10.

## Bài 7 · Cut-validation gate

Số liệu: `gate_results.txt`. Cascade 0.6 PASS; ba ứng viên còn lại FAIL.

1. Rẻ nhất là **100% Haiku** ($0.00049 mỗi ticket giải quyết được, −94%). Nó vẫn bị loại vì eval score 0.818 thấp hơn mức tối thiểu 0.90 (`eval_below_min`) và giảm 0.102 so với baseline, quá mức cho phép 0.02 (`eval_regression`).
2. Scale-to-zero tiết kiệm 17% ($0.00819 → $0.0068) nhưng p95 TTFT là 8.900 ms (SLO 800 ms) và p95 latency 9.400 ms (SLO 4.000 ms), do cold start: 2/20 mẫu (10%), trong khi p95 chỉ chịu được tối đa 5%. Đề xuất: giữ tối thiểu 1 replica nhỏ ban đêm (warm pool) và pre-warm trước giờ cao điểm; hoặc khi self-hosted đã tắt thì route request đêm sang API cho tới khi replica sẵn sàng. Mức tiết kiệm còn lại phải đo lại và chạy lại gate.
3. Mục đích của một lần cắt là giảm cost, nên gate phải xác nhận khoản tiết kiệm có thật. Order ID lên đầu giữ nguyên eval và latency nhưng cost mỗi ticket **tăng 11%** vì trả write premium mà không được hit (bài 4). Nếu gate chỉ kiểm chất lượng thì thay đổi này sẽ được ship.
4. Gắn làm check bắt buộc trong CI cho mọi PR đổi router, prompt, model hoặc hạ tầng (exit code 1 thì chặn merge), sau đó rollout canary và có rollback. Chỉ FinOps owner cùng engineering/product owner của feature được override, phải ghi lý do, có thời hạn và được log lại; lỗi chất lượng (eval) không được override chỉ để tiết kiệm.

   Lưu ý: cascade 0.6 qua gate với biên hẹp (eval drop 0.015/0.02, latency 3.900/4.000 ms, TTFT 700/800 ms). Ngưỡng 0.7 tôi đề xuất ở bài 3 chưa có file ứng viên đo latency, nên phải đo và chạy qua gate trước khi ship.

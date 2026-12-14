import os
import sys
import time
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

# Đọc OPENAI_API_KEY từ file .env cạnh script (file này đã nằm trong .gitignore)
load_dotenv(Path(__file__).resolve().parent / ".env", encoding="utf-8-sig")
if not os.environ.get("OPENAI_API_KEY"):
    sys.exit("Chưa có OPENAI_API_KEY: hãy dán key vào file .env ở thư mục gốc.")

EMBED_MODEL = os.environ.get("OPENAI_EMBED_MODEL") or "text-embedding-3-small"
CHAT_MODEL = os.environ.get("OPENAI_CHAT_MODEL") or "gpt-6-luna"
client = OpenAI()

def get_embedding(text: str) -> np.ndarray:
    """Chuyển đổi câu hỏi thành vector số học."""
    response = client.embeddings.create(model=EMBED_MODEL, input=text)
    return np.array(response.data[0].embedding)

def cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """Tính độ tương đồng Cosine giữa 2 vector (giá trị từ -1 đến 1)."""
    return float(np.dot(vec_a, vec_b) / (np.linalg.norm(vec_a) * np.linalg.norm(vec_b)))

class SemanticCache:
    def __init__(self, threshold: float = 0.85):
        self.threshold = threshold
        self.cache = []  # Lưu danh sách các dict: {"query", "vector", "response"}

    def get(self, query_vector: np.ndarray):
        if not self.cache:
            return None, None  # Cache trống: chưa có gì để so sánh

        best_match = None
        best_score = -1.0

        for item in self.cache:
            score = cosine_similarity(query_vector, item["vector"])
            if score > best_score:
                best_score = score
                best_match = item

        if best_match and best_score >= self.threshold:
            return best_match["response"], best_score
        return None, best_score

    def set(self, query: str, query_vector: np.ndarray, response: str):
        self.cache.append({
            "query": query,
            "vector": query_vector,
            "response": response
        })

def call_llm_agent(query: str) -> str:
    """Giả lập Agent gọi LLM để trả lời dựa trên chính sách."""
    system_prompt = (
        "Bạn là nhân viên CSKH. Chính sách: Hàng lỗi được đổi mới 1-1 miễn phí "
        "trong vòng 7 ngày, phí vận chuyển do shop chịu. Trả lời ngắn gọn."
    )
    response = client.responses.create(
        model=CHAT_MODEL,
        instructions=system_prompt,
        input=f"Khách hỏi: {query}",
    )
    return response.output_text.strip()

# --- CHẠY THỬ NGHIỆM ---
# Ngưỡng phụ thuộc model embedding. Với text-embedding-3-small, cặp cùng ý trong demo đạt 0.637,
# câu khác ý đạt 0.600. 0.62 chỉ hợp với 3 câu demo này, KHÔNG an toàn cho production:
# câu chỉ khác mã đơn đạt tới 0.99 (xem exercises/ex05_semantic_cache_trap/real_embeddings.txt).
cache = SemanticCache(threshold=0.62)

queries = [
    "Shop ơi, hàng giao bị lỗi thì tôi có được đổi mới không và mất phí không?",
    "Mình nhận đồ bị hỏng, bên bạn có hỗ trợ 1 đổi 1 miễn phí ko?",
    "Làm sao để hủy đơn hàng khi chưa giao?",
]

for i, q in enumerate(queries, 1):
    start_time = time.time()
    q_vec = get_embedding(q)
    cached_answer, score = cache.get(q_vec)

    print(f"\n--- Khách hàng {i}: {q} ---")
    if cached_answer:
        elapsed = (time.time() - start_time) * 1000
        print(f"🟢 CACHE HIT (Độ tương đồng: {score:.4f} | Thời gian: {elapsed:.0f}ms | Cost LLM: $0)")
        print(f"Trả lời: {cached_answer}")
    else:
        answer = call_llm_agent(q)
        cache.set(q, q_vec, answer)
        elapsed = (time.time() - start_time) * 1000
        score_str = f"{score:.4f}" if score is not None else "N/A"
        print(f"🔴 CACHE MISS (Độ tương đồng cao nhất: {score_str} | Thời gian: {elapsed:.0f}ms)")
        print(f"Trả lời: {answer}")
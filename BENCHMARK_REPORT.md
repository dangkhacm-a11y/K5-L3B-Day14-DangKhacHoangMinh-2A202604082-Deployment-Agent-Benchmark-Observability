# Benchmark & Observability Report — Day 14

> Copy file này thành `BENCHMARK_REPORT.md` trong repo của bạn và điền đầy đủ.
> Mọi con số phải lấy từ report JSON / CSV / screenshot thật, không ước lượng.

**Họ tên:** Đặng Khắc Hoàng Minh
**Ngày chạy:** 2026-11-26
**Môi trường:** WSL2 trên Windows; thông số CPU/RAM chưa ghi nhận.

---

## 1. SLO của agent

| SLI | SLO | Lý do chọn ngưỡng này |
|---|---|---|
| p95 latency `/ask` | ≤ 500 ms | Giữ phần lớn request trong ngưỡng phản hồi mục tiêu của lab. |
| Error rate `/ask` | ≤ 2% | Giới hạn lỗi cho phép theo cấu hình benchmark mặc định. |
| Accuracy trên golden dataset | ≥ 100% sau sửa KB | Quality gate yêu cầu toàn bộ 23 câu đạt. |

---

## 2. Benchmark hiệu năng (develop, `load_test.py`)

### 2.1 Concurrency vs latency (agent v2)

| Concurrency | RPS | p50 (ms) | p95 (ms) | p99 (ms) | Error rate | SLO |
|---|---|---|---|---|---|---|
| 1 | 4.12 | 189.2 | 221.2 | 1694.2 | 0.33% (1×503) | PASS |
| 10 | 37.03 | 191.8 | 222.8 | 1699.2 | 2.00% (6×503) | PASS |
| 50 | 117.54 | 199.4 | 291.0 | 1722.7 | 0.00% | PASS |
| 100 | 42.14 | 761.6 | 5049.1 | 5298.8 | 1.00% (3×503) | FAIL (p95) |

**Nhận xét:** RPS có tăng tuyến tính theo concurrency không? Vì sao?

RPS tăng rõ từ concurrency 1 đến 50, nhưng giảm ở 100. Ở concurrency 100, p95 tăng lên 5,049.1 ms và RPS giảm còn 42.14; tài nguyên hoặc upstream mock trở thành nút thắt. Tail latency làm p99 cao hơn nhiều so với p50, nên average đơn lẻ sẽ che khuất trải nghiệm của request chậm.

### 2.2 Tail latency

| `MOCK_SLOW_RATE` | avg (ms) | p95 (ms) | p99 (ms) |
|---|---|---|---|
| 0 | 191.6 | 221.7 | 234.0 |
| 0.03 (mặc định) | 253.9 | 235.2 | 1708.5 |
| 0.1 | 368.1 | 1702.7 | 1716.8 |

**Nhận xét:** Chỉ số nào nhạy nhất với request chậm? Vì sao SLO không nên đặt theo average?

Ở rate 0.03, p99 nhạy nhất: một phần nhỏ request chậm làm p99 tăng từ 234.0 ms lên 1708.5 ms dù p95 vẫn dưới 500 ms. Ở rate 0.1, các request chậm chiếm đủ tỷ lệ để đẩy cả p90 và p95 lên khoảng 1.7 giây. Average che mất phần đuôi phân phối và mức trễ mà người dùng gặp; vì vậy SLO nên theo dõi p95/p99.

---

## 3. Benchmark chất lượng (develop, `eval/run_eval.py`)

| Chỉ số | Agent v1 | Agent v2 | Agent v2 (sau khi sửa KB) |
|---|---|---|---|
| Accuracy | 4.3% (1/23) | 91.3% (21/23) | 100% (23/23) |
| Avg tokens / câu | 57.2 | 109.3 | 114.8 |
| Tổng cost (USD) | $0.000405 | $0.000764 | $0.000800 |
| Cost / câu đúng (USD) | $0.00040515 | $0.00003639 | $0.00003479 |
| Quality gate | FAIL (ngưỡng 80%) | PASS (ngưỡng 80%) | PASS (ngưỡng 100%, không regression) |

**Những câu v2 trả lời sai ban đầu và cách bạn sửa:**

| ID | Keyword bị thiếu | Bạn đã sửa gì |
|---|---|---|
| security-02 | `token`, `hết hạn`, `chữ ký` | Thêm entry KB phân biệt JWT với API key, bao gồm token, chữ ký và thời hạn hết hạn. |
| scaling-03 | `cpu`, `memory`, `custom metrics` | Thêm entry KB về Kubernetes HPA và các chỉ số CPU, memory, custom metrics. |

**Nhận xét về trade-off chất lượng / chi phí / latency giữa v1 và v2:**

v2 retrieval cải thiện accuracy từ 4.3% lên 91.3% ban đầu; sau khi bổ sung hai mục kiến thức, đạt 100%. So với v1, v2 dùng nhiều token hơn mỗi câu (57.2 → 114.8) và tổng cost cao hơn ($0.000405 → $0.000800), nhưng cost trên mỗi câu đúng thấp hơn do tỷ lệ đúng tăng mạnh. p95 của eval v2 fixed là 460.2 ms; kết quả chịu ảnh hưởng của slow tail ngẫu nhiên và nên đọc cùng p50, p99 và benchmark tải.

**Quality gate trong CI:** chạy `python eval/run_eval.py --url "$AGENT_URL" --min-accuracy 1.0 --baseline reports/eval_v2.json --out reports/eval_ci.json`. CI đọc exit code: `0` thì job thành công; `1` (accuracy dưới ngưỡng hoặc có regression) làm job thất bại và chặn merge. Đảm bảo agent test đang chạy và đặt `AGENT_URL` trước bước này.

---

## 4. Observability stack (production)

### 4.1 Screenshot

- [x] Dashboard Grafana khi đang có tải — `screenshots/grafana-load.png`
- [x] Trace chậm trong Jaeger — `screenshots/jaeger-slow-trace.png`
- [x] Trace lỗi trong Jaeger — `screenshots/jaeger-error-trace.png`
- [x] Trang Alerts của Prometheus với 2 alert đồng thời **firing** — `screenshots/prometheus-alert-firing.png`

### 4.2 Thí nghiệm "phá hệ thống"

| # | Thay đổi | Alert nào firing | Thời gian từ lúc đổi → firing | Panel nào phản ánh rõ nhất |
|---|---|---|---|---|
| A | `MOCK_ERROR_RATE=0.2` | `AgentHighErrorRate` | khoảng 1 phút (`for: 1m`) | Error rate; request 503/s |
| B | `MOCK_SLOW_RATE=0.3` (cùng lúc A để giữ hai alert firing) | `AgentHighLatencyP95` | khoảng 2 phút (`for: 2m`) | p95/p99 latency |
| C | `LLM_MODEL=mock-llm-large` | `LLMCostBurnRateHigh` | khoảng 2 phút sau khi điều kiện vượt ngưỡng (`for: 2m`); burn rate đạt ~$15.42/giờ | Cost burn rate (USD/giờ) |
| D | `docker pause` một agent | `AgentInstanceDown` | khoảng 30 giây (`for: 30s`) | Instances up; target `up` |
| E | `AGENT_VERSION=v1` | Không có alert chất lượng/hạ tầng do đổi version | Không có alert | Bảng version đổi v1; retrieval không được gọi, tokens/s giảm |

**Thí nghiệm E không làm alert nào firing. Bạn sẽ phát hiện loại sự cố này trong production bằng cách nào?**

Alert hạ tầng không đo chất lượng câu trả lời. Cần chạy eval định kỳ/trước deploy trên golden dataset, theo dõi accuracy và regression, đồng thời có thể bổ sung phản hồi người dùng hoặc semantic quality metrics.

### 4.3 Debug bằng trace

Trace chậm:

- `trace_id`: `d07ed514b8843cb8b208660a5f27e49f`
- Tổng thời gian: 1716.5 ms
- Span chiếm nhiều thời gian nhất: `chat mock-llm-small` (1693.2 ms, khoảng 98.6%)
- Log JSON tương ứng:

```json
{"ts":"2026-11-26T15:41:15.781240+00:00","level":"INFO","service":"observable-agent","instance":"f796ba4fb75f","event":"llm_call","trace_id":"d07ed514b8843cb8b208660a5f27e49f","span_id":"0c227d371c9553b1","request_id":"88ca16fe63bd","model":"mock-llm-small","agent_version":"v2","input_tokens":95,"output_tokens":55,"cost_usd":4.7e-05,"llm_ms":1692.7}
```

Trace lỗi: `f6678d2e3d2fd80d676f908d38c086a6`, tổng 112.3 ms; span `chat mock-llm-small` có exception/status error. Log cùng `trace_id`:

```json
{"ts":"2026-11-26T15:41:11.772034+00:00","level":"INFO","service":"observable-agent","instance":"f796ba4fb75f","event":"llm_error","trace_id":"f6678d2e3d2fd80d676f908d38c086a6","span_id":"41b81b50b222a18d","request_id":"cbe4864327ae","error":"Upstream LLM error: 503 Service Unavailable (mock)"}
```

---

## 5. Benchmark scaling (production, Locust headless, 100 users, 2 phút)

| Số instance | RPS | p50 (ms) | p95 (ms) | p99 (ms) | Failures |
|---|---|---|---|---|---|
| 1 | 59.48 | 200 | 280 | 1700 | 64/7069 (0.90%) |
| 3 | 59.90 | 200 | 290 | 1700 | 68/7123 (0.95%) |

**Giải thích kết quả:** Scale có cải thiện p95 không? Nút thắt nằm ở đâu?

Tăng từ 1 lên 3 replica gần như không đổi throughput hoặc p95: RPS `/ask` 59.48 → 59.90, p95 280 → 290 ms. Agent không phải nút thắt duy nhất; mỗi request chờ mock LLM, và Locust cũng mô phỏng người dùng nghỉ 0.5–2 giây giữa request. Scale thêm replica không làm upstream/model trả lời nhanh hơn.

---

## 6. Kết luận

- 3 điều bạn học được về benchmark & observability:
  1. p95/p99 cho thấy tail latency mà average che khuất; slow rate 10% đẩy p95 lên 1702.7 ms.
  2. Scale thêm agent chỉ giúp khi agent là nút thắt; benchmark 1 so với 3 replica cho RPS gần như ngang nhau.
  3. Metrics, traces và JSON logs bổ sung nhau: alert báo triệu chứng, trace chỉ ra span chậm/lỗi, `trace_id` nối lại với log.
- Nếu đưa agent này lên production thật, bạn sẽ thêm metric / alert nào nữa?

Mình sẽ thêm saturation CPU/RAM, queue depth, timeout/retry theo upstream, và kiểm tra chất lượng/accuracy định kỳ; đồng thời giám sát lỗi từ Nginx hoặc synthetic check bên ngoài vì lỗi 504 có thể không xuất hiện trong metric của agent.

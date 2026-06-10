# Báo cáo Phase 1: Baseline Data Pipeline & Observability

Được tạo vào: `2026-06-10 15:08:37`

## 📊 Tóm tắt Tổng quan (Executive Summary)
* **Tổng số bài báo thô đã tải (Total Raw Papers)**: 24
* **Số bài báo đã làm sạch được lập chỉ mục (Cleaned Papers Indexed)**: 23
* **Chất lượng dữ liệu tổng thể (Overall Data Quality)**: 🟩 ĐẠT (PASS)
* **Độ mới của dữ liệu (Data Freshness)**: 🟩 MỚI (FRESH)

---

## 🔍 Tóm tắt Nguồn dữ liệu (Data Source Summary)
* **API Nguồn (Source API)**: Crossref REST API
* **Từ khóa tìm kiếm (Query Terms)**: `agentic retrieval augmented generation large language model`
* **Điều kiện lọc (Filter Conditions)**: `from-pub-date:2025-12-12,has-abstract:true`

---

## 📈 Chỉ số Baseline Retrieval & RAG
| Metric | Giá trị (Value) | Mô tả (Description) |
| :--- | :---: | :--- |
| **Retrieval Hit Rate** | 100.00% | Xác suất bài báo mục tiêu nằm trong top-k ngữ cảnh |
| **Mean Token F1** | 1.0000 | Độ trùng lặp từ ngữ giữa câu trả lời dự đoán và thực tế |
| **Judge Accuracy** | 100.00% | Tỷ lệ phần trăm câu trả lời được giám khảo đánh giá là chính xác |
| **Mean Judge Score** | 5.00 / 5.0 | Điểm đánh giá trung bình (1-5) bởi LLM evaluator |

---

## 🛠️ Kiểm tra Chất lượng Dữ liệu (Data Quality Checks)
Dưới đây là trạng thái của các quy tắc kiểm tra chất lượng dữ liệu được thực thi trên tập dữ liệu đã làm sạch:

| Tên Kiểm tra (Check Name) | Trạng thái | Giá trị đo được | Kỳ vọng / Ngưỡng |
| :--- | :---: | :---: | :---: |
| **Minimum Row Count** | 🟩 PASS | 23 hàng | >= 5 |
| **Null Paper IDs** | 🟩 PASS | 0 nulls | 0 |
| **Unique Paper IDs** | 🟩 PASS | 0 dups | 0 |
| **Null Titles** | 🟩 PASS | 0 nulls | 0 |
| **Null Summaries** | 🟩 PASS | 0 nulls | 0 |
| **Short Summaries (<50 chars)** | 🟩 PASS | 0 short | 0 |
| **Freshness (Stale Records)** | 🟩 PASS | 0 stale | < Tổng số |

---

## 📅 Chi tiết Giám sát Độ mới (Freshness Monitoring Details)
* **Bài báo cũ nhất (Oldest Paper)**: `2025-12-19`
* **Bài báo mới nhất (Latest Paper)**: `2026-06-02`
* **Độ tuổi tối thiểu (Minimum Age)**: `8 ngày`
* **Số lượng bài báo cũ (Stale Papers Count)**: `0` (Ngưỡng: > `180 ngày`)

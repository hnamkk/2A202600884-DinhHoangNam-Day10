# Báo cáo Phân tích Tác động của Dữ liệu (Data Observability) tới Hiệu suất RAG

Được tạo vào: `2026-06-10 15:12:28`

Báo cáo này phân tích và làm nổi bật sự ảnh hưởng của các bất thường về chất lượng dữ liệu đối với khả năng truy xuất (retrieval) và độ chính xác của câu trả lời trong RAG Pipeline. Quá trình đánh giá so sánh qua ba giai đoạn của vòng đời dữ liệu:
1. **Baseline** (Dữ liệu gốc, sạch)
2. **Corrupted** (Dữ liệu bị làm hỏng - Mô phỏng lỗi Pipeline)
3. **Repaired** (Dữ liệu đã được sửa chữa - Khôi phục Data Pipeline)

---

## 📈 Tóm tắt So sánh Các Chỉ số Hiệu suất (Metric Comparison Summary)

| Metric | Baseline | Corrupted | Repaired | Tác động (Corrupted vs Baseline) | Phục hồi (Repaired vs Corrupted) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Retrieval Hit Rate** | 100.00% | 33.33% | 100.00% | **-66.67%** | **+66.67%** |
| **Mean Token F1** | 1.0000 | 0.4829 | 1.0000 | **-0.5171** | **+0.5171** |
| **Judge Accuracy** | 100.00% | 45.83% | 100.00% | **-54.17%** | **+54.17%** |
| **Mean Judge Score** | 5.00 | 2.83 | 5.00 | **-2.17** | **+2.17** |

---

## 🛡️ So sánh Trạng thái Chất lượng Dữ liệu (Data Quality Status Comparison)

| Kiểm tra / Chỉ số (Check / Metric) | Tập dữ liệu Corrupted | Tập dữ liệu Repaired | Mục tiêu / Kỳ vọng |
| :--- | :---: | :---: | :---: |
| **Data Quality Check** | 🟥 FAIL | 🟩 PASS | **PASS** |
| **Uniqueness (Duplicates)** | 1 lỗi trùng lặp (dups) | 0 lỗi trùng lặp | 0 lỗi trùng lặp |
| **Null Summaries** | 1 trường rỗng (nulls) | 0 trường rỗng | 0 trường rỗng |
| **Short Summaries (<50 chars)** | 1 văn bản ngắn (short) | 0 văn bản ngắn | 0 văn bản ngắn |
| **Stale Papers Count** | 1 bài báo cũ (stale) | 0 bài báo cũ | 0 bài báo cũ |

---

## 💡 Đánh giá & Kết luận Chính (Key Takeaways & Observations)

> [!WARNING]
> **Sự suy giảm Chất lượng Dữ liệu (Data Quality Degradation)**: Khi dữ liệu đầu vào bị hỏng (chứa các trường hợp trùng lặp, các trường bị cắt xén thiếu thông tin, và các bản tóm tắt bị trống), chỉ số **Retrieval Hit Rate** đã giảm mức **-66.67%** và độ chính xác của **Judge Accuracy** giảm **-54.17%**. Điều này xảy ra do văn bản bị thiếu hoặc bị nhiễu làm mất đi khả năng tìm kiếm và khớp ngữ nghĩa một cách chính xác trong quá trình truy xuất (retrieval).

> [!TIP]
> **Tầm quan trọng của Data Observability & Repair**: Hệ thống kiểm tra chất lượng (quality check suite) đã phát hiện và gắn cờ chính xác tập dữ liệu bị lỗi với trạng thái **FAIL**. Việc chạy lại ingestion pipeline với cấu trúc schema được sửa lỗi đã giúp khôi phục hệ thống: các bài kiểm tra chất lượng đạt lại trạng thái **PASS** và độ chính xác của RAG Agent được phục hồi hoàn toàn về mức **Baseline** (mức độ khôi phục đạt **+54.17%**).

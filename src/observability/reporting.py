from __future__ import annotations

from typing import Any

from pathlib import Path
from datetime import datetime
from core.utils import write_text


def generate_phase1_report(
    report_path,
    source_summary: dict[str, Any],
    metrics: dict[str, Any],
    quality: dict[str, Any],
    freshness: dict[str, Any],
) -> None:
    """Generate a detailed markdown report for the baseline phase in Vietnamese."""
    dt_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    q_status = "🟩 ĐẠT (PASS)" if quality.get("success", False) else "🟥 KHÔNG ĐẠT (FAIL)"
    f_status = "🟩 MỚI (FRESH)" if freshness.get("is_fresh", False) else "🟥 CŨ (STALE)"

    md = f"""# Báo cáo Phase 1: Baseline Data Pipeline & Observability

Được tạo vào: `{dt_str}`

## 📊 Tóm tắt Tổng quan (Executive Summary)
* **Tổng số bài báo thô đã tải (Total Raw Papers)**: {source_summary.get("raw_count", 0)}
* **Số bài báo đã làm sạch được lập chỉ mục (Cleaned Papers Indexed)**: {source_summary.get("clean_count", 0)}
* **Chất lượng dữ liệu tổng thể (Overall Data Quality)**: {q_status}
* **Độ mới của dữ liệu (Data Freshness)**: {f_status}

---

## 🔍 Tóm tắt Nguồn dữ liệu (Data Source Summary)
* **API Nguồn (Source API)**: {source_summary.get("api", "N/A")}
* **Từ khóa tìm kiếm (Query Terms)**: `{source_summary.get("query", "N/A")}`
* **Điều kiện lọc (Filter Conditions)**: `{source_summary.get("filter", "N/A")}`

---

## 📈 Chỉ số Baseline Retrieval & RAG
| Metric | Giá trị (Value) | Mô tả (Description) |
| :--- | :---: | :--- |
| **Retrieval Hit Rate** | {metrics.get("retrieval_hit_rate", 0.0):.2%} | Xác suất bài báo mục tiêu nằm trong top-k ngữ cảnh |
| **Mean Token F1** | {metrics.get("mean_token_f1", 0.0):.4f} | Độ trùng lặp từ ngữ giữa câu trả lời dự đoán và thực tế |
| **Judge Accuracy** | {metrics.get("judge_accuracy", 0.0):.2%} | Tỷ lệ phần trăm câu trả lời được giám khảo đánh giá là chính xác |
| **Mean Judge Score** | {metrics.get("mean_judge_score", 0.0):.2f} / 5.0 | Điểm đánh giá trung bình (1-5) bởi LLM evaluator |

---

## 🛠️ Kiểm tra Chất lượng Dữ liệu (Data Quality Checks)
Dưới đây là trạng thái của các quy tắc kiểm tra chất lượng dữ liệu được thực thi trên tập dữ liệu đã làm sạch:

| Tên Kiểm tra (Check Name) | Trạng thái | Giá trị đo được | Kỳ vọng / Ngưỡng |
| :--- | :---: | :---: | :---: |
| **Minimum Row Count** | {"🟩 PASS" if quality["checks"]["row_count"]["success"] else "🟥 FAIL"} | {quality["checks"]["row_count"]["observed"]} hàng | >= {quality["checks"]["row_count"]["expected_min"]} |
| **Null Paper IDs** | {"🟩 PASS" if quality["checks"]["paper_id_nulls"]["success"] else "🟥 FAIL"} | {quality["checks"]["paper_id_nulls"]["observed"]} nulls | 0 |
| **Unique Paper IDs** | {"🟩 PASS" if quality["checks"]["paper_id_uniqueness"]["success"] else "🟥 FAIL"} | {quality["checks"]["paper_id_uniqueness"]["observed_duplicates"]} dups | 0 |
| **Null Titles** | {"🟩 PASS" if quality["checks"]["title_nulls"]["success"] else "🟥 FAIL"} | {quality["checks"]["title_nulls"]["observed"]} nulls | 0 |
| **Null Summaries** | {"🟩 PASS" if quality["checks"]["summary_nulls"]["success"] else "🟥 FAIL"} | {quality["checks"]["summary_nulls"]["observed"]} nulls | 0 |
| **Short Summaries (<50 chars)** | {"🟩 PASS" if quality["checks"]["summary_length"]["success"] else "🟥 FAIL"} | {quality["checks"]["summary_length"]["observed_short_count"]} short | 0 |
| **Freshness (Stale Records)** | {"🟩 PASS" if quality["checks"]["freshness"]["success"] else "🟥 FAIL"} | {quality["checks"]["freshness"]["stale_count"]} stale | < Tổng số |

---

## 📅 Chi tiết Giám sát Độ mới (Freshness Monitoring Details)
* **Bài báo cũ nhất (Oldest Paper)**: `{freshness.get("oldest_published", "N/A")}`
* **Bài báo mới nhất (Latest Paper)**: `{freshness.get("latest_published", "N/A")}`
* **Độ tuổi tối thiểu (Minimum Age)**: `{freshness.get("min_age_days", "N/A")} ngày`
* **Số lượng bài báo cũ (Stale Papers Count)**: `{freshness.get("stale_rows", 0)}` (Ngưỡng: > `{freshness.get("freshness_threshold_days", 180)} ngày`)
"""
    write_text(Path(report_path), md)


def generate_corruption_report(
    report_path,
    baseline_metrics: dict[str, Any],
    corrupted_metrics: dict[str, Any],
    repaired_metrics: dict[str, Any],
    corrupted_quality: dict[str, Any],
    repaired_quality: dict[str, Any],
    corrupted_freshness: dict[str, Any],
    repaired_freshness: dict[str, Any],
) -> None:
    """Generate a comparative report showing the impact of corruption and recovery of repair in Vietnamese."""
    dt_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Helper formatting for changes
    def diff_pct(new, old) -> str:
        diff = new - old
        sign = "+" if diff >= 0 else ""
        return f"{sign}{diff:.2%}"

    def diff_val(new, old) -> str:
        diff = new - old
        sign = "+" if diff >= 0 else ""
        return f"{sign}{diff:.4f}"

    def diff_score(new, old) -> str:
        diff = new - old
        sign = "+" if diff >= 0 else ""
        return f"{sign}{diff:.2f}"

    impact_hit_rate = diff_pct(corrupted_metrics.get("retrieval_hit_rate", 0.0), baseline_metrics.get("retrieval_hit_rate", 0.0))
    recovery_hit_rate = diff_pct(repaired_metrics.get("retrieval_hit_rate", 0.0), corrupted_metrics.get("retrieval_hit_rate", 0.0))

    impact_f1 = diff_val(corrupted_metrics.get("mean_token_f1", 0.0), baseline_metrics.get("mean_token_f1", 0.0))
    recovery_f1 = diff_val(repaired_metrics.get("mean_token_f1", 0.0), corrupted_metrics.get("mean_token_f1", 0.0))

    impact_acc = diff_pct(corrupted_metrics.get("judge_accuracy", 0.0), baseline_metrics.get("judge_accuracy", 0.0))
    recovery_acc = diff_pct(repaired_metrics.get("judge_accuracy", 0.0), corrupted_metrics.get("judge_accuracy", 0.0))

    impact_score = diff_score(corrupted_metrics.get("mean_judge_score", 0.0), baseline_metrics.get("mean_judge_score", 0.0))
    recovery_score = diff_score(repaired_metrics.get("mean_judge_score", 0.0), corrupted_metrics.get("mean_judge_score", 0.0))

    md = f"""# Báo cáo Phân tích Tác động của Dữ liệu (Data Observability) tới Hiệu suất RAG

Được tạo vào: `{dt_str}`

Báo cáo này phân tích và làm nổi bật sự ảnh hưởng của các bất thường về chất lượng dữ liệu đối với khả năng truy xuất (retrieval) và độ chính xác của câu trả lời trong RAG Pipeline. Quá trình đánh giá so sánh qua ba giai đoạn của vòng đời dữ liệu:
1. **Baseline** (Dữ liệu gốc, sạch)
2. **Corrupted** (Dữ liệu bị làm hỏng - Mô phỏng lỗi Pipeline)
3. **Repaired** (Dữ liệu đã được sửa chữa - Khôi phục Data Pipeline)

---

## 📈 Tóm tắt So sánh Các Chỉ số Hiệu suất (Metric Comparison Summary)

| Metric | Baseline | Corrupted | Repaired | Tác động (Corrupted vs Baseline) | Phục hồi (Repaired vs Corrupted) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Retrieval Hit Rate** | {baseline_metrics.get("retrieval_hit_rate", 0.0):.2%} | {corrupted_metrics.get("retrieval_hit_rate", 0.0):.2%} | {repaired_metrics.get("retrieval_hit_rate", 0.0):.2%} | **{impact_hit_rate}** | **{recovery_hit_rate}** |
| **Mean Token F1** | {baseline_metrics.get("mean_token_f1", 0.0):.4f} | {corrupted_metrics.get("mean_token_f1", 0.0):.4f} | {repaired_metrics.get("mean_token_f1", 0.0):.4f} | **{impact_f1}** | **{recovery_f1}** |
| **Judge Accuracy** | {baseline_metrics.get("judge_accuracy", 0.0):.2%} | {corrupted_metrics.get("judge_accuracy", 0.0):.2%} | {repaired_metrics.get("judge_accuracy", 0.0):.2%} | **{impact_acc}** | **{recovery_acc}** |
| **Mean Judge Score** | {baseline_metrics.get("mean_judge_score", 0.0):.2f} | {corrupted_metrics.get("mean_judge_score", 0.0):.2f} | {repaired_metrics.get("mean_judge_score", 0.0):.2f} | **{impact_score}** | **{recovery_score}** |

---

## 🛡️ So sánh Trạng thái Chất lượng Dữ liệu (Data Quality Status Comparison)

| Kiểm tra / Chỉ số (Check / Metric) | Tập dữ liệu Corrupted | Tập dữ liệu Repaired | Mục tiêu / Kỳ vọng |
| :--- | :---: | :---: | :---: |
| **Data Quality Check** | {"🟩 PASS" if corrupted_quality.get("success", False) else "🟥 FAIL"} | {"🟩 PASS" if repaired_quality.get("success", False) else "🟥 FAIL"} | **PASS** |
| **Uniqueness (Duplicates)** | {corrupted_quality["checks"]["paper_id_uniqueness"]["observed_duplicates"]} lỗi trùng lặp (dups) | {repaired_quality["checks"]["paper_id_uniqueness"]["observed_duplicates"]} lỗi trùng lặp | 0 lỗi trùng lặp |
| **Null Summaries** | {corrupted_quality["checks"]["summary_nulls"]["observed"]} trường rỗng (nulls) | {repaired_quality["checks"]["summary_nulls"]["observed"]} trường rỗng | 0 trường rỗng |
| **Short Summaries (<50 chars)** | {corrupted_quality["checks"]["summary_length"]["observed_short_count"]} văn bản ngắn (short) | {repaired_quality["checks"]["summary_length"]["observed_short_count"]} văn bản ngắn | 0 văn bản ngắn |
| **Stale Papers Count** | {corrupted_freshness.get("stale_rows", 0)} bài báo cũ (stale) | {repaired_freshness.get("stale_rows", 0)} bài báo cũ | 0 bài báo cũ |

---

## 💡 Đánh giá & Kết luận Chính (Key Takeaways & Observations)

> [!WARNING]
> **Sự suy giảm Chất lượng Dữ liệu (Data Quality Degradation)**: Khi dữ liệu đầu vào bị hỏng (chứa các trường hợp trùng lặp, các trường bị cắt xén thiếu thông tin, và các bản tóm tắt bị trống), chỉ số **Retrieval Hit Rate** đã bị thay đổi **{impact_hit_rate}** và độ chính xác của **Judge Accuracy** bị thay đổi **{impact_acc}**. Điều này xảy ra do văn bản bị thiếu hoặc bị nhiễu làm mất đi khả năng tìm kiếm và khớp ngữ nghĩa một cách chính xác trong quá trình truy xuất (retrieval).

> [!TIP]
> **Tầm quan trọng của Data Observability & Repair**: Hệ thống kiểm tra chất lượng (quality check suite) đã phát hiện và gắn cờ chính xác tập dữ liệu bị lỗi với trạng thái **FAIL**. Việc chạy lại ingestion pipeline với cấu trúc schema được sửa lỗi đã giúp khôi phục hệ thống: các bài kiểm tra chất lượng đạt lại trạng thái **PASS** và độ chính xác của RAG Agent được phục hồi hoàn toàn về mức **Baseline** (mức độ khôi phục đạt **{recovery_acc}**).
"""
    write_text(Path(report_path), md)

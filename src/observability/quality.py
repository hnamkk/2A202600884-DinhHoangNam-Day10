from __future__ import annotations

from typing import Any

import pandas as pd

from core.config import Settings


from pathlib import Path
from core.utils import write_json


def run_data_quality_checks(df: pd.DataFrame, settings: Settings, report_name: str) -> dict[str, Any]:
    """Execute standard data quality checks on the DataFrame and save results."""
    total_rows = len(df)
    
    # 1. Row count check
    min_rows = 5
    row_count_ok = total_rows >= min_rows

    # 2. Check paper_id null and uniqueness
    paper_id_series = df["paper_id"].astype(str).str.strip()
    null_paper_ids = int((paper_id_series == "").sum() + df["paper_id"].isna().sum())
    dup_paper_ids = int(df["paper_id"].duplicated().sum())
    paper_id_ok = (null_paper_ids == 0) and (dup_paper_ids == 0)

    # 3. Check title null
    title_series = df["title"].astype(str).str.strip()
    null_titles = int((title_series == "").sum() + df["title"].isna().sum())
    title_ok = null_titles == 0

    # 4. Check summary length and null
    summary_series = df["summary"].astype(str).str.strip()
    null_summaries = int((summary_series == "").sum() + df["summary"].isna().sum())
    short_summaries = int((summary_series.str.len() < 50).sum())
    summary_ok = (null_summaries == 0) and (short_summaries == 0)

    # 5. Freshness check: count stale rows based on age_days threshold
    stale_rows = int((df["age_days"] > settings.freshness_threshold_days).sum()) if "age_days" in df.columns else 0
    freshness_ok = stale_rows < total_rows if total_rows > 0 else False

    # Aggregate success status
    all_passed = bool(row_count_ok and paper_id_ok and title_ok and summary_ok and (null_summaries == 0))

    report = {
        "report_name": report_name,
        "success": all_passed,
        "checks": {
            "row_count": {
                "success": row_count_ok,
                "observed": total_rows,
                "expected_min": min_rows
            },
            "paper_id_nulls": {
                "success": null_paper_ids == 0,
                "observed": null_paper_ids
            },
            "paper_id_uniqueness": {
                "success": dup_paper_ids == 0,
                "observed_duplicates": dup_paper_ids
            },
            "title_nulls": {
                "success": null_titles == 0,
                "observed": null_titles
            },
            "summary_nulls": {
                "success": null_summaries == 0,
                "observed": null_summaries
            },
            "summary_length": {
                "success": short_summaries == 0,
                "observed_short_count": short_summaries
            },
            "freshness": {
                "success": freshness_ok,
                "stale_count": stale_rows,
                "threshold_days": settings.freshness_threshold_days
            }
        }
    }

    report_path = Path(settings.paths.quality_dir) / f"{report_name}.json"
    write_json(report_path, report)
    return report


def build_freshness_report(df: pd.DataFrame, settings: Settings, report_path) -> dict[str, Any]:
    """Compile and output freshness metrics from the DataFrame."""
    total_rows = len(df)
    
    if total_rows == 0:
        report = {
            "latest_published": "N/A",
            "oldest_published": "N/A",
            "stale_rows": 0,
            "total_rows": 0,
            "is_fresh": False,
            "message": "Empty corpus."
        }
        write_json(Path(report_path), report)
        return report

    # Find latest and oldest dates
    latest_published = str(df["published"].max())
    oldest_published = str(df["published"].min())

    # Count stale rows where age_days exceeds threshold
    stale_rows = int((df["age_days"] > settings.freshness_threshold_days).sum())

    # Corpus is fresh if we have at least one paper within threshold
    min_age = int(df["age_days"].min())
    is_fresh = min_age <= settings.freshness_threshold_days

    report = {
        "latest_published": latest_published,
        "oldest_published": oldest_published,
        "stale_rows": stale_rows,
        "total_rows": total_rows,
        "is_fresh": bool(is_fresh),
        "min_age_days": min_age,
        "freshness_threshold_days": settings.freshness_threshold_days
    }

    write_json(Path(report_path), report)
    return report


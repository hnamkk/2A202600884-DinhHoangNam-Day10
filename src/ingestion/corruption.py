from __future__ import annotations

import pandas as pd


from pathlib import Path
from core.utils import write_json


def corrupt_clean_dataframe(df: pd.DataFrame, output_log_path) -> pd.DataFrame:
    """Simulate various forms of data corruption on a cleaned DataFrame for testing."""
    if df.empty:
        raise ValueError("Cannot corrupt an empty DataFrame.")
        
    cdf = df.copy()

    # 1. Drop top 20% latest records
    num_to_drop = max(1, int(len(cdf) * 0.20))
    dropped_papers = cdf.head(num_to_drop)["paper_id"].tolist()
    cdf = cdf.iloc[num_to_drop:].copy().reset_index(drop=True)

    blank_summaries = []
    noisy_papers = []
    truncated_titles = []
    stale_papers = []
    duplicate_papers = []

    # 2. Blank summary for the first record
    if len(cdf) > 0:
        paper_id = cdf.at[0, "paper_id"]
        cdf.at[0, "summary"] = ""
        blank_summaries.append(paper_id)

    # 3. Inject noise/garbage text into summary of the second record
    if len(cdf) > 1:
        paper_id = cdf.at[1, "paper_id"]
        cdf.at[1, "summary"] = cdf.at[1, "summary"] + " [CORRUPTED_ERROR_NOISE_REDUNDANT_TEXT_ABCXYZ]"
        noisy_papers.append(paper_id)

    # 4. Truncate title of the third record
    if len(cdf) > 2:
        paper_id = cdf.at[2, "paper_id"]
        cdf.at[2, "title"] = cdf.at[2, "title"][:15]
        truncated_titles.append(paper_id)

    # 5. Stale date (shift published date to 2010 and increase age_days) on the fourth record
    if len(cdf) > 3:
        paper_id = cdf.at[3, "paper_id"]
        cdf.at[3, "published"] = "2010-01-01"
        cdf.at[3, "age_days"] = 5000
        stale_papers.append(paper_id)

    # 6. Add duplicate rows for the fifth record
    if len(cdf) > 4:
        dup_row = cdf.iloc[[4]]
        cdf = pd.concat([cdf, dup_row], ignore_index=True)
        duplicate_papers.append(dup_row.iloc[0]["paper_id"])

    # 7. Rebuild text_for_embedding to reflect the corrupted fields
    cdf["authors_joined"] = cdf["authors"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
    cdf["categories_joined"] = cdf["categories"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
    cdf["summary_chars"] = cdf["summary"].astype(str).str.len()
    
    cdf["text_for_embedding"] = cdf.apply(
        lambda row: f"Title: {row['title']}\n"
                    f"Authors: {row['authors_joined']}\n"
                    f"Categories: {row['categories_joined']}\n"
                    f"Summary: {row['summary']}",
        axis=1
    )

    # 8. Write log
    log = {
        "dropped_papers": dropped_papers,
        "blank_summaries": blank_summaries,
        "noisy_papers": noisy_papers,
        "truncated_titles": truncated_titles,
        "stale_papers": stale_papers,
        "duplicate_papers": duplicate_papers
    }
    write_json(Path(output_log_path), log)

    return cdf


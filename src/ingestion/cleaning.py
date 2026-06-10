from __future__ import annotations

from datetime import datetime

import pandas as pd

from ingestion.crossref import PaperRecord


def build_clean_dataframe(records: list[PaperRecord], run_date: datetime) -> pd.DataFrame:
    """Clean raw records and build a structured DataFrame ready for indexing and retrieval."""
    if not records:
        return pd.DataFrame(columns=[
            "paper_id", "title", "summary", "authors", "categories", "primary_category",
            "published", "updated", "abs_url", "pdf_url", "comment", "authors_joined",
            "categories_joined", "summary_chars", "text_for_embedding", "age_days"
        ])

    data = []
    for rec in records:
        data.append({
            "paper_id": rec.paper_id.strip() if rec.paper_id else "",
            "title": rec.title.strip() if rec.title else "",
            "summary": rec.summary.strip() if rec.summary else "",
            "authors": rec.authors if rec.authors else [],
            "categories": rec.categories if rec.categories else [],
            "primary_category": rec.primary_category.strip() if rec.primary_category else "",
            "published": rec.published.strip() if rec.published else "",
            "updated": rec.updated.strip() if rec.updated else "",
            "abs_url": rec.abs_url.strip() if rec.abs_url else "",
            "pdf_url": rec.pdf_url.strip() if rec.pdf_url else "",
            "comment": rec.comment.strip() if rec.comment else "",
        })

    df = pd.DataFrame(data)

    # Filter out invalid or incomplete records (bad rows)
    df = df[df["paper_id"].astype(str).str.strip() != ""]
    df = df[df["title"].astype(str).str.strip() != ""]
    df = df[df["summary"].astype(str).str.strip() != ""]
    df = df[df["summary"].astype(str).str.len() > 10]

    if df.empty:
        return pd.DataFrame(columns=[
            "paper_id", "title", "summary", "authors", "categories", "primary_category",
            "published", "updated", "abs_url", "pdf_url", "comment", "authors_joined",
            "categories_joined", "summary_chars", "text_for_embedding", "age_days"
        ])

    # Standardize spaces in title and summary
    df["title"] = df["title"].apply(lambda x: re.sub(r"\s+", " ", str(x)).strip() if pd.notna(x) else "")
    df["summary"] = df["summary"].apply(lambda x: re.sub(r"\s+", " ", str(x)).strip() if pd.notna(x) else "")

    # Parse publication/updated dates and calculate age_days
    published_dt = pd.to_datetime(df["published"], errors="coerce")
    run_date_naive = run_date.replace(tzinfo=None)
    df["age_days"] = (run_date_naive - published_dt.dt.tz_localize(None)).dt.days
    df["age_days"] = df["age_days"].fillna(365).astype(int)

    # Create helper columns
    df["authors_joined"] = df["authors"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
    df["categories_joined"] = df["categories"].apply(lambda x: ", ".join(x) if isinstance(x, list) else str(x))
    df["summary_chars"] = df["summary"].astype(str).str.len()
    
    # Generate text_for_embedding with a structured template
    df["text_for_embedding"] = df.apply(
        lambda row: f"Title: {row['title']}\n"
                    f"Authors: {row['authors_joined']}\n"
                    f"Categories: {row['categories_joined']}\n"
                    f"Summary: {row['summary']}",
        axis=1
    )

    # Drop duplicates by paper_id and by title
    df = df.drop_duplicates(subset=["paper_id"])
    df = df.drop_duplicates(subset=["title"])

    # Sort descending by publication date
    df = df.sort_values(by="published", ascending=False)
    df = df.reset_index(drop=True)

    return df


import re


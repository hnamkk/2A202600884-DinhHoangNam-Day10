from __future__ import annotations

from typing import Any

import pandas as pd


from core.utils import write_json, first_sentence


def build_test_set(df: pd.DataFrame, output_path) -> list[dict[str, Any]]:
    """Build a standardized evaluation test set from a cleaned DataFrame and save to output_path."""
    if df.empty:
        raise ValueError("Cannot build test set from an empty DataFrame.")

    # Select up to 6 papers from the dataframe to generate questions
    sample_size = min(6, len(df))
    papers = df.head(sample_size).to_dict(orient="records")
    
    test_set: list[dict[str, Any]] = []
    question_counter = 1

    for row in papers:
        title = row["title"]
        paper_id = row["paper_id"]
        
        # 1. Summary Question
        test_set.append({
            "id": f"q_{question_counter:03d}",
            "question_type": "summary",
            "question": f"What is the summary of the paper '{title}'?",
            "ground_truth": first_sentence(row["summary"]),
            "ground_truth_doc_ids": [paper_id]
        })
        question_counter += 1

        # 2. Authors Question
        test_set.append({
            "id": f"q_{question_counter:03d}",
            "question_type": "authors",
            "question": f"Who authored the paper '{title}'?",
            "ground_truth": row["authors_joined"],
            "ground_truth_doc_ids": [paper_id]
        })
        question_counter += 1

        # 3. Date Question
        test_set.append({
            "id": f"q_{question_counter:03d}",
            "question_type": "date",
            "question": f"When was the paper '{title}' published?",
            "ground_truth": row["published"],
            "ground_truth_doc_ids": [paper_id]
        })
        question_counter += 1

        # 4. Categories Question
        test_set.append({
            "id": f"q_{question_counter:03d}",
            "question_type": "categories",
            "question": f"What categories are associated with the paper '{title}'?",
            "ground_truth": row["categories_joined"],
            "ground_truth_doc_ids": [paper_id]
        })
        question_counter += 1

    # Save the test set to the designated path
    from pathlib import Path
    write_json(Path(output_path), test_set)
    return test_set


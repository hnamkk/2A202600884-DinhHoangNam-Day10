from __future__ import annotations


import pandas as pd
from core.config import load_settings
from core.utils import read_json, write_json, write_csv, now_utc
from ingestion.corruption import corrupt_clean_dataframe
from ingestion.crossref import load_raw_records
from ingestion.cleaning import build_clean_dataframe
from retrieval.index import LocalEmbeddingIndex
from evaluation.metrics import evaluate_pipeline
from observability.quality import run_data_quality_checks, build_freshness_report
from observability.reporting import generate_corruption_report
from pathlib import Path


def main() -> None:
    """Execute the data corruption, re-evaluation, data repair, and comparative reporting flow."""
    print("--- Starting Phase 2: Corruption and Repair Flow ---")

    # 1. Load settings
    settings = load_settings()

    # Verify that Phase 1 baseline artifacts exist
    if not settings.paths.clean_json.exists() or not settings.paths.baseline_metrics.exists():
        raise RuntimeError("Baseline clean papers or baseline metrics not found. Please run Phase 1 first.")

    # Load baseline artifacts
    print("Loading baseline clean dataset and metrics...")
    df_clean = pd.DataFrame(read_json(settings.paths.clean_json))
    baseline_metrics = read_json(settings.paths.baseline_metrics)

    # 2. Corrupt clean dataset
    print("Simulating data corruption on clean papers...")
    df_corrupted = corrupt_clean_dataframe(df_clean, settings.paths.corruption_log)
    print(f"Corrupted dataset created with {len(df_corrupted)} rows.")

    # 3. Save corrupted dataset
    write_csv(df_corrupted, settings.paths.corrupted_clean_csv)
    write_json(settings.paths.corrupted_clean_json, df_corrupted.to_dict(orient="records"))
    print(f"Saved corrupted papers to {settings.paths.corrupted_clean_json}")

    # 4. Rebuild index and evaluate on corrupted dataset
    print("Rebuilding Chroma collection with corrupted data...")
    corrupted_index = LocalEmbeddingIndex.build(df_corrupted, settings, settings.paths.corrupted_embeddings_json)

    print("Evaluating RAG agent on corrupted data...")
    corrupted_bundle = evaluate_pipeline(
        settings=settings,
        index=corrupted_index,
        test_set_path=settings.paths.eval_testset,
        metrics_output_path=settings.paths.corrupted_metrics,
        answers_output_path=settings.paths.corrupted_answers
    )
    print("Corrupted Evaluation Metrics:")
    for k, v in corrupted_bundle.summary.items():
        if k != "ragas":
            print(f"  - {k}: {v}")

    # 5. Run quality and freshness checks on corrupted data
    print("Running observability checks on corrupted data...")
    corrupted_quality = run_data_quality_checks(df_corrupted, settings, "corrupted_quality")
    corrupted_freshness_path = settings.paths.quality_dir / "freshness_report_corrupted.json"
    corrupted_freshness = build_freshness_report(df_corrupted, settings, corrupted_freshness_path)

    # 6. Repair data (by re-cleaning the raw cached response)
    print("Repairing data quality issues (re-fetching/re-cleaning raw records)...")
    raw_records = load_raw_records(settings.paths.raw_records_json)
    df_repaired = build_clean_dataframe(raw_records, now_utc())
    
    # Save repaired dataset
    write_csv(df_repaired, settings.paths.repaired_clean_csv)
    write_json(settings.paths.repaired_clean_json, df_repaired.to_dict(orient="records"))
    print(f"Saved repaired papers with {len(df_repaired)} rows.")

    # 7. Rebuild index and evaluate on repaired dataset
    print("Rebuilding Chroma collection with repaired data...")
    repaired_index = LocalEmbeddingIndex.build(df_repaired, settings, settings.paths.repaired_embeddings_json)

    print("Evaluating RAG agent on repaired data...")
    repaired_bundle = evaluate_pipeline(
        settings=settings,
        index=repaired_index,
        test_set_path=settings.paths.eval_testset,
        metrics_output_path=settings.paths.repaired_metrics,
        answers_output_path=settings.paths.repaired_answers
    )
    print("Repaired Evaluation Metrics:")
    for k, v in repaired_bundle.summary.items():
        if k != "ragas":
            print(f"  - {k}: {v}")

    # Run quality and freshness checks on repaired data
    print("Running observability checks on repaired data...")
    repaired_quality = run_data_quality_checks(df_repaired, settings, "repaired_quality")
    repaired_freshness_path = settings.paths.quality_dir / "freshness_report_repaired.json"
    repaired_freshness = build_freshness_report(df_repaired, settings, repaired_freshness_path)

    # 8. Generate comparative report
    print("Generating final comparative report...")
    generate_corruption_report(
        report_path=settings.paths.comparison_report,
        baseline_metrics=baseline_metrics,
        corrupted_metrics=corrupted_bundle.summary,
        repaired_metrics=repaired_bundle.summary,
        corrupted_quality=corrupted_quality,
        repaired_quality=repaired_quality,
        corrupted_freshness=corrupted_freshness,
        repaired_freshness=repaired_freshness
    )
    print(f"--- Comparative report written to {settings.paths.comparison_report} ---")
    print("--- Phase 2: Completed Successfully ---")


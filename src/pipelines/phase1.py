from __future__ import annotations


from core.config import load_settings
from core.utils import now_utc, write_csv, write_json, read_json
from ingestion.crossref import fetch_source_records, load_raw_records
from ingestion.cleaning import build_clean_dataframe
from retrieval.index import LocalEmbeddingIndex
from evaluation.testset import build_test_set
from evaluation.metrics import evaluate_pipeline
from observability.quality import run_data_quality_checks, build_freshness_report
from observability.reporting import generate_phase1_report
from retrieval.agent import build_agent, run_agent_question
from pathlib import Path


def main() -> None:
    """Execute baseline data pipeline, indexing, evaluation, quality monitoring, and reporting."""
    print("--- Starting Phase 1: Baseline Pipeline ---")
    
    # 1. Load settings
    settings = load_settings()
    
    # 2. Ingestion
    if settings.refresh_source or not settings.paths.raw_records_json.exists():
        print("Fetching fresh records from Crossref API...")
        records = fetch_source_records(settings)
    else:
        print("Loading cached raw records...")
        records = load_raw_records(settings.paths.raw_records_json)
        
    print(f"Fetched/Loaded {len(records)} raw records.")

    # 3. Clean data
    run_date = now_utc()
    df = build_clean_dataframe(records, run_date)
    print(f"Cleaned data contains {len(df)} papers.")

    # 4. Save clean CSV/JSON
    write_csv(df, settings.paths.clean_csv)
    write_json(settings.paths.clean_json, df.to_dict(orient="records"))
    print(f"Saved cleaned papers to {settings.paths.clean_json}")

    # 5. Build Chroma Index
    print("Indexing papers into ChromaDB...")
    index = LocalEmbeddingIndex.build(df, settings, settings.paths.embeddings_json)

    # 6. Evaluation test set
    if settings.refresh_test_set or not settings.paths.eval_testset.exists():
        print("Generating evaluation test set...")
        test_set = build_test_set(df, settings.paths.eval_testset)
    else:
        print("Loading existing test set...")
        test_set = read_json(settings.paths.eval_testset)
    print(f"Evaluation test set has {len(test_set)} questions.")

    # 7. Evaluate
    print("Evaluating baseline RAG agent...")
    eval_bundle = evaluate_pipeline(
        settings=settings,
        index=index,
        test_set_path=settings.paths.eval_testset,
        metrics_output_path=settings.paths.baseline_metrics,
        answers_output_path=settings.paths.baseline_answers
    )
    print("Baseline Evaluation Metrics:")
    for k, v in eval_bundle.summary.items():
        if k != "ragas":
            print(f"  - {k}: {v}")

    # 8. Data Quality & Freshness checks
    print("Running baseline observability checks...")
    quality = run_data_quality_checks(df, settings, "baseline_quality")
    freshness = build_freshness_report(df, settings, settings.paths.freshness_report)

    # 9. Markdown report
    source_summary = {
        "api": settings.source_api,
        "query": settings.source_query,
        "filter": settings.source_filter,
        "raw_count": len(records),
        "clean_count": len(df)
    }
    print("Generating baseline report...")
    generate_phase1_report(
        settings.paths.baseline_report,
        source_summary=source_summary,
        metrics=eval_bundle.summary,
        quality=quality,
        freshness=freshness
    )

    # 10. Optional demo agent
    print("Running brief RAG agent demo...")
    if not df.empty:
        try:
            agent = build_agent(settings, index)
            demo_q = f"What is the summary of the paper '{df.at[0, 'title']}'?"
            print(f"  - Demo Question: {demo_q}")
            ans = run_agent_question(agent, demo_q)
            print(f"  - Agent Response: {ans}")
            
            # Save demo response
            write_json(settings.paths.demo_answers, {"question": demo_q, "answer": ans})
        except Exception as e:
            print(f"Agent demo failed to run: {e}")

    print("--- Phase 1: Completed Successfully ---")


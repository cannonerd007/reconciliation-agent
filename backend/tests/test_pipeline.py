import pandas as pd
import pytest
from app.schemas.reconciliation import MatchStage, MatchStatus, ReconciliationConfig
from app.services.deterministic_matcher import DeterministicMatcher
from app.services.fuzzy_matcher import FuzzyMatcher
from app.services.ingestion import IngestionService
from app.services.llm_reasoning import LLMReasoningEngine
from app.services.reconciler import ReconciliationPipeline


def test_ingestion_infer_column_mapping():
    cols = ["Invoice_ID", "Customer Name", "Total Amount", "Txn Date"]
    mapping = IngestionService.infer_column_mapping(cols)
    assert mapping["id"] == "Invoice_ID"
    assert mapping["name"] == "Customer Name"
    assert mapping["amount"] == "Total Amount"
    assert mapping["date"] == "Txn Date"


def test_deterministic_matcher():
    rec_a = [
        {"id": "INV-100", "name": "Acme Corp", "amount": 500.0},
        {"id": "INV-101", "name": "Beta LLC", "amount": 250.0},
    ]
    rec_b = [
        {"id": "INV-100", "name": "Acme Corporation", "amount": 500.0},
        {"id": "TXN-999", "name": "Beta LLC", "amount": 250.0},
    ]
    results, matched_a, matched_b = DeterministicMatcher.match(
        rec_a, rec_b, id_col_a="id", id_col_b="id", name_col_a="name", name_col_b="name", amount_col_a="amount", amount_col_b="amount"
    )

    # Primary key match for INV-100
    # Composite match for Beta LLC ($250.0 + Beta LLC)
    assert len(results) == 2
    assert results[0].match_stage == MatchStage.DETERMINISTIC
    assert results[0].confidence_score == 1.0
    assert 0 in matched_a and 1 in matched_a
    assert 0 in matched_b and 1 in matched_b


def test_fuzzy_matcher_similarity():
    sim, algo = FuzzyMatcher.calculate_string_similarity("Acme Corp Inc", "Acme Corporation")
    assert sim > 0.80
    assert algo in ["JARO_WINKLER", "TOKEN_SORT_RATIO"]

    score, disc = FuzzyMatcher.calculate_amount_similarity(100.0, 100.5, tolerance_percent=0.01, tolerance_fixed=1.0)
    assert score > 0.90
    assert disc is not None
    assert disc.severity == "LOW"


def test_llm_reasoning_fallback():
    engine = LLMReasoningEngine(api_key=None)
    rec_a = {"name": "Wayne Enterprises Consulting", "amount": 8400.0}
    rec_b = {"name": "W. E. Svcs", "amount": 8395.0}

    # Dummy initial trace
    from app.schemas.reconciliation import ExplainabilityTrace
    dummy_trace = ExplainabilityTrace(
        logic_path="TestPath",
        summary_text="Initial test trace",
        matched_fields=[],
        discrepancies=[],
    )

    result = engine.evaluate_pair(rec_a, rec_b, initial_score=0.65, initial_trace=dummy_trace)
    assert result.match_stage == MatchStage.LLM_REASONING
    assert result.explainability.llm_reasoning is not None
    assert result.explainability.llm_reasoning.decision in ["MATCH", "LIKELY_MATCH", "NO_MATCH"]


def test_full_pipeline():
    df_a = pd.DataFrame([
        {"inv_no": "INV-1", "client": "Global Corp", "val": 1000.0, "dt": "2024-01-01"},
        {"inv_no": "INV-2", "client": "Apex Tech", "val": 500.0, "dt": "2024-01-02"},
        {"inv_no": "INV-3", "client": "Omega Logistics", "val": 2500.0, "dt": "2024-01-05"},
    ])
    df_b = pd.DataFrame([
        {"inv_no": "INV-1", "payee": "Global Corp", "val": 1000.0, "dt": "2024-01-01"},  # Exact Primary Key
        {"inv_no": "BANK-2", "payee": "Apex Technologies", "val": 500.0, "dt": "2024-01-02"},  # Composite / Fuzzy match
        {"inv_no": "BANK-9", "payee": "Unrelated LLC", "val": 99.0, "dt": "2024-01-20"},  # Unmatched
    ])

    pipeline = ReconciliationPipeline()
    response = pipeline.run(df_a, df_b)

    assert response.summary.total_source_a == 3
    assert response.summary.total_source_b == 3
    assert response.summary.exact_matches >= 1
    assert len(response.results) >= 2
    assert len(response.unmatched_records_a) == 1
    assert len(response.unmatched_records_b) == 1

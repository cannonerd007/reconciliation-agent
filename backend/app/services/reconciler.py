import datetime
import uuid
from typing import Any, Dict, List, Optional
import pandas as pd
from app.schemas.reconciliation import (
    ColumnMapping,
    MatchStage,
    MatchStatus,
    ReconciliationConfig,
    ReconciliationJobResponse,
    ReconciliationJobSummary,
    ReconciliationPairResult,
)
from app.services.deterministic_matcher import DeterministicMatcher
from app.services.fuzzy_matcher import FuzzyMatcher
from app.services.ingestion import IngestionService
from app.services.llm_reasoning import LLMReasoningEngine


class ReconciliationPipeline:
    """Linear pipeline orchestrating Ingestion -> Deterministic -> Fuzzy -> LLM -> Scoring/Explainability."""

    def __init__(self, config: Optional[ReconciliationConfig] = None):
        self.config = config or ReconciliationConfig()
        self.llm_engine = LLMReasoningEngine()

    def run(
        self,
        df_a: pd.DataFrame,
        df_b: pd.DataFrame,
        mapping_override: Optional[ColumnMapping] = None,
    ) -> ReconciliationJobResponse:
        job_id = f"job_{uuid.uuid4().hex[:12]}"
        created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()

        records_a = IngestionService.dataframe_to_records(df_a)
        records_b = IngestionService.dataframe_to_records(df_b)

        cols_a = list(df_a.columns)
        cols_b = list(df_b.columns)

        # 1. Infer or apply column mapping
        inferred_a = IngestionService.infer_column_mapping(cols_a)
        inferred_b = IngestionService.infer_column_mapping(cols_b)

        id_col_a = mapping_override.id_field_a if mapping_override and mapping_override.id_field_a else inferred_a.get("id")
        id_col_b = mapping_override.id_field_b if mapping_override and mapping_override.id_field_b else inferred_b.get("id")

        name_col_a = mapping_override.name_field_a if mapping_override and mapping_override.name_field_a else inferred_a.get("name")
        name_col_b = mapping_override.name_field_b if mapping_override and mapping_override.name_field_b else inferred_b.get("name")

        amount_col_a = mapping_override.amount_field_a if mapping_override and mapping_override.amount_field_a else inferred_a.get("amount")
        amount_col_b = mapping_override.amount_field_b if mapping_override and mapping_override.amount_field_b else inferred_b.get("amount")

        date_col_a = mapping_override.date_field_a if mapping_override and mapping_override.date_field_a else inferred_a.get("date")
        date_col_b = mapping_override.date_field_b if mapping_override and mapping_override.date_field_b else inferred_b.get("date")

        # 2. Stage 1: Deterministic Matcher
        det_results, matched_a_indices, matched_b_indices = DeterministicMatcher.match(
            records_a,
            records_b,
            id_col_a=id_col_a,
            id_col_b=id_col_b,
            name_col_a=name_col_a,
            name_col_b=name_col_b,
            amount_col_a=amount_col_a,
            amount_col_b=amount_col_b,
        )

        # Build list of remaining unmatched records
        unmatched_a = [(idx, rec) for idx, rec in enumerate(records_a) if idx not in matched_a_indices]
        unmatched_b = [(idx, rec) for idx, rec in enumerate(records_b) if idx not in matched_b_indices]

        # 3. Stage 2: Fuzzy Matcher
        fuzzy_results, ambiguous_pairs, fuzzy_a_indices, fuzzy_b_indices = FuzzyMatcher.match_candidates(
            unmatched_a=unmatched_a,
            unmatched_b=unmatched_b,
            name_col_a=name_col_a,
            name_col_b=name_col_b,
            amount_col_a=amount_col_a,
            amount_col_b=amount_col_b,
            date_col_a=date_col_a,
            date_col_b=date_col_b,
            config=self.config,
        )

        matched_a_indices.update(fuzzy_a_indices)
        matched_b_indices.update(fuzzy_b_indices)

        # 4. Stage 3: LLM Reasoning Engine for ambiguous pairs
        llm_results: List[ReconciliationPairResult] = []
        for rec_a, rec_b, initial_score, trace in ambiguous_pairs:
            idx_a = get_record_idx(records_a, rec_a)
            idx_b = get_record_idx(records_b, rec_b)

            if idx_a in matched_a_indices or idx_b in matched_b_indices:
                continue

            pair_res = self.llm_engine.evaluate_pair(rec_a, rec_b, initial_score, trace)
            llm_results.append(pair_res)

            if pair_res.status in [MatchStatus.MATCHED, MatchStatus.FLAGGED_REVIEW]:
                matched_a_indices.add(idx_a)
                matched_b_indices.add(idx_b)

        # 5. Collect final results and unmatched lists
        all_results = det_results + fuzzy_results + llm_results

        final_unmatched_a = [rec for idx, rec in enumerate(records_a) if idx not in matched_a_indices]
        final_unmatched_b = [rec for idx, rec in enumerate(records_b) if idx not in matched_b_indices]

        # 6. Build summary metrics
        exact_count = len(det_results)
        fuzzy_count = len(fuzzy_results)
        llm_count = len([r for r in llm_results if r.status == MatchStatus.MATCHED])
        flagged_count = len([r for r in llm_results if r.status == MatchStatus.FLAGGED_REVIEW])

        total_matched = exact_count + fuzzy_count + llm_count
        total_records_max = max(len(records_a), len(records_b))
        recon_rate = round((total_matched / total_records_max * 100.0), 2) if total_records_max > 0 else 0.0

        summary = ReconciliationJobSummary(
            total_source_a=len(records_a),
            total_source_b=len(records_b),
            exact_matches=exact_count,
            fuzzy_matches=fuzzy_count,
            llm_verified_matches=llm_count,
            flagged_for_review=flagged_count,
            unmatched_source_a=len(final_unmatched_a),
            unmatched_source_b=len(final_unmatched_b),
            reconciliation_rate_percent=recon_rate,
        )

        return ReconciliationJobResponse(
            job_id=job_id,
            created_at=created_at,
            summary=summary,
            results=all_results,
            unmatched_records_a=final_unmatched_a,
            unmatched_records_b=final_unmatched_b,
        )


def get_record_idx(records: List[Dict[str, Any]], target: Dict[str, Any]) -> int:
    for idx, r in enumerate(records):
        if r is target or r == target:
            return idx
    return -1

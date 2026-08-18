import uuid
from typing import Any, Dict, List, Set, Tuple
from app.schemas.reconciliation import (
    ExplainabilityTrace,
    FieldMatch,
    MatchStage,
    MatchStatus,
    ReconciliationPairResult,
)


class DeterministicMatcher:
    """Stage 1: Fast exact matching via single-field or composite keys."""

    @staticmethod
    def match(
        records_a: List[Dict[str, Any]],
        records_b: List[Dict[str, Any]],
        id_col_a: str,
        id_col_b: str,
        name_col_a: str = None,
        name_col_b: str = None,
        amount_col_a: str = None,
        amount_col_b: str = None,
    ) -> Tuple[List[ReconciliationPairResult], Set[int], Set[int]]:
        """
        Executes deterministic exact matching.
        Returns:
            - matched_results: List of ReconciliationPairResult
            - matched_indices_a: Set of indices in records_a that matched
            - matched_indices_b: Set of indices in records_b that matched
        """
        matched_results: List[ReconciliationPairResult] = []
        matched_indices_a: Set[int] = set()
        matched_indices_b: Set[int] = set()

        # Step 1: Index records_b by primary key if id columns provided
        if id_col_a and id_col_b:
            b_by_id: Dict[str, List[Tuple[int, Dict[str, Any]]]] = {}
            for idx_b, rec_b in enumerate(records_b):
                val_b = rec_b.get(id_col_b)
                if val_b is not None and str(val_b).strip():
                    key = str(val_b).strip().lower()
                    b_by_id.setdefault(key, []).append((idx_b, rec_b))

            for idx_a, rec_a in enumerate(records_a):
                val_a = rec_a.get(id_col_a)
                if val_a is None or not str(val_a).strip():
                    continue

                key_a = str(val_a).strip().lower()
                if key_a in b_by_id:
                    # Match found
                    for idx_b, rec_b in b_by_id[key_a]:
                        if idx_b in matched_indices_b:
                            continue

                        matched_indices_a.add(idx_a)
                        matched_indices_b.add(idx_b)

                        matched_fields = [
                            FieldMatch(
                                field_a=id_col_a,
                                field_b=id_col_b,
                                match_type="EXACT_PRIMARY_KEY",
                                score=1.0,
                            )
                        ]
                        
                        # Add optional field matches if present
                        if amount_col_a and amount_col_b and rec_a.get(amount_col_a) == rec_b.get(amount_col_b):
                            matched_fields.append(
                                FieldMatch(
                                    field_a=amount_col_a,
                                    field_b=amount_col_b,
                                    match_type="EXACT_NUMERIC",
                                    score=1.0,
                                )
                            )

                        result = ReconciliationPairResult(
                            match_id=f"det_{uuid.uuid4().hex[:8]}",
                            status=MatchStatus.MATCHED,
                            match_stage=MatchStage.DETERMINISTIC,
                            confidence_score=1.0,
                            record_a=rec_a,
                            record_b=rec_b,
                            explainability=ExplainabilityTrace(
                                logic_path=f"DeterministicExactMatch -> PrimaryKey ({id_col_a} == {id_col_b})",
                                summary_text=f"Exact match on primary key '{id_col_a}' ('{rec_a.get(id_col_a)}').",
                                matched_fields=matched_fields,
                                discrepancies=[],
                                llm_reasoning=None,
                            ),
                        )
                        matched_results.append(result)
                        break

        # Step 2: Composite exact match for remaining records (e.g., exact amount + exact name)
        if amount_col_a and amount_col_b and name_col_a and name_col_b:
            b_by_composite: Dict[Tuple[str, str], List[Tuple[int, Dict[str, Any]]]] = {}
            for idx_b, rec_b in enumerate(records_b):
                if idx_b in matched_indices_b:
                    continue
                amt_b = str(rec_b.get(amount_col_b, "")).strip()
                nm_b = str(rec_b.get(name_col_b, "")).strip().lower()
                if amt_b and nm_b:
                    b_by_composite.setdefault((amt_b, nm_b), []).append((idx_b, rec_b))

            for idx_a, rec_a in enumerate(records_a):
                if idx_a in matched_indices_a:
                    continue
                amt_a = str(rec_a.get(amount_col_a, "")).strip()
                nm_a = str(rec_a.get(name_col_a, "")).strip().lower()
                if not (amt_a and nm_a):
                    continue

                comp_key = (amt_a, nm_a)
                if comp_key in b_by_composite:
                    for idx_b, rec_b in b_by_composite[comp_key]:
                        if idx_b in matched_indices_b:
                            continue

                        matched_indices_a.add(idx_a)
                        matched_indices_b.add(idx_b)

                        matched_fields = [
                            FieldMatch(
                                field_a=amount_col_a,
                                field_b=amount_col_b,
                                match_type="EXACT_COMPOSITE_AMOUNT",
                                score=1.0,
                            ),
                            FieldMatch(
                                field_a=name_col_a,
                                field_b=name_col_b,
                                match_type="EXACT_COMPOSITE_NAME",
                                score=1.0,
                            ),
                        ]

                        result = ReconciliationPairResult(
                            match_id=f"det_{uuid.uuid4().hex[:8]}",
                            status=MatchStatus.MATCHED,
                            match_stage=MatchStage.DETERMINISTIC,
                            confidence_score=1.0,
                            record_a=rec_a,
                            record_b=rec_b,
                            explainability=ExplainabilityTrace(
                                logic_path=f"DeterministicExactMatch -> CompositeKey ({amount_col_a}+{name_col_a})",
                                summary_text=f"Exact match on composite key amount (${amt_a}) and name ('{rec_a.get(name_col_a)}').",
                                matched_fields=matched_fields,
                                discrepancies=[],
                                llm_reasoning=None,
                            ),
                        )
                        matched_results.append(result)
                        break

        return matched_results, matched_indices_a, matched_indices_b

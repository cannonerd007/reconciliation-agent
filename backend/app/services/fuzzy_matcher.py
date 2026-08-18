import datetime
import re
import uuid
from typing import Any, Dict, List, Optional, Set, Tuple
from rapidfuzz import distance, fuzz
from app.schemas.reconciliation import (
    Discrepancy,
    ExplainabilityTrace,
    FieldMatch,
    MatchStage,
    MatchStatus,
    ReconciliationConfig,
    ReconciliationPairResult,
    Severity,
)


class FuzzyMatcher:
    """Stage 2: Weighted fuzzy string similarity, amount tolerance, and date proximity matching."""

    @staticmethod
    def calculate_string_similarity(val1: str, val2: str) -> Tuple[float, str]:
        """Calculates Jaro-Winkler and Levenshtein similarity score between two strings."""
        if not val1 or not val2:
            return 0.0, "NO_DATA"

        s1 = str(val1).strip().lower()
        s2 = str(val2).strip().lower()

        if s1 == s2:
            return 1.0, "EXACT_STRING"

        # Jaro-Winkler similarity
        jw_score = distance.JaroWinkler.similarity(s1, s2)
        # Token sort ratio (handles word re-ordering e.g., "Acme Corp" vs "Corp Acme")
        token_score = fuzz.token_sort_ratio(s1, s2) / 100.0

        max_score = max(jw_score, token_score)
        algorithm = "JARO_WINKLER" if jw_score >= token_score else "TOKEN_SORT_RATIO"
        return round(max_score, 4), algorithm

    @staticmethod
    def calculate_amount_similarity(
        amt1: Any, amt2: Any, tolerance_percent: float, tolerance_fixed: float
    ) -> Tuple[float, Optional[Discrepancy]]:
        """Evaluates numeric amount match within absolute/relative tolerance."""
        try:
            val1 = float(str(amt1).replace("$", "").replace(",", "").strip())
            val2 = float(str(amt2).replace("$", "").replace(",", "").strip())
        except (ValueError, TypeError):
            return 0.0, None

        if val1 == val2:
            return 1.0, None

        diff = abs(val1 - val2)
        max_val = max(abs(val1), abs(val2))
        rel_diff = diff / max_val if max_val > 0 else 1.0

        if diff <= tolerance_fixed or rel_diff <= tolerance_percent:
            severity = Severity.LOW
            disc = Discrepancy(
                field="amount",
                val_a=val1,
                val_b=val2,
                severity=severity,
                note=f"Amount variance of ${diff:.2f} within allowed tolerance.",
            )
            # High score for minor tolerance
            return 0.95, disc
        else:
            severity = Severity.HIGH if diff > 100 else Severity.MEDIUM
            disc = Discrepancy(
                field="amount",
                val_a=val1,
                val_b=val2,
                severity=severity,
                note=f"Amount mismatch of ${diff:.2f}.",
            )
            # Penalty for larger diff
            score = max(0.0, 1.0 - (rel_diff * 2))
            return round(score, 4), disc

    @staticmethod
    def calculate_date_similarity(
        date1: Any, date2: Any, tolerance_days: int
    ) -> Tuple[float, Optional[Discrepancy]]:
        """Evaluates date proximity tolerance."""
        if not date1 or not date2:
            return 0.5, None

        try:
            d1 = pd_to_date(date1)
            d2 = pd_to_date(date2)
        except Exception:
            return 0.5, None

        if d1 == d2:
            return 1.0, None

        days_diff = abs((d1 - d2).days)
        if days_diff <= tolerance_days:
            disc = Discrepancy(
                field="date",
                val_a=str(d1.date()),
                val_b=str(d2.date()),
                severity=Severity.LOW,
                note=f"Date difference of {days_diff} day(s) within {tolerance_days}-day window.",
            )
            score = max(0.7, 1.0 - (days_diff * 0.1))
            return round(score, 4), disc
        else:
            disc = Discrepancy(
                field="date",
                val_a=str(d1.date()),
                val_b=str(d2.date()),
                severity=Severity.MEDIUM,
                note=f"Date difference of {days_diff} day(s) exceeds tolerance window.",
            )
            return 0.2, disc

    @classmethod
    def match_candidates(
        cls,
        unmatched_a: List[Tuple[int, Dict[str, Any]]],
        unmatched_b: List[Tuple[int, Dict[str, Any]]],
        name_col_a: Optional[str],
        name_col_b: Optional[str],
        amount_col_a: Optional[str],
        amount_col_b: Optional[str],
        date_col_a: Optional[str],
        date_col_b: Optional[str],
        config: ReconciliationConfig,
    ) -> Tuple[List[ReconciliationPairResult], List[Tuple[Dict[str, Any], Dict[str, Any], float, ExplainabilityTrace]], Set[int], Set[int]]:
        """
        Evaluates unmatched record pairs.
        Returns:
            - fuzzy_matches: Direct fuzzy matches (confidence >= config.fuzzy_threshold)
            - ambiguous_pairs: Candidates for LLM reasoning (llm_trigger_threshold <= confidence < fuzzy_threshold)
            - newly_matched_a: Set of indices in A matched
            - newly_matched_b: Set of indices in B matched
        """
        fuzzy_matches: List[ReconciliationPairResult] = []
        ambiguous_pairs: List[Tuple[Dict[str, Any], Dict[str, Any], float, ExplainabilityTrace]] = []
        newly_matched_a: Set[int] = set()
        newly_matched_b: Set[int] = set()

        for idx_a, rec_a in unmatched_a:
            if idx_a in newly_matched_a:
                continue

            best_candidate = None
            best_score = 0.0
            best_explainability = None
            best_idx_b = None

            for idx_b, rec_b in unmatched_b:
                if idx_b in newly_matched_b:
                    continue

                scores = []
                matched_fields = []
                discrepancies = []

                # Name similarity
                if name_col_a and name_col_b and rec_a.get(name_col_a) and rec_b.get(name_col_b):
                    name_score, algo = cls.calculate_string_similarity(
                        rec_a.get(name_col_a), rec_b.get(name_col_b)
                    )
                    scores.append((name_score, 0.45))  # Weight 45%
                    matched_fields.append(
                        FieldMatch(
                            field_a=name_col_a,
                            field_b=name_col_b,
                            match_type=algo,
                            score=name_score,
                        )
                    )

                # Amount similarity
                if amount_col_a and amount_col_b and rec_a.get(amount_col_a) is not None and rec_b.get(amount_col_b) is not None:
                    amt_score, amt_disc = cls.calculate_amount_similarity(
                        rec_a.get(amount_col_a),
                        rec_b.get(amount_col_b),
                        config.amount_tolerance_percent,
                        config.amount_tolerance_fixed,
                    )
                    scores.append((amt_score, 0.45))  # Weight 45%
                    matched_fields.append(
                        FieldMatch(
                            field_a=amount_col_a,
                            field_b=amount_col_b,
                            match_type="NUMERIC_TOLERANCE",
                            score=amt_score,
                        )
                    )
                    if amt_disc:
                        discrepancies.append(amt_disc)

                # Date similarity
                if date_col_a and date_col_b and rec_a.get(date_col_a) and rec_b.get(date_col_b):
                    dt_score, dt_disc = cls.calculate_date_similarity(
                        rec_a.get(date_col_a), rec_b.get(date_col_b), config.date_tolerance_days
                    )
                    scores.append((dt_score, 0.10))  # Weight 10%
                    matched_fields.append(
                        FieldMatch(
                            field_a=date_col_a,
                            field_b=date_col_b,
                            match_type="DATE_PROXIMITY",
                            score=dt_score,
                        )
                    )
                    if dt_disc:
                        discrepancies.append(dt_disc)

                if not scores:
                    continue

                # Weighted sum
                total_weight = sum(w for _, w in scores)
                weighted_score = sum(s * w for s, w in scores) / total_weight if total_weight > 0 else 0.0
                weighted_score = round(weighted_score, 4)

                if weighted_score > best_score:
                    best_score = weighted_score
                    best_idx_b = idx_b

                    logic_path = f"FuzzyMatch -> WeightedSimilarity (Score: {best_score:.3f})"
                    summary_text = (
                        f"Fuzzy match evaluated with confidence score {best_score:.2f}. "
                        f"Matched {len(matched_fields)} field comparisons."
                    )

                    best_explainability = ExplainabilityTrace(
                        logic_path=logic_path,
                        summary_text=summary_text,
                        matched_fields=matched_fields,
                        discrepancies=discrepancies,
                        llm_reasoning=None,
                    )

            if best_candidate_found(best_score, config.llm_trigger_threshold):
                if best_score >= config.fuzzy_threshold:
                    # High confidence auto-match
                    newly_matched_a.add(idx_a)
                    newly_matched_b.add(best_idx_b)

                    result = ReconciliationPairResult(
                        match_id=f"fuz_{uuid.uuid4().hex[:8]}",
                        status=MatchStatus.MATCHED,
                        match_stage=MatchStage.FUZZY,
                        confidence_score=best_score,
                        record_a=rec_a,
                        record_b=unmatched_b_by_idx(unmatched_b, best_idx_b),
                        explainability=best_explainability,
                    )
                    fuzzy_matches.append(result)
                elif best_score >= config.llm_trigger_threshold:
                    # Ambiguous pair candidate for LLM Reasoning stage
                    rec_b = unmatched_b_by_idx(unmatched_b, best_idx_b)
                    ambiguous_pairs.append((rec_a, rec_b, best_score, best_explainability))

        return fuzzy_matches, ambiguous_pairs, newly_matched_a, newly_matched_b


def best_candidate_found(score: float, threshold: float) -> bool:
    return score >= threshold


def unmatched_b_by_idx(unmatched_b: List[Tuple[int, Dict[str, Any]]], target_idx: int) -> Dict[str, Any]:
    for idx, rec in unmatched_b:
        if idx == target_idx:
            return rec
    return {}


def pd_to_date(val: Any) -> datetime.datetime:
    if isinstance(val, (datetime.datetime, datetime.date)):
        return datetime.datetime.combine(val, datetime.time.min) if isinstance(val, datetime.date) and not isinstance(val, datetime.datetime) else val
    s = str(val).strip()
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))

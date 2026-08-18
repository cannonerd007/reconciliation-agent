import json
import os
import re
import uuid
from typing import Any, Dict, List, Optional
from app.schemas.reconciliation import (
    ExplainabilityTrace,
    FieldMatch,
    LLMReasoningDetail,
    MatchStage,
    MatchStatus,
    ReconciliationPairResult,
)


class LLMReasoningEngine:
    """Stage 3: LLM-driven semantic verification for ambiguous record pairs."""

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-1.5-pro"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")
        self.model_name = model_name

    def evaluate_pair(
        self,
        rec_a: Dict[str, Any],
        rec_b: Dict[str, Any],
        initial_score: float,
        initial_trace: ExplainabilityTrace,
    ) -> ReconciliationPairResult:
        """Evaluates an ambiguous record pair using LLM reasoning (or fallback rule engine)."""
        if self.api_key:
            try:
                reasoning_detail = self._call_llm_api(rec_a, rec_b, initial_score)
            except Exception as e:
                # Log error and fallback gracefully
                reasoning_detail = self._fallback_rule_reasoning(rec_a, rec_b, initial_score, f"LLM Call Exception: {str(e)}")
        else:
            reasoning_detail = self._fallback_rule_reasoning(
                rec_a, rec_b, initial_score, "No API key configured - evaluated using Rule-based Fallback Engine"
            )

        # Map decision to status & confidence score
        if reasoning_detail.decision in ["MATCH", "LIKELY_MATCH"]:
            status = MatchStatus.MATCHED if reasoning_detail.confidence >= 0.85 else MatchStatus.FLAGGED_REVIEW
            confidence = reasoning_detail.confidence
        else:
            status = MatchStatus.FLAGGED_REVIEW
            confidence = reasoning_detail.confidence

        updated_trace = ExplainabilityTrace(
            logic_path=f"LLMReasoning -> ContextualSemantics ({reasoning_detail.decision})",
            summary_text=f"LLM Verification: {reasoning_detail.explanation}",
            matched_fields=initial_trace.matched_fields + [
                FieldMatch(
                    field_a="all_attributes",
                    field_b="all_attributes",
                    match_type="LLM_SEMANTIC_REASONING",
                    score=confidence,
                )
            ],
            discrepancies=initial_trace.discrepancies,
            llm_reasoning=reasoning_detail,
        )

        return ReconciliationPairResult(
            match_id=f"llm_{uuid.uuid4().hex[:8]}",
            status=status,
            match_stage=MatchStage.LLM_REASONING,
            confidence_score=confidence,
            record_a=rec_a,
            record_b=rec_b,
            explainability=updated_trace,
        )

    def _call_llm_api(self, rec_a: Dict[str, Any], rec_b: Dict[str, Any], initial_score: float) -> LLMReasoningDetail:
        """Invocations via OpenAI/Gemini structured outputs."""
        prompt = self._build_prompt(rec_a, rec_b, initial_score)
        
        # Check if google-genai is installed/available
        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            text = response.text
            return self._parse_llm_json_response(text)
        except Exception:
            pass

        # Fallback to OpenAI SDK or httpx if genai not present
        import httpx
        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": "You are a financial reconciliation expert AI. Respond ONLY with valid JSON matching the schema."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1
        }
        res = httpx.post(url, headers=headers, json=payload, timeout=10.0)
        res.raise_for_status()
        res_data = res.json()
        content = res_data["choices"][0]["message"]["content"]
        return self._parse_llm_json_response(content)

    def _fallback_rule_reasoning(
        self, rec_a: Dict[str, Any], rec_b: Dict[str, Any], initial_score: float, note: str
    ) -> LLMReasoningDetail:
        """Deterministic rule fallback when LLM API key is not present."""
        str_a = " ".join([str(v) for v in rec_a.values() if v is not None]).lower()
        str_b = " ".join([str(v) for v in rec_b.values() if v is not None]).lower()

        common_words = set(re.findall(r"\w+", str_a)).intersection(set(re.findall(r"\w+", str_b)))
        ignored_words = {"inc", "llc", "corp", "co", "ltd", "gmbh", "the", "and", "svcs", "services", "solutions", "intl"}
        meaningful_common = common_words - ignored_words

        if len(meaningful_common) >= 1 and initial_score >= 0.60:
            decision = "LIKELY_MATCH"
            confidence = min(0.88, initial_score + 0.15)
            explanation = (
                f"Matched entity substring/acronym '{', '.join(meaningful_common)}'. "
                f"Initial fuzzy similarity of {initial_score:.2f} supplemented by semantic word overlap ({note})."
            )
            risk_factors = ["Evaluated via local fallback engine", "Contains slight text/format variance"]
        else:
            decision = "NO_MATCH"
            confidence = max(0.30, initial_score - 0.10)
            explanation = f"Insufficient semantic overlap between records. ({note})"
            risk_factors = ["Low contextual similarity", "Potential false positive candidate"]

        return LLMReasoningDetail(
            decision=decision,
            explanation=explanation,
            confidence=round(confidence, 4),
            risk_factors=risk_factors,
        )

    def _build_prompt(self, rec_a: Dict[str, Any], rec_b: Dict[str, Any], initial_score: float) -> str:
        return f"""
Analyze the following pair of data records from two disparate systems (e.g. CRM vs ERP/Bank) to determine if they refer to the exact same real-world transaction or entity.

Record A (System A):
{json.dumps(rec_a, indent=2)}

Record B (System B):
{json.dumps(rec_b, indent=2)}

Preliminary Fuzzy Similarity Score: {initial_score:.2f}

Respond ONLY with a JSON object in this exact schema:
{{
  "decision": "MATCH" | "LIKELY_MATCH" | "NO_MATCH",
  "explanation": "Detailed natural language explanation explaining why these records match or conflict, including notes on vendor abbreviations, date shifts, or fee variances.",
  "confidence": float between 0.0 and 1.0,
  "risk_factors": ["list of strings detailing any risk or anomaly"]
}}
"""

    def _parse_llm_json_response(self, text: str) -> LLMReasoningDetail:
        # Extract json code block if wrapped
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            data = json.loads(match.group(0))
        else:
            data = json.loads(text)

        return LLMReasoningDetail(
            decision=data.get("decision", "LIKELY_MATCH"),
            explanation=data.get("explanation", "LLM processed semantic comparison."),
            confidence=float(data.get("confidence", 0.75)),
            risk_factors=data.get("risk_factors", []),
        )

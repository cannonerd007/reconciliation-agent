import io
import re
from typing import Any, Dict, List, Tuple
import pandas as pd


class IngestionService:
    """Parses, cleans, and standardizes CSV and Excel files into records."""

    @staticmethod
    def parse_file(file_content: bytes, filename: str) -> pd.DataFrame:
        """Loads CSV or Excel byte content into a Pandas DataFrame."""
        if filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(file_content))
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(file_content))
        else:
            raise ValueError(f"Unsupported file format for file: {filename}")

        # Clean column names (strip whitespace, normalize casing)
        df.columns = [str(col).strip() for col in df.columns]
        
        # Replace NaN / NaT values with None for standard JSON serialization
        df = df.where(pd.notnull(df), None)
        return df

    @staticmethod
    def infer_column_mapping(columns: List[str]) -> Dict[str, str]:
        """Infers standard fields (id, name, amount, date) from column names."""
        mapping = {}
        cols_lower = {col: col.lower().replace("_", "").replace(" ", "") for col in columns}

        # ID heuristics
        for orig, lower in cols_lower.items():
            if any(k in lower for k in ["invoice", "trans", "txn", "id", "ref", "docno", "number"]):
                mapping["id"] = orig
                break

        # Name heuristics
        for orig, lower in cols_lower.items():
            if any(k in lower for k in ["name", "vendor", "customer", "entity", "payee", "description", "client"]):
                mapping["name"] = orig
                break

        # Amount heuristics
        for orig, lower in cols_lower.items():
            if any(k in lower for k in ["amount", "total", "val", "price", "sum", "cost", "credit", "debit"]):
                mapping["amount"] = orig
                break

        # Date heuristics
        for orig, lower in cols_lower.items():
            if any(k in lower for k in ["date", "time", "created", "timestamp", "posted"]):
                mapping["date"] = orig
                break

        return mapping

    @staticmethod
    def dataframe_to_records(df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Converts DataFrame to list of record dictionaries with standard types."""
        records = df.to_dict(orient="records")
        for rec in records:
            for k, v in rec.items():
                if pd.isna(v):
                    rec[k] = None
        return records

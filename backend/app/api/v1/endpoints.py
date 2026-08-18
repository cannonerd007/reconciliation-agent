import json
from typing import Optional
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
import pandas as pd
from app.schemas.reconciliation import (
    ColumnMapping,
    ReconciliationConfig,
    ReconciliationJobResponse,
)
from app.services.ingestion import IngestionService
from app.services.reconciler import ReconciliationPipeline

router = APIRouter()


@router.get("/health")
def health_check():
    return {"status": "ok", "service": "Reconciliation Engine V1"}


@router.post("/upload", response_model=ReconciliationJobResponse)
async def upload_and_reconcile(
    file_a: UploadFile = File(..., description="Source A dataset (CSV or Excel)"),
    file_b: UploadFile = File(..., description="Source B dataset (CSV or Excel)"),
    mapping: Optional[str] = Form(None, description="JSON string of ColumnMapping"),
    config: Optional[str] = Form(None, description="JSON string of ReconciliationConfig"),
):
    """
    Ingests dual datasets (CSV/Excel), runs 5-stage reconciliation pipeline,
    and returns matching results with full explainability traces and confidence scores.
    """
    try:
        content_a = await file_a.read()
        content_b = await file_b.read()

        df_a = IngestionService.parse_file(content_a, file_a.filename)
        df_b = IngestionService.parse_file(content_b, file_b.filename)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to parse upload files: {str(e)}",
        )

    mapping_obj = None
    if mapping:
        try:
            mapping_dict = json.loads(mapping)
            mapping_obj = ColumnMapping(**mapping_dict)
        except Exception:
            pass

    config_obj = ReconciliationConfig()
    if config:
        try:
            config_dict = json.loads(config)
            config_obj = ReconciliationConfig(**config_dict)
        except Exception:
            pass

    pipeline = ReconciliationPipeline(config=config_obj)
    job_response = pipeline.run(df_a, df_b, mapping_override=mapping_obj)
    return job_response


@router.post("/demo", response_model=ReconciliationJobResponse)
def run_demo_reconciliation():
    """Runs reconciliation on pre-packaged synthetic CRM vs ERP demo datasets."""
    # Synthetic CRM Data (Source A)
    data_a = [
        {"invoice_id": "INV-1001", "customer_name": "Acme Global Corp", "amount": 5000.00, "date": "2024-08-01"},
        {"invoice_id": "INV-1002", "customer_name": "Stark Industries LLC", "amount": 12500.50, "date": "2024-08-05"},
        {"invoice_id": "INV-1003", "customer_name": "Wayne Enterprises Inc", "amount": 8400.00, "date": "2024-08-10"},
        {"invoice_id": "INV-1004", "customer_name": "Cyberdyne Systems", "amount": 3200.00, "date": "2024-08-12"},
        {"invoice_id": "INV-1005", "customer_name": "Oscorp Technologies", "amount": 1500.00, "date": "2024-08-15"},
    ]

    # Synthetic ERP / Bank Payment Data (Source B)
    data_b = [
        {"txn_ref": "INV-1001", "payee": "Acme Global", "total_val": 5000.00, "txn_date": "2024-08-01"},  # Exact Primary Key Match
        {"txn_ref": "BANK-882", "payee": "Stark Industries", "total_val": 12500.50, "txn_date": "2024-08-06"},  # Fuzzy match (name + amount)
        {"txn_ref": "WIRE-441", "payee": "W. E. Svcs", "total_val": 8395.00, "txn_date": "2024-08-11"},  # Ambiguous -> LLM Reasoning ($5 fee + abbreviation)
        {"txn_ref": "PAY-9910", "payee": "Cyberdyne Systems", "total_val": 3200.00, "txn_date": "2024-08-12"},  # Composite match
        {"txn_ref": "UNMATCHED-99", "payee": "LexCorp", "total_val": 999.00, "txn_date": "2024-08-20"},  # Unmatched B
    ]

    df_a = pd.DataFrame(data_a)
    df_b = pd.DataFrame(data_b)

    mapping = ColumnMapping(
        id_field_a="invoice_id",
        id_field_b="txn_ref",
        name_field_a="customer_name",
        name_field_b="payee",
        amount_field_a="amount",
        amount_field_b="total_val",
        date_field_a="date",
        date_field_b="txn_date",
    )

    pipeline = ReconciliationPipeline()
    return pipeline.run(df_a, df_b, mapping_override=mapping)

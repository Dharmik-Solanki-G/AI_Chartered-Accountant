from fastapi import FastAPI, UploadFile, File, HTTPException
from typing import List, Dict, Any
import shutil
import os
import uvicorn
from pydantic import BaseModel

from backend.parsers.statement_parser import StatementParser
from backend.normalization.cleaner import TransactionNormalizer
from backend.categorization.engine import CategorizationEngine
from backend.accounting.logic import AccountingEngine

app = FastAPI(title="AI CA - MSME Accountant")

# Ensure directories exist
os.makedirs("data/uploads", exist_ok=True)

class Transaction(BaseModel):
    date: str | None
    description: str
    debit: float
    credit: float
    balance: float
    category: str | None = None
    statement_type: str | None = None
    account_type: str | None = None
    confidence: float | None = None

class ProcessingRequest(BaseModel):
    transactions: List[Dict[str, Any]]

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    file_location = f"data/uploads/{file.filename}"
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    try:
        # Parse
        parser = StatementParser(file_location)
        raw_data = parser.parse()
        
        # Normalize
        normalizer = TransactionNormalizer()
        normalized_data = normalizer.normalize(raw_data)
        
        return {"filename": file.filename, "transactions": normalized_data, "count": len(normalized_data)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/categorize")
async def categorize_transactions(request: ProcessingRequest):
    engine = CategorizationEngine(model_name="deepseek-r1:8b") # Configurable
    categorized = engine.categorize_transactions(request.transactions)
    return {"transactions": categorized}

@app.post("/report/pnl")
async def get_pnl(request: ProcessingRequest):
    engine = AccountingEngine()
    pnl = engine.generate_pnl(request.transactions)
    return pnl

@app.post("/report/balance-sheet")
async def get_balance_sheet(request: ProcessingRequest):
    engine = AccountingEngine()
    bs = engine.generate_balance_sheet(request.transactions)
    return bs

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

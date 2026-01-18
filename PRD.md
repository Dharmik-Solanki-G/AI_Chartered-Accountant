# Technical Design Document (TDD)

## 1. Overview

### 1.1 Purpose

This document describes the technical architecture, components, data flow, and implementation details for a **Bank Statement → P&L & Balance Sheet Generator**.

The tool allows a user to upload a bank statement (PDF / Excel / CSV) of a company, and the system automatically:

* Parses transactions
* Categorizes them into accounting heads
* Generates:

  * Profit & Loss Statement
  * Balance Sheet

The entire system runs **locally**, using **Ollama-based local LLMs** (no external APIs), ensuring:

* Data privacy
* Low operational cost
* Compliance-friendly deployment

---

## 2. Key Goals & Constraints

### 2.1 Goals

* Fully offline / local-first system
* High accuracy (90–95%) for MSME-scale accounting
* Explainable & auditable outputs
* Accountant-friendly structure
* Extensible for GST / Tax modules later

### 2.2 Constraints

* No cloud LLM APIs (OpenAI, Claude, etc.)
* Must work with noisy, real-world bank statements
* Indian accounting context (primary)

---

## 3. High-Level Architecture

```
User Upload
   ↓
File Ingestion Layer
   ↓
Statement Parsing Engine
   ↓
Transaction Normalization
   ↓
LLM-based Categorization Engine (Ollama)
   ↓
Accounting Logic Engine
   ↓
Financial Statement Generator
   ↓
Reports (P&L, Balance Sheet)
```

---

## 4. Technology Stack

### 4.1 Core Stack

| Layer            | Technology                   |
| ---------------- | ---------------------------- |
| Backend          | Python (FastAPI)             |
| Frontend         | Streamlit / React (optional) |
| LLM Runtime      | Ollama                       |
| Models           | DeepSeek-R1:8B / Llama3.1:8B |
| Parsing          | pdfplumber, tabula, pandas   |
| Storage          | SQLite / DuckDB              |
| OCR (if scanned) | Tesseract                    |

---

## 5. Input Handling

### 5.1 Supported Formats

* PDF (bank-generated)
* Excel (.xlsx)
* CSV

### 5.2 Bank Statement Fields (Normalized)

Each transaction is converted into:

```
{
  date,
  description,
  debit,
  credit,
  balance
}
```

---

## 6. Statement Parsing Engine

### 6.1 PDF Parsing

* Detect tables via layout heuristics
* Fallback to OCR if scanned
* Normalize inconsistent column names

### 6.2 Data Cleaning

* Remove duplicate rows
* Fix date formats
* Standardize descriptions

---

## 7. Transaction Normalization Layer

### 7.1 Enrichment

Add derived fields:

* transaction_type (debit/credit)
* absolute_amount
* running_balance_check

### 7.2 Vendor Normalization

* Regex + LLM-assisted cleaning
* Example:

  * "UPI-ZOMATO-BLR" → "Zomato"

---

## 8. LLM-Based Categorization Engine (Core Intelligence)

### 8.1 Role of LLM

The local LLM is used for:

* Expense categorization
* Income classification
* Asset vs Liability identification

### 8.2 Model Selection

Recommended:

* **deepseek-r1:8b** (reasoning-heavy)
* **llama3.1:8b** (fallback / faster)

### 8.3 Prompt Strategy

**System Prompt (Simplified)**

```
You are an expert chartered accountant.
Classify the following bank transaction into:
1. Account Head
2. P&L or Balance Sheet
3. Sub-category
Return JSON only.
```

**Model Output Schema**

```
{
  account_type: "Expense | Income | Asset | Liability",
  category: "Office Rent",
  statement: "P&L",
  confidence: 0.92
}
```

### 8.4 Confidence Thresholds

* ≥0.85 → auto-approve
* 0.6–0.85 → mark for review
* <0.6 → manual classification

---

## 9. Accounting Logic Engine (Non-LLM)

### 9.1 Rule-Based Layer (Critical)

LLM output is passed through deterministic rules:

* Debit expense → P&L expense
* Credit income → P&L income
* Capital injections → Balance Sheet (Equity)

### 9.2 Chart of Accounts (Configurable)

Example:

* Revenue
* Cost of Goods Sold
* Operating Expenses
* Fixed Assets
* Current Liabilities

---

## 10. P&L Statement Generator

### 10.1 Computation

```
Gross Profit = Revenue - COGS
Net Profit = Gross Profit - Operating Expenses
```

### 10.2 Output Structure

| Head       | Amount |
| ---------- | ------ |
| Revenue    | ₹X     |
| Expenses   | ₹Y     |
| Net Profit | ₹Z     |

---

## 11. Balance Sheet Generator

### 11.1 Core Equation

```
Assets = Liabilities + Equity
```

### 11.2 Equity Derivation

```
Opening Equity
+ Net Profit
+ Capital Introduced
- Drawings
```

### 11.3 Output Structure

**Assets**

* Cash
* Bank Balance
* Fixed Assets

**Liabilities**

* Loans
* Creditors

**Equity**

* Owner’s Capital

---

## 12. Reconciliation & Validation

### 12.1 Bank Balance Matching

* Closing bank balance vs computed balance

### 12.2 Balance Sheet Validation

* Auto-check Assets = Liabilities + Equity

---

## 13. Explainability Layer

For each line item:

* Source transactions
* LLM reasoning (optional)
* Confidence score

This is **critical for CA / auditor trust**.

---

## 14. Data Storage

### 14.1 Schema

* raw_transactions
* normalized_transactions
* categorized_transactions
* financial_statements

Stored locally in SQLite / DuckDB.

---

## 15. Security & Privacy

* No internet calls
* All processing local
* Optional disk encryption

---

## 16. Deployment Options

### 16.1 Local Desktop

* Ollama + Python

### 16.2 On-Prem Server (Firms)

* Shared instance
* Multi-company support

---

## 17. Future Extensions

* GST return auto-prep
* TDS detection
* Multi-bank consolidation
* Year-over-year comparison
* MCA compliance exports

---

## 18. Summary

This system combines:

* Deterministic accounting rules
* Local reasoning LLMs (Ollama)
* Explainable finance logic

Result: **Privacy-first AI Accountant Core Engine** capable of generating reliable P&L and Balance Sheets from raw bank statements.

---

**Document Type:** Technical Design Document (TDD)
**Audience:** Engineers, AI Architects, Accounting-Tech Builders

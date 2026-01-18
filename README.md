# AI CA - Accountant for MSMEs

## Overview
AI CA is an intelligent accounting assistant designed for MSMEs (Micro, Small, and Medium Enterprises). It automates the process of converting bank statements into financial reports like Profit & Loss (P&L) statements and Balance Sheets.

## Features
- **Bank Statement Parsing**: Supports PDF, Excel, and CSV formats.
- **Transaction Normalization**: Cleans and standardizes transaction data.
- **AI Categorization**: Uses local LLMs (via Ollama) to categorize transactions automatically.
- **Financial Reporting**: Generates P&L and Balance Sheets based on categorized data.
- **Privacy First**: Runs locally using Ollama, ensuring data privacy.

## Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com/) installed and running.
- `deepseek-r1:8b` or `llama3.1:8b` model pulled in Ollama.

## Setup

1.  **Clone the repository** (if not already done).
2.  **Create a virtual environment** (recommended):
    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\activate
    # Linux/Mac
    source venv/bin/activate
    ```
3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Running the Application

The application consists of a FastAPI backend and a Streamlit frontend.

### 1. Start the Backend
Open a terminal and run:
```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
The backend API will be available at `http://localhost:8000`.

### 2. Start the Frontend
Open a new terminal and run:
```bash
streamlit run frontend/app.py
```
The frontend UI will open in your browser (typically at `http://localhost:8501`).

## Usage
1.  Upload your bank statement (PDF, CSV, or Excel) via the Streamlit UI.
2.  Click "Process Statement" to parse and normalize transactions.
3.  Review the parsed transactions.
4.  Click "Categorize with AI" to automatically assign categories to transactions.
5.  Edit categories manually if needed in the data editor.
6.  Click "Generate Financial Reports" to view the P&L and Balance Sheet.

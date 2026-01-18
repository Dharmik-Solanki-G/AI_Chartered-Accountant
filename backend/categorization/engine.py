import ollama
import json
import re
from typing import List, Dict, Any

class CategorizationEngine:
    def __init__(self, model_name: str = "deepseek-r1:8b"):
        self.model_name = model_name
        self.system_prompt = """
You are an expert chartered accountant.
Classify the following bank transaction into:
1. Account Head (e.g., Office Rent, Salary, Sales, Vendor Payment, Bank Charges)
2. Statement Type (P&L or Balance Sheet)
3. Account Type (Expense, Income, Asset, Liability, Equity)

Return ONLY a JSON object with keys: "category", "statement_type", "account_type", "confidence" (0-1).
Do not add any markdown formatting or explanation.
"""

    def categorize_transactions(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        categorized = []
        for txn in transactions:
            result = self._classify_single(txn)
            txn.update(result)
            categorized.append(txn)
        return categorized

    def _classify_single(self, txn: Dict[str, Any]) -> Dict[str, Any]:
        description = txn.get('description', '')
        amount = txn.get('debit', 0) if txn.get('debit', 0) > 0 else txn.get('credit', 0)
        txn_type = "Debit" if txn.get('debit', 0) > 0 else "Credit"
        
        user_prompt = f"""
Transaction: {description}
Amount: {amount}
Type: {txn_type}

Classify this.
"""
        
        try:
            response = ollama.chat(model=self.model_name, messages=[
                {'role': 'system', 'content': self.system_prompt},
                {'role': 'user', 'content': user_prompt},
            ])
            
            content = response['message']['content']
            parsed = self._parse_json_response(content)
            return parsed
        except Exception as e:
            print(f"Error classifying {description}: {e}")
            return {
                "category": "Uncategorized",
                "statement_type": "Unknown",
                "account_type": "Unknown",
                "confidence": 0.0
            }

    def _parse_json_response(self, text: str) -> Dict[str, Any]:
        # Clean markdown code blocks if present
        text = re.sub(r'```json\s*', '', text)
        text = re.sub(r'```', '', text)
        text = text.strip()
        
        try:
            # Find the first { and last }
            start = text.find('{')
            end = text.rfind('}')
            if start != -1 and end != -1:
                json_str = text[start:end+1]
                return json.loads(json_str)
        except:
            pass
            
        return {
            "category": "Uncategorized", 
            "statement_type": "Unknown",
            "account_type": "Unknown",
            "confidence": 0.0
        }

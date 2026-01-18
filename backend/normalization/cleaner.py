import pandas as pd
import re
from typing import List, Dict, Any

class TransactionNormalizer:
    def __init__(self):
        pass

    def normalize(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        normalized_data = []
        seen = set()

        for txn in transactions:
            # Basic cleaning
            txn = {k.lower().strip(): v for k, v in txn.items()}
            
            # Map fields to standard schema
            clean_txn = self._map_fields(txn)
            
            # Deduplication check
            txn_hash = self._generate_hash(clean_txn)
            if txn_hash in seen:
                continue
            seen.add(txn_hash)
            
            clean_txn['description'] = self._clean_description(clean_txn.get('description', ''))
            clean_txn['date'] = self._normalize_date(clean_txn.get('date'))
            
            # Ensure proper types
            clean_txn['debit'] = self._normalize_amount(clean_txn.get('debit', 0))
            clean_txn['credit'] = self._normalize_amount(clean_txn.get('credit', 0))
            clean_txn['balance'] = self._normalize_amount(clean_txn.get('balance', 0))

            normalized_data.append(clean_txn)
            
        return normalized_data

    def _map_fields(self, row: Dict) -> Dict:
        """
        Map varying column names to standard schema: date, description, debit, credit, balance.
        """
        mapping = {
            'date': ['date', 'txn date', 'transaction date'],
            'description': ['narration', 'description', 'particulars', 'remarks'],
            'debit': ['debit', 'dr', 'withdrawal', 'debit amount'],
            'credit': ['credit', 'cr', 'deposit', 'credit amount'],
            'balance': ['balance', 'bal', 'closing balance']
        }
        
        new_row = {}
        for standard_field, possible_names in mapping.items():
            for name in possible_names:
                if name in row:
                    new_row[standard_field] = row[name]
                    break
        
        # Fallback for debit/credit if only 'amount' and 'type' exist (rare but possible) or signed amount
        # For now, simplistic mapping.
        
        return new_row

    def _clean_description(self, desc: str) -> str:
        if not isinstance(desc, str):
            return ""
        # Remove common prefixes like "UPI-", "POS-", etc.
        desc = re.sub(r'^(UPI-|POS-|NEFT-|IMPS-|RTGS-)', '', desc, flags=re.IGNORECASE)
        # Remove garbage characters or excessive whitespace
        desc = re.sub(r'\s+', ' ', desc).strip()
        return desc

    def _normalize_date(self, date_val) -> str:
        if pd.isna(date_val):
            return None
        try:
            return pd.to_datetime(date_val).strftime('%Y-%m-%d')
        except:
            return str(date_val)

    def _normalize_amount(self, amount) -> float:
        if pd.isna(amount) or amount == '':
            return 0.0
        if isinstance(amount, (int, float)):
            return float(amount)
        if isinstance(amount, str):
            # Remove currency symbols and commas
            clean_amt = re.sub(r'[₹,$]', '', amount).strip()
            # Handle Dr/Cr suffixes if stuck to number
            if clean_amt.lower().endswith('dr'):
                clean_amt = clean_amt[:-2]
            elif clean_amt.lower().endswith('cr'):
                clean_amt = clean_amt[:-2]
            try:
                return float(clean_amt)
            except:
                return 0.0
        return 0.0

    def _generate_hash(self, txn):
        # content-based hash for deduplication
        return hash(f"{txn.get('date')}-{txn.get('description')}-{txn.get('debit')}-{txn.get('credit')}-{txn.get('balance')}")

from typing import List, Dict, Any
import pandas as pd

class AccountingEngine:
    def __init__(self):
        pass

    def generate_pnl(self, transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate Profit & Loss Statement
        """
        income = 0.0
        expenses = 0.0
        breakdown = {"Income": {}, "Expenses": {}}

        for txn in transactions:
            stmt_type = txn.get('statement_type', '').upper() # P&L or Balance Sheet
            acc_type = txn.get('account_type', '').upper() # Income, Expense
             
            # If explicit statement type is P&L or implied by account type
            if stmt_type == 'P&L' or acc_type in ['INCOME', 'EXPENSE']:
                amount = txn.get('debit', 0) + txn.get('credit', 0) # Simplified, usually one is 0. 
                # Actually, we need to respect Debit/Credit nature.
                # Expense is typically Debit, Income is Credit.
                
                # Check normalized amount logic
                # For P&L:
                # Credit = Income
                # Debit = Expense
                
                credit_amt = txn.get('credit', 0)
                debit_amt = txn.get('debit', 0)
                
                category = txn.get('category', 'Uncategorized')
                
                if credit_amt > 0:
                     # Income
                     income += credit_amt
                     breakdown["Income"][category] = breakdown["Income"].get(category, 0) + credit_amt
                elif debit_amt > 0:
                     # Expense
                     expenses += debit_amt
                     breakdown["Expenses"][category] = breakdown["Expenses"].get(category, 0) + debit_amt

        net_profit = income - expenses
        
        return {
            "summary": {
                "Total Revenue": income,
                "Total Expenses": expenses,
                "Net Profit": net_profit
            },
            "breakdown": breakdown
        }

    def generate_balance_sheet(self, transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate Balance Sheet.
        Note: This is a movement-based approximation if no opening balance is provided.
        """
        assets = 0.0
        liabilities = 0.0
        equity = 0.0
        
        breakdown = {"Assets": {}, "Liabilities": {}, "Equity": {}}
        
        # Calculate P&L first for Retained Earnings
        pnl = self.generate_pnl(transactions)
        net_profit = pnl['summary']['Net Profit']
        
        # Bank Balance is an Asset (or Liability if OD), derived from closing balance of statement.
        # We need the last transaction's balance if available.
        closing_balance = 0.0
        if transactions:
             # Assuming transactions are sorted or we find the last one by date
             # For now, let's look for explicit 'balance' field in the last row
             last_txn = transactions[-1]
             closing_balance = last_txn.get('balance', 0)
             
        # Add Bank Balance to Assets (simplification)
        breakdown["Assets"]["Bank Balance"] = closing_balance
        assets += closing_balance
        
        for txn in transactions:
            stmt_type = txn.get('statement_type', '').upper()
            acc_type = txn.get('account_type', '').upper()
            
            if stmt_type == 'BALANCE SHEET' or acc_type in ['ASSET', 'LIABILITY', 'EQUITY']:
                category = txn.get('category', 'Uncategorized')
                debit = txn.get('debit', 0)
                credit = txn.get('credit', 0)
                
                # Rules:
                # Asset: Debit increases, Credit decreases
                # Liability: Credit increases, Debit decreases
                # Equity: Credit increases, Debit decreases
                
                if acc_type == 'ASSET':
                    change = debit - credit
                    assets += change
                    breakdown["Assets"][category] = breakdown["Assets"].get(category, 0) + change
                
                elif acc_type == 'LIABILITY':
                    change = credit - debit
                    liabilities += change
                    breakdown["Liabilities"][category] = breakdown["Liabilities"].get(category, 0) + change
                    
                elif acc_type == 'EQUITY':
                    change = credit - debit
                    equity += change
                    breakdown["Equity"][category] = breakdown["Equity"].get(category, 0) + change

        # Add Net Profit to Equity
        equity += net_profit
        breakdown["Equity"]["Retained Earnings"] = net_profit
        
        return {
             "summary": {
                 "Total Assets": assets,
                 "Total Liabilities": liabilities,
                 "Total Equity": equity
             },
             "breakdown": breakdown,
             "check": {
                 "Assets = Liab + Equity": abs(assets - (liabilities + equity)) < 1.0,
                 "Difference": assets - (liabilities + equity)
             }
        }

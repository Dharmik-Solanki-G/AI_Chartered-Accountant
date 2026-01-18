import csv
import random
import datetime

def generate_long_csv(filename="f:/projects/AI CA - Accountant for MSMEs/test_data/05_long_data.csv", rows=100):
    descriptions = [
        "UPI-ZOMATO", "UPI-SWIGGY", "Uber Ride", "Office Rent", "Salary Payment",
        "Client Receipt", "Vendor Payment - ABC Corp", "Stationery Purchase",
        "Electricity Bill", "Internet Bill", "Bank Charges", "Interest Credit",
        "Dividend", "Loan EMI", "Petty Cash Withdrawal"
    ]
    
    start_date = datetime.date(2024, 1, 1)
    balance = 500000.0
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Description", "Debit", "Credit", "Balance"])
        
        for i in range(rows):
            date = start_date + datetime.timedelta(days=i)
            desc = random.choice(descriptions)
            
            # Simple logic to determine Dr/Cr
            if "Receipt" in desc or "Credit" in desc or "Dividend" in desc:
                credit = round(random.uniform(1000, 50000), 2)
                debit = ""
                balance += credit
            else:
                debit = round(random.uniform(50, 10000), 2)
                credit = ""
                balance -= debit
                
            writer.writerow([date, desc, debit, credit, round(balance, 2)])

if __name__ == "__main__":
    generate_long_csv()
    print("Generated 05_long_data.csv")

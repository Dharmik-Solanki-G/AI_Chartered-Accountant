import streamlit as st
import requests
import pandas as pd
import json

st.set_page_config(page_title="AI CA - MSME Accountant", layout="wide")

API_URL = "http://localhost:8000"

st.title("🤖 AI Chartered Accountant")
st.markdown("### Bank Statement to P&L & Balance Sheet Generator")

# Sidebar
st.sidebar.header("Configuration")
model = st.sidebar.selectbox("Select LLM Model", ["deepseek-r1:8b", "llama3.1:8b"])
api_status = st.sidebar.empty()

# File Upload
uploaded_file = st.file_uploader("Upload Bank Statement (PDF, Excel, CSV)", type=['pdf', 'xlsx', 'xls', 'csv'])

if "transactions" not in st.session_state:
    st.session_state.transactions = []

if uploaded_file:
    if st.button("Process Statement"):
        with st.spinner("Parsing and Normalizing..."):
            try:
                files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
                response = requests.post(f"{API_URL}/upload", files=files)
                if response.status_code == 200:
                    data = response.json()
                    st.session_state.transactions = data["transactions"]
                    st.success(f"Parsed {data['count']} transactions!")
                else:
                    st.error(f"Error: {response.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")

    if st.session_state.transactions:
        st.subheader("Parsed Transactions")
        df = pd.DataFrame(st.session_state.transactions)
        st.dataframe(df)

        if st.button("Categorize with AI"):
            with st.spinner(f"Categorizing with {model}..."):
                try:
                    payload = {"transactions": st.session_state.transactions}
                    response = requests.post(f"{API_URL}/categorize", json=payload)
                    if response.status_code == 200:
                        st.session_state.transactions = response.json()["transactions"]
                        st.success("Categorization Complete!")
                        st.rerun()
                    else:
                        st.error(f"Error: {response.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")
        
        # Show categorized data if available
        if "category" in st.session_state.transactions[0]:
             st.subheader("Categorized Data")
             edited_df = st.data_editor(pd.DataFrame(st.session_state.transactions), key="editor")
             
             if st.button("Generate Financial Reports"):
                 # Use edited data
                 updated_transactions = edited_df.to_dict(orient="records")
                 
                 col1, col2 = st.columns(2)
                 
                 with col1:
                     st.subheader("Profit & Loss Statement")
                     try:
                         res = requests.post(f"{API_URL}/report/pnl", json={"transactions": updated_transactions})
                         if res.status_code == 200:
                             pnl = res.json()
                             st.metric("Net Profit", f"₹{pnl['summary']['Net Profit']:,.2f}")
                             st.json(pnl['summary'])
                             st.write("Income Breakdown")
                             st.dataframe(pd.DataFrame.from_dict(pnl['breakdown']['Income'], orient='index', columns=['Amount']))
                             st.write("Expense Breakdown")
                             st.dataframe(pd.DataFrame.from_dict(pnl['breakdown']['Expenses'], orient='index', columns=['Amount']))
                     except Exception as e:
                         st.error(e)

                 with col2:
                     st.subheader("Balance Sheet")
                     try:
                         res = requests.post(f"{API_URL}/report/balance-sheet", json={"transactions": updated_transactions})
                         if res.status_code == 200:
                             bs = res.json()
                             st.metric("Total Equity", f"₹{bs['summary']['Total Equity']:,.2f}")
                             st.json(bs['summary'])
                             st.write("Assets")
                             st.dataframe(pd.DataFrame.from_dict(bs['breakdown']['Assets'], orient='index', columns=['Amount']))
                             st.write("Liabilities")
                             st.dataframe(pd.DataFrame.from_dict(bs['breakdown']['Liabilities'], orient='index', columns=['Amount']))
                             
                             if bs['check']['Assets = Liab + Equity']:
                                 st.success("Balance Sheet Balanced!")
                             else:
                                 st.warning(f"Imbalance: {bs['check']['Difference']}")
                     except Exception as e:
                         st.error(e)

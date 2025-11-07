import streamlit as st
import pandas as pd
import plotly.express as px
import yfinance as yf
import os
from datetime import datetime

st.set_page_config(
    page_title="Uparjan Lite",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --- Page setup ---
st.set_page_config(page_title="Uparjan Lite", page_icon="💰", layout="wide")
# --- Custom CSS for styling ---
st.markdown("""
    <style>
    .main {
        background-color: #F5F5F5;
        padding: 2rem;
        border-radius: 10px;
    }
    .stMetric {
        background-color: white;
        border-radius: 10px;
        padding: 10px;
        box-shadow: 0 0 5px rgba(0,0,0,0.1);
    }
    h1, h2, h3 {
        color: #1E3A8A;
    }
    </style>
""", unsafe_allow_html=True)

st.title("💰 Uparjan Lite - Personal Finance Dashboard")

# --- File path for saving data ---
DATA_FILE = "transactions.csv"

# --- Helper: Load existing data ---
def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    else:
        return pd.DataFrame(columns=["Type", "Category", "Amount", "Date"])

# --- Helper: Save data ---
def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# --- Load initial data ---
if "transactions" not in st.session_state:
    st.session_state["transactions"] = load_data()

# --- Sidebar Navigation ---
st.sidebar.title("📚 Navigation")
page = st.sidebar.radio("Go to", ["🏠 Home", "💸 Add Transaction", "📊 Dashboard", "💹 Stock Prices"])
# --- Sidebar Branding ---
st.sidebar.markdown("---")
st.sidebar.markdown("👨‍💻 **Developed by Himesh Pandey**")
st.sidebar.markdown("📅 *Uparjan Lite v1.0 (2025)*")
st.sidebar.markdown("[🌐 Visit My LinkedIn](https://www.linkedin.com/in/himesh-pandey-66968a213)")


# --- HOME PAGE ---
if page == "🏠 Home":
    st.header("🏠 Welcome!")
    st.write("""
    Welcome to **Uparjan Lite**, your personal finance and investment dashboard.

    Features:
    - 💸 Add, view, and delete your income & expenses
    - 📊 Visualize spending breakdown and monthly trends
    - 💹 Track live stock prices

    Your data is automatically **saved** in `transactions.csv`.
    """)

# --- ADD TRANSACTION PAGE ---
elif page == "💸 Add Transaction":
    st.header("💸 Add / Manage Transactions")

    # Input fields
    t_type = st.selectbox("Transaction Type", ["Income", "Expense"])
    category = st.text_input("Category (e.g., Food, Rent, Salary):")
    amount = st.number_input("Amount (₹):", min_value=0.0, step=100.0)
    date = st.date_input("Date")

    if st.button("➕ Add Transaction"):
        if category and amount > 0:
            new_data = pd.DataFrame(
                [[t_type, category, amount, date]],
                columns=["Type", "Category", "Amount", "Date"]
            )
            st.session_state["transactions"] = pd.concat(
                [st.session_state["transactions"], new_data], ignore_index=True
            )
            save_data(st.session_state["transactions"])
            st.success("✅ Transaction added and saved successfully!")
        else:
            st.warning("Please enter valid details.")

    # --- Display existing transactions with delete buttons ---
    if not st.session_state["transactions"].empty:
        st.write("### 💾 Your Transactions")

        df = st.session_state["transactions"].copy()
        df.index = range(1, len(df) + 1)  # clean numbering

        for i, row in df.iterrows():
            cols = st.columns([1, 2, 2, 2, 1])
            cols[0].write(f"**{i}**")
            cols[1].write(row["Type"])
            cols[2].write(row["Category"])
            cols[3].write(f"₹{row['Amount']:.2f}")
            if cols[4].button("🗑️ Delete", key=f"del_{i}"):
                st.session_state["transactions"].drop(i - 1, inplace=True)
                st.session_state["transactions"].reset_index(drop=True, inplace=True)
                save_data(st.session_state["transactions"])
                st.success(f"✅ Deleted transaction #{i}")
                st.rerun()

# --- DASHBOARD PAGE ---
elif page == "📊 Dashboard":
    st.header("📊 Expense Summary")

    df = st.session_state["transactions"]

    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"])

        # --- Filters ---
        st.subheader("🔍 Filters")
        categories = ["All"] + sorted(df["Category"].unique().tolist())
        selected_cat = st.selectbox("Filter by Category:", categories)
        start_date = st.date_input("Start Date", df["Date"].min().date())
        end_date = st.date_input("End Date", df["Date"].max().date())

        filtered_df = df[
            (df["Date"].dt.date >= start_date)
            & (df["Date"].dt.date <= end_date)
        ]
        if selected_cat != "All":
            filtered_df = filtered_df[filtered_df["Category"] == selected_cat]

        # --- Financial summary ---
        income = filtered_df[filtered_df["Type"] == "Income"]["Amount"].sum()
        expenses = filtered_df[filtered_df["Type"] == "Expense"]["Amount"].sum()
        savings = income - expenses

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Income (₹)", f"{income:,.2f}")
        col2.metric("Total Expenses (₹)", f"{expenses:,.2f}")
        col3.metric("Savings Left (₹)", f"{savings:,.2f}")

        # --- Expense Breakdown Chart ---
        expenses_df = filtered_df[filtered_df["Type"] == "Expense"]
        if not expenses_df.empty:
            fig_pie = px.pie(
                expenses_df,
                names="Category",
                values="Amount",
                title="Expense Breakdown by Category",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            st.plotly_chart(fig_pie, use_container_width=True)

        # --- Monthly Expense Trend ---
        st.subheader("📅 Monthly Expense Trend")
        df["Month"] = df["Date"].dt.to_period("M").astype(str)
        monthly_expenses = df[df["Type"] == "Expense"].groupby("Month")["Amount"].sum().reset_index()

        if not monthly_expenses.empty:
            fig_bar = px.bar(
                monthly_expenses,
                x="Month",
                y="Amount",
                title="Monthly Expense Trend",
                text_auto=True,
                color_discrete_sequence=["#FF9999"]
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("No expenses to display yet.")
    else:
        st.warning("No transactions found! Please add some first.")

# --- STOCK PRICE PAGE ---
elif page == "💹 Stock Prices":
    st.header("💹 Live Stock Price Tracker")

    symbol = st.text_input("Enter Stock Symbol (e.g., AAPL, RELIANCE.NS):")

    if st.button("Get Stock Price"):
        if symbol:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                current_price = info.get("currentPrice")

                if current_price:
                    st.success(f"💹 Current price of **{symbol}** is **₹{current_price}**")
                else:
                    st.warning("⚠️ Could not fetch price — try another symbol or check spelling.")
            except Exception as e:
                st.error(f"Error fetching data: {e}")
        else:
            st.warning("Please enter a stock symbol.")

# --- Footer ---
st.markdown("""
    <hr>
    <div style="text-align: center; color: gray;">
        © 2025 Uparjan Lite | Built with ❤️ using Streamlit
    </div>
""", unsafe_allow_html=True)


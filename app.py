import streamlit as st
import pandas as pd
import plotly.express as px
import base64
import os
 
 # forntend style 
st.set_page_config(page_title="Smart Expense Manager", layout="centered")

st.markdown("""
    <style>
        body { background-color: #F5F5F5; }
        .main h1 { color: #2E8B57; font-size: 40px; text-align: center; }
        .stButton>button {
            width: 100%; background: linear-gradient(to right, #00b09b, #96c93d);
            color: white; font-weight: bold; border-radius: 10px; height: 45px; border: none;
        }
        .stButton>button:hover {
            background: linear-gradient(to right, #00a393, #88b934); color: white;
        }
        .custom-download-button {
            display: inline-block; padding: 12px 20px; background: linear-gradient(to right, #00b09b, #96c93d);
            color: white; font-weight: bold; border-radius: 10px; text-decoration: none; text-align: center;
            transition: background 0.3s ease;
        }
        .custom-download-button:hover { background: linear-gradient(to right, #00a393, #88b934); color: white; }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1 class='main'>💼 Smart Expense Manager</h1>", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)

temperature = st.sidebar.slider("Temperature (Creativity Level)", 0.0, 1.0, 0.7)
max_tokens = st.sidebar.slider("Maximum Tokens (Response Length)", 50, 300, 150)

master_file = 'all_expenses.csv'

if os.path.exists(master_file):
    all_expenses = pd.read_csv(master_file, parse_dates=['Date'])
else:
    all_expenses = pd.DataFrame(columns=['Date', 'Category', 'Amount', 'Description', 'Date_Str', 'Month'])

if 'expenses' not in st.session_state:
    st.session_state.expenses = all_expenses

total_expense = st.session_state.expenses['Amount'].sum()
st.info(f"💵 Total Expenses: {total_expense:.2f} PKR")

st.subheader("📝 Add New Expense")
with st.form("expense_form"):
    date = st.date_input("Select Date")
    date = pd.to_datetime(date)
    category = st.selectbox("Select Category", ["Food", "Transport", "Shopping", "Entertainment", "Bills", "Other"])
    amount = st.number_input("Enter Amount", min_value=0.0, format="%.2f")
    description = st.text_input("Description (Optional)")
    submitted = st.form_submit_button("➕ Add Expense", use_container_width=True)

if submitted:
    date_str = str(date.date())
    month_str = date.strftime('%Y_%B')
    new_expense = pd.DataFrame([[date, category, amount, description, date_str, month_str]],
                               columns=['Date', 'Category', 'Amount', 'Description', 'Date_Str', 'Month'])
    st.session_state.expenses = pd.concat([st.session_state.expenses, new_expense], ignore_index=True)

    st.session_state.expenses.to_csv(master_file, index=False)

    monthly_file = f"{month_str}.csv"
    if os.path.exists(monthly_file):
        monthly_data = pd.read_csv(monthly_file, parse_dates=['Date'])
        monthly_data = pd.concat([monthly_data, new_expense], ignore_index=True)
    else:
        monthly_data = new_expense

    monthly_data.to_csv(monthly_file, index=False)
    st.success("✅ Expense added and saved successfully!")

st.markdown("---")

if not st.session_state.expenses.empty:
    st.subheader("🔍 Filter Your Expenses")

    selected_category = st.selectbox("Select Category to Filter", ["All"] + list(st.session_state.expenses['Category'].unique()))
    date_range = st.date_input("Select Date Range", [])

    filtered_expenses = st.session_state.expenses

    if selected_category != "All":
        filtered_expenses = filtered_expenses[filtered_expenses['Category'] == selected_category]

    if len(date_range) == 2:
        start_date, end_date = date_range
        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)

        filtered_expenses = filtered_expenses[
            (filtered_expenses['Date'] >= start_date) &
            (filtered_expenses['Date'] <= end_date)
        ]

    st.subheader("📋 Filtered Expenses")
    st.dataframe(filtered_expenses.drop(['Date_Str', 'Month'], axis=1), use_container_width=True)

    filtered_total = filtered_expenses['Amount'].sum()
    st.info(f"💵 Total of Filtered Expenses: {filtered_total:.2f} PKR")

    def convert_df(df):
        return df.to_csv(index=False).encode('utf-8')

    csv = convert_df(filtered_expenses.drop(['Date_Str', 'Month'], axis=1))
    b64 = base64.b64encode(csv).decode()

    href = f'<a href="data:file/csv;base64,{b64}" download="filtered_expenses.csv" class="custom-download-button">📥 Download Filtered Expenses</a>'
    st.markdown(href, unsafe_allow_html=True)

    st.markdown("---")

    if not filtered_expenses.empty:
        st.subheader("📊 Expense Distribution by Category")
        fig_pie = px.pie(
            filtered_expenses,
            names='Category',
            values='Amount',
            title='Expense Distribution',
            hole=0.4
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)

        st.subheader("📅 Daily Expenses Trend")
        fig_bar = px.bar(
            filtered_expenses,
            x='Date_Str',
            y='Amount',
            color='Category',
            title='Daily Expenses',
            barmode='group',
            text='Amount'
        )
        fig_bar.update_layout(
            xaxis_title='Date',
            yaxis_title='Amount',
            xaxis={'categoryorder': 'category ascending'},
        )
        fig_bar.update_traces(textposition='outside')
        st.plotly_chart(fig_bar, use_container_width=True)

        st.subheader("📅 Monthly Summary")
        monthly_summary = filtered_expenses.groupby('Month')['Amount'].sum().reset_index().sort_values(by='Month')
        st.table(monthly_summary)

    else:
        st.warning("No expenses found for the selected filters.")

else:
    st.info("No expenses added yet. Please add an expense to get started.")

st.markdown("---")

st.subheader("📂 View Saved Monthly Records")
monthly_files = [file for file in os.listdir() if file.endswith('.csv') and file != 'all_expenses.csv']

if monthly_files:
    selected_file = st.selectbox("Select Month to View", monthly_files)
    if selected_file:
        monthly_data = pd.read_csv(selected_file, parse_dates=['Date'])
        monthly_data = monthly_data.sort_values(by='Date')
        st.write(f"### 📅 Expenses for {selected_file.replace('.csv', '')}")
        st.dataframe(monthly_data.drop(['Date_Str', 'Month'], axis=1), use_container_width=True)

        monthly_total = monthly_data['Amount'].sum()
        st.info(f"💵 Total Expenses in {selected_file.replace('.csv', '')}: {monthly_total:.2f} PKR")

        fig = px.pie(
            monthly_data,
            names='Category',
            values='Amount',
            title=f'Expense Distribution for {selected_file.replace(".csv", "")}',
            hole=0.4
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("📂 No monthly records found yet.")

st.markdown("<hr>", unsafe_allow_html=True)


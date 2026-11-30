
import streamlit as st
import pandas as pd
import json
import uuid
from pathlib import Path
from datetime import date

DATA_FILE = Path(__file__).with_name("expenses.json")

CATEGORIES = [
    "Food",
    "Transportation",
    "Shopping",
    "Entertainment",
    "Education",
    "Bills",
    "Other"
]


# Load saved expenses
def load_expenses():
    if not DATA_FILE.exists():
        return []

    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        st.error("Unable to load expense data.")
        st.stop()


# Save expenses to JSON
def save_expenses(expenses):
    try:
        temp_file = DATA_FILE.with_suffix(".tmp")

        with open(temp_file, "w") as file:
            json.dump(expenses, file, indent=4)

        temp_file.replace(DATA_FILE)
        return True

    except OSError:
        st.error("Unable to save expenses.")
        return False


# Configure the webpage
st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Expense Tracker")
st.write("Track and manage your daily expenses.")

expenses = load_expenses()


# Dashboard
total = sum(expense["amount"] for expense in expenses)

col1, col2 = st.columns(2)

col1.metric("Total Spending", f"${total:,.2f}")
col2.metric("Number of Expenses", len(expenses))

st.divider()


# Add an expense
st.header("Add Expense")

with st.form("add_expense", clear_on_submit=True):

    amount = st.number_input(
        "Amount ($)",
        min_value=0.0,
        step=0.01,
        format="%.2f"
    )

    category = st.selectbox("Category", CATEGORIES)

    expense_date = st.date_input("Date", value=date.today())

    description = st.text_input("Description")

    submitted = st.form_submit_button("Add Expense")

    if submitted:

        if amount <= 0:
            st.error("Please enter an amount greater than zero.")

        else:
            new_expense = {
                "id": str(uuid.uuid4()),
                "amount": round(amount, 2),
                "category": category,
                "date": str(expense_date),
                "description": description
            }

            expenses.append(new_expense)

            if save_expenses(expenses):
                st.rerun()


st.divider()


# Display expense history
st.header("Expense History")

if expenses:

    df = pd.DataFrame(expenses)

    display_df = df[
        ["date", "category", "description", "amount"]
    ].copy()

    display_df.columns = [
        "Date",
        "Category",
        "Description",
        "Amount ($)"
    ]

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()


    # Select an expense to edit or delete
    st.header("Manage Expenses")

    expense_ids = [
        expense["id"] for expense in expenses
    ]

    def expense_label(expense_id):

        expense = next(
            e for e in expenses
            if e["id"] == expense_id
        )

        return (
            f'{expense["date"]} | '
            f'{expense["category"]} | '
            f'{expense["description"]} | '
            f'${expense["amount"]:.2f}'
        )

    selected_id = st.selectbox(
        "Select an expense",
        expense_ids,
        format_func=expense_label
    )

    selected_expense = next(
        expense for expense in expenses
        if expense["id"] == selected_id
    )


    # Edit expense
    with st.form(f"edit_{selected_id}"):

        new_amount = st.number_input(
            "Edit Amount ($)",
            min_value=0.0,
            value=float(selected_expense["amount"]),
            step=0.01,
            format="%.2f"
        )

        new_category = st.selectbox(
            "Edit Category",
            CATEGORIES,
            index=CATEGORIES.index(
                selected_expense["category"]
            )
        )

        new_date = st.date_input(
            "Edit Date",
            value=date.fromisoformat(
                selected_expense["date"]
            )
        )

        new_description = st.text_input(
            "Edit Description",
            value=selected_expense["description"]
        )

        update = st.form_submit_button("Update Expense")

        if update:

            if new_amount <= 0:
                st.error("Amount must be greater than zero.")

            else:
                selected_expense["amount"] = round(new_amount, 2)
                selected_expense["category"] = new_category
                selected_expense["date"] = str(new_date)
                selected_expense["description"] = new_description

                if save_expenses(expenses):
                    st.rerun()


    # Delete expense
    confirm_delete = st.checkbox(
        "Confirm deletion",
        key=f"delete_{selected_id}"
    )

    if st.button("Delete Expense", disabled=not confirm_delete):

        updated_expenses = [
            expense for expense in expenses
            if expense["id"] != selected_id
        ]

        if save_expenses(updated_expenses):
            st.rerun()

else:
    st.info("No expenses recorded yet. Add your first expense.")

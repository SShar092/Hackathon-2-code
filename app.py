
import streamlit as st
import pandas as pd
import json
import uuid
from pathlib import Path
from datetime import date

DATA_FILE = Path(__file__).with_name("expenses.json")
BUDGET_FILE = Path(__file__).with_name("budget.json")

CATEGORIES = [
    "Food",
    "Transportation",
    "Shopping",
    "Entertainment",
    "Education",
    "Bills",
    "Other"
]


# Configure the webpage
st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide"
)


# Load saved JSON data
def load_data(file_path, default):
    if not file_path.exists():
        return default

    try:
        with open(file_path, "r") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        st.error(f"Unable to load {file_path.name}.")
        st.stop()


# Save JSON data safely
def save_data(file_path, data):
    try:
        temp_file = file_path.with_suffix(".tmp")

        with open(temp_file, "w") as file:
            json.dump(data, file, indent=4)

        temp_file.replace(file_path)
        return True

    except OSError:
        st.error("Unable to save data.")
        return False


# Load expenses and budgets
expenses = load_data(DATA_FILE, [])
budgets = load_data(BUDGET_FILE, {})


# Display confirmation messages
if "message" in st.session_state:
    st.success(st.session_state.pop("message"))


# Main heading
st.title("💰 Expense Tracker")
st.write("Track your expenses and manage your monthly budget.")


# Create navigation tabs
dashboard, add_tab, manage_tab, budget_tab = st.tabs([
    "Dashboard",
    "Add Expense",
    "Manage Expenses",
    "Budget Settings"
])


# ==========================
# DASHBOARD
# ==========================

with dashboard:

    st.header("Spending Overview")

    selected_month = st.date_input(
        "Select a month",
        value=date.today(),
        key="dashboard_month"
    )

    month_key = selected_month.strftime("%Y-%m")

    monthly_expenses = [
        expense for expense in expenses
        if expense["date"].startswith(month_key)
    ]

    total_spending = round(
        sum(expense["amount"] for expense in expenses), 2
    )

    monthly_spending = round(
        sum(expense["amount"] for expense in monthly_expenses), 2
    )

    monthly_budget = budgets.get(month_key, 0)

    remaining_budget = round(
        monthly_budget - monthly_spending, 2
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Spending",
        f"${total_spending:,.2f}"
    )

    col2.metric(
        "Monthly Spending",
        f"${monthly_spending:,.2f}"
    )

    col3.metric(
        "Monthly Budget",
        f"${monthly_budget:,.2f}"
        if monthly_budget > 0 else "Not set"
    )

    col4.metric(
        "Remaining Budget",
        f"${remaining_budget:,.2f}"
        if monthly_budget > 0 else "Not set"
    )

    st.divider()


    # Budget progress and warnings
    st.subheader("Budget Progress")

    if monthly_budget > 0:

        percentage = monthly_spending / monthly_budget

        st.progress(min(percentage, 1.0))

        st.write(
            f"You have used {percentage * 100:.1f}% "
            "of your monthly budget."
        )

        if monthly_spending > monthly_budget:
            st.error("You have exceeded your monthly budget!")

        elif monthly_spending == monthly_budget:
            st.warning("You have reached your monthly budget.")

        elif percentage >= 0.8:
            st.warning("You are approaching your monthly budget.")

        else:
            st.success("You are within your monthly budget.")

    else:
        st.info("Set a monthly budget in Budget Settings.")

    st.divider()


    # Spending by category
    st.subheader("Spending by Category")

    if monthly_expenses:

        monthly_df = pd.DataFrame(monthly_expenses)

        category_totals = monthly_df.groupby(
            "category"
        )["amount"].sum()

        st.bar_chart(category_totals)

    else:
        st.info("No expenses recorded for this month.")

    st.divider()


    # Monthly spending chart
    st.subheader("Monthly Spending History")

    if expenses:

        history_df = pd.DataFrame(expenses)

        history_df["month"] = pd.to_datetime(
            history_df["date"]
        ).dt.strftime("%Y-%m")

        monthly_totals = history_df.groupby(
            "month"
        )["amount"].sum()

        st.bar_chart(monthly_totals)

    else:
        st.info("Add expenses to view spending history.")

    st.divider()


    # Recent expenses
    st.subheader("Recent Expenses")

    if expenses:

        recent_df = pd.DataFrame(expenses)

        recent_df = recent_df.sort_values(
            "date", ascending=False
        ).head(5)

        st.dataframe(
            recent_df[
                ["date", "category", "description", "amount"]
            ],
            hide_index=True,
            use_container_width=True
        )

    else:
        st.info("No recent expenses.")


# ==========================
# ADD EXPENSE
# ==========================

with add_tab:

    st.header("Add Expense")

    with st.form("add_expense", clear_on_submit=True):

        amount = st.number_input(
            "Amount ($)",
            min_value=0.0,
            step=0.01,
            format="%.2f"
        )

        category = st.selectbox(
            "Category",
            CATEGORIES
        )

        expense_date = st.date_input(
            "Date",
            value=date.today()
        )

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

                if save_data(DATA_FILE, expenses):

                    st.session_state["message"] = (
                        "Expense added successfully!"
                    )

                    st.rerun()


# ==========================
# MANAGE EXPENSES
# ==========================

with manage_tab:

    st.header("Expense History")

    if expenses:

        df = pd.DataFrame(expenses)

        df["date"] = pd.to_datetime(df["date"])


        # Filter expenses
        st.subheader("Filter Expenses")

        col1, col2, col3 = st.columns(3)

        with col1:

            category_filter = st.selectbox(
                "Filter by Category",
                ["All Categories"] + CATEGORIES
            )

        with col2:

            start_date = st.date_input(
                "Start Date",
                value=df["date"].min().date()
            )

        with col3:

            end_date = st.date_input(
                "End Date",
                value=df["date"].max().date()
            )

        filtered_df = df.copy()

        if category_filter != "All Categories":

            filtered_df = filtered_df[
                filtered_df["category"] == category_filter
            ]

        if start_date > end_date:

            st.error("Start date must be before or equal to end date.")
            filtered_df = filtered_df.iloc[0:0]

        else:

            filtered_df = filtered_df[
                (filtered_df["date"].dt.date >= start_date) &
                (filtered_df["date"].dt.date <= end_date)
            ]

        filtered_total = filtered_df["amount"].sum()

        st.metric(
            "Filtered Spending",
            f"${filtered_total:,.2f}"
        )

        display_df = filtered_df[
            ["date", "category", "description", "amount"]
        ].copy()

        display_df["date"] = display_df["date"].dt.date

        display_df.columns = [
            "Date",
            "Category",
            "Description",
            "Amount ($)"
        ]

        st.dataframe(
            display_df,
            hide_index=True,
            use_container_width=True
        )

        st.divider()


        # Edit and delete expenses
        st.subheader("Edit or Delete Expenses")

        expense_ids = filtered_df["id"].tolist()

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

        if expense_ids:

            selected_id = st.selectbox(
                "Select an expense",
                expense_ids,
                format_func=expense_label
            )

            selected_expense = next(
                expense for expense in expenses
                if expense["id"] == selected_id
            )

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

                update = st.form_submit_button(
                    "Update Expense"
                )

                if update:

                    if new_amount <= 0:
                        st.error("Amount must be greater than zero.")

                    else:

                        selected_expense["amount"] = round(
                            new_amount, 2
                        )

                        selected_expense["category"] = new_category
                        selected_expense["date"] = str(new_date)
                        selected_expense["description"] = new_description

                        if save_data(DATA_FILE, expenses):

                            st.session_state["message"] = (
                                "Expense updated successfully!"
                            )

                            st.rerun()


            # Delete expense
            confirm_delete = st.checkbox(
                "Confirm deletion",
                key=f"delete_{selected_id}"
            )

            if st.button(
                "Delete Expense",
                disabled=not confirm_delete
            ):

                updated_expenses = [
                    expense for expense in expenses
                    if expense["id"] != selected_id
                ]

                if save_data(DATA_FILE, updated_expenses):

                    st.session_state["message"] = (
                        "Expense deleted successfully!"
                    )

                    st.rerun()

        else:
            st.info("No expenses match your filters.")

    else:
        st.info("No expenses recorded yet.")


# ==========================
# BUDGET SETTINGS
# ==========================

with budget_tab:

    st.header("Monthly Budget Settings")

    st.write("Set a spending limit for each month.")

    budget_month = st.date_input(
        "Select Budget Month",
        value=date.today(),
        key="budget_month"
    )

    budget_key = budget_month.strftime("%Y-%m")

    current_budget = budgets.get(budget_key, 0)

    with st.form(f"budget_form_{budget_key}"):

        new_budget = st.number_input(
            "Monthly Budget ($)",
            min_value=0.0,
            value=float(current_budget),
            step=10.0,
            format="%.2f"
        )

        save_budget = st.form_submit_button("Save Budget")

        if save_budget:

            if new_budget <= 0:
                st.error("Please enter a budget greater than zero.")

            else:

                budgets[budget_key] = round(new_budget, 2)

                if save_data(BUDGET_FILE, budgets):

                    st.session_state["message"] = (
                        "Monthly budget saved successfully!"
                    )

                    st.rerun()

    st.divider()

    st.subheader("Saved Monthly Budgets")

    if budgets:

        budget_df = pd.DataFrame(
            list(sorted(budgets.items())),
            columns=["Month", "Budget ($)"]
        )

        st.dataframe(
            budget_df,
            hide_index=True,
            use_container_width=True
        )

    else:
        st.info("No monthly budgets have been set.")


import streamlit as st
import pandas as pd
import json
import uuid
from pathlib import Path
from datetime import date

# Files used to store application data
DATA_FILE = Path(__file__).with_name("expenses.json")
BUDGET_FILE = Path(__file__).with_name("budget.json")
SAVINGS_FILE = Path(__file__).with_name("savings.json")

# Available expense categories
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


# ==========================
# DATA STORAGE
# ==========================

# Load information from a JSON file
def load_data(file_path, default):

    if not file_path.exists():
        return default

    try:
        with open(file_path, "r") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        st.error(f"Unable to load {file_path.name}.")
        st.stop()


# Save information safely using a temporary file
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


# Load all previously saved information
expenses = load_data(DATA_FILE, [])
budgets = load_data(BUDGET_FILE, {})
savings = load_data(SAVINGS_FILE, [])


# Display confirmation messages after changes
if "message" in st.session_state:
    st.success(st.session_state.pop("message"))


# ==========================
# MAIN INTERFACE
# ==========================

st.title("💰 Expense Tracker")
st.write(
    "Track expenses, manage monthly budgets "
    "and monitor your savings goals."
)

# Sidebar information
with st.sidebar:

    st.header("Expense Tracker")

    st.write("Manage your finances in one place.")

    st.divider()

    st.subheader("Quick Summary")

    st.metric(
        "Total Expenses",
        len(expenses)
    )

    st.metric(
        "Total Spending",
        f'${sum(e["amount"] for e in expenses):,.2f}'
    )

    st.metric(
        "Savings Goals",
        len(savings)
    )

    st.divider()

    st.subheader("Appearance")

    st.write(
        "To change the appearance, open the "
        "three-dot menu in the top-right corner "
        "and select Settings, then Theme."
    )


# Create navigation tabs
dashboard, add_tab, manage_tab, budget_tab, savings_tab = st.tabs([
    "Dashboard",
    "Add Expense",
    "Manage Expenses",
    "Budget Settings",
    "Savings Goals"
])


# ==========================
# DASHBOARD
# ==========================

with dashboard:

    st.header("Spending Overview")

    selected_month = st.date_input(
        "Select a date within the month",
        value=date.today(),
        key="dashboard_month"
    )

    month_key = selected_month.strftime("%Y-%m")

    # Find expenses belonging to the selected month
    monthly_expenses = [
        expense for expense in expenses
        if expense["date"].startswith(month_key)
    ]

    # Calculate spending totals
    total_spending = round(
        sum(e["amount"] for e in expenses), 2
    )

    monthly_spending = round(
        sum(e["amount"] for e in monthly_expenses), 2
    )

    monthly_budget = budgets.get(month_key, 0)

    remaining_budget = round(
        monthly_budget - monthly_spending, 2
    )

    # Display dashboard statistics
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

    # Display budget progress
    st.subheader("Budget Progress")

    if monthly_budget > 0:

        percentage = monthly_spending / monthly_budget

        st.progress(min(percentage, 1.0))

        st.write(
            f"You have used {percentage * 100:.1f}% "
            "of your monthly budget."
        )

        if monthly_spending > monthly_budget:

            st.error(
                "You have exceeded your monthly budget!"
            )

        elif monthly_spending == monthly_budget:

            st.warning(
                "You have reached your monthly budget."
            )

        elif percentage >= 0.8:

            st.warning(
                "You are approaching your monthly budget."
            )

        else:

            st.success(
                "You are within your monthly budget."
            )

    else:

        st.info(
            "Set a monthly budget in Budget Settings."
        )

    st.divider()

    # Display spending charts
    chart1, chart2 = st.columns(2)

    with chart1:

        st.subheader("Spending by Category")

        if monthly_expenses:

            monthly_df = pd.DataFrame(monthly_expenses)

            category_totals = monthly_df.groupby(
                "category"
            )["amount"].sum()

            st.bar_chart(category_totals)

        else:

            st.info(
                "No expenses recorded for this month."
            )

    with chart2:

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

            st.info(
                "Add expenses to view spending history."
            )

    st.divider()

    # Display the five most recent expenses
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

    st.divider()

    # Display savings summary
    st.subheader("Savings Overview")

    if savings:

        total_saved = sum(
            goal["saved"] for goal in savings
        )

        total_target = sum(
            goal["target"] for goal in savings
        )

        completed_goals = sum(
            1 for goal in savings
            if goal["saved"] >= goal["target"]
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Saved",
            f"${total_saved:,.2f}"
        )

        col2.metric(
            "Total Savings Target",
            f"${total_target:,.2f}"
        )

        col3.metric(
            "Completed Goals",
            f"{completed_goals}/{len(savings)}"
        )

    else:

        st.info(
            "Create a savings goal in the Savings Goals tab."
        )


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

        submitted = st.form_submit_button(
            "Add Expense"
        )

        if submitted:

            # Validate the expense amount
            if amount <= 0:

                st.error(
                    "Please enter an amount greater than zero."
                )

            else:

                # Create a new expense with a unique ID
                new_expense = {
                    "id": str(uuid.uuid4()),
                    "amount": round(amount, 2),
                    "category": category,
                    "date": str(expense_date),
                    "description": description
                }

                updated_expenses = expenses + [new_expense]

                if save_data(DATA_FILE, updated_expenses):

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

        # Expense filtering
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

        # Apply category filter
        if category_filter != "All Categories":

            filtered_df = filtered_df[
                filtered_df["category"] == category_filter
            ]

        # Apply date filter
        if start_date > end_date:

            st.error(
                "Start date must be before or equal to end date."
            )

            filtered_df = filtered_df.iloc[0:0]

        else:

            filtered_df = filtered_df[
                (filtered_df["date"].dt.date >= start_date) &
                (filtered_df["date"].dt.date <= end_date)
            ]

        # Calculate the total of filtered expenses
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


        # ==========================
        # CSV EXPORT - WEEK 4
        # ==========================

        st.subheader("Export Expenses")

        export1, export2 = st.columns(2)

        # Export only the filtered expenses
        with export1:

            filtered_csv = display_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="Download Filtered Expenses",
                data=filtered_csv,
                file_name="filtered_expenses.csv",
                mime="text/csv",
                disabled=filtered_df.empty
            )

        # Export all recorded expenses
        with export2:

            all_csv = df[
                ["date", "category", "description", "amount"]
            ].to_csv(index=False).encode("utf-8")

            st.download_button(
                label="Download All Expenses",
                data=all_csv,
                file_name="all_expenses.csv",
                mime="text/csv"
            )

        st.divider()


        # ==========================
        # EDIT AND DELETE EXPENSES
        # ==========================

        st.subheader("Edit or Delete Expenses")

        expense_ids = filtered_df["id"].tolist()

        # Display readable expense information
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

            # Form for editing the selected expense
            with st.form(f"edit_{selected_id}"):

                new_amount = st.number_input(
                    "Edit Amount ($)",
                    min_value=0.0,
                    value=float(selected_expense["amount"]),
                    step=0.01,
                    format="%.2f",
                    key=f"amount_{selected_id}"
                )

                new_category = st.selectbox(
                    "Edit Category",
                    CATEGORIES,
                    index=CATEGORIES.index(
                        selected_expense["category"]
                    ),
                    key=f"category_{selected_id}"
                )

                new_date = st.date_input(
                    "Edit Date",
                    value=date.fromisoformat(
                        selected_expense["date"]
                    ),
                    key=f"date_{selected_id}"
                )

                new_description = st.text_input(
                    "Edit Description",
                    value=selected_expense["description"],
                    key=f"description_{selected_id}"
                )

                update = st.form_submit_button(
                    "Update Expense"
                )

                if update:

                    if new_amount <= 0:

                        st.error(
                            "Amount must be greater than zero."
                        )

                    else:

                        updated_expenses = [
                            dict(
                                expense,
                                amount=round(new_amount, 2),
                                category=new_category,
                                date=str(new_date),
                                description=new_description
                            )
                            if expense["id"] == selected_id
                            else expense
                            for expense in expenses
                        ]

                        if save_data(DATA_FILE, updated_expenses):

                            st.session_state["message"] = (
                                "Expense updated successfully!"
                            )

                            st.rerun()

            # Confirm before deleting an expense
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
        "Select a date within the budget month",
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
            format="%.2f",
            key=f"budget_amount_{budget_key}"
        )

        save_budget = st.form_submit_button(
            "Save Budget"
        )

        if save_budget:

            if new_budget <= 0:

                st.error(
                    "Please enter a budget greater than zero."
                )

            else:

                updated_budgets = budgets.copy()

                updated_budgets[budget_key] = round(
                    new_budget, 2
                )

                if save_data(BUDGET_FILE, updated_budgets):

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


# ==========================
# SAVINGS GOALS - WEEK 4
# ==========================

with savings_tab:

    st.header("Savings Goals")

    st.write(
        "Create savings goals and manually track your progress."
    )

    # Create a new savings goal
    with st.form("create_savings_goal", clear_on_submit=True):

        goal_name = st.text_input("Goal Name")

        target_amount = st.number_input(
            "Target Amount ($)",
            min_value=0.0,
            step=10.0,
            format="%.2f"
        )

        starting_amount = st.number_input(
            "Amount Already Saved ($)",
            min_value=0.0,
            step=10.0,
            format="%.2f"
        )

        create_goal = st.form_submit_button(
            "Create Savings Goal"
        )

        if create_goal:

            if not goal_name.strip():

                st.error("Please enter a goal name.")

            elif target_amount <= 0:

                st.error(
                    "Target amount must be greater than zero."
                )

            else:

                new_goal = {
                    "id": str(uuid.uuid4()),
                    "name": goal_name.strip(),
                    "target": round(target_amount, 2),
                    "saved": round(starting_amount, 2)
                }

                updated_savings = savings + [new_goal]

                if save_data(SAVINGS_FILE, updated_savings):

                    st.session_state["message"] = (
                        "Savings goal created successfully!"
                    )

                    st.rerun()

    st.divider()

    st.subheader("Your Savings Goals")

    if savings:

        # Display every savings goal
        for goal in savings:

            with st.container(border=True):

                st.subheader(goal["name"])

                remaining = max(
                    goal["target"] - goal["saved"], 0
                )

                progress = goal["saved"] / goal["target"]

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Saved",
                    f'${goal["saved"]:,.2f}'
                )

                col2.metric(
                    "Target",
                    f'${goal["target"]:,.2f}'
                )

                col3.metric(
                    "Remaining",
                    f"${remaining:,.2f}"
                )

                # Display savings progress
                st.progress(min(progress, 1.0))

                st.write(
                    f"{progress * 100:.1f}% completed"
                )

                if goal["saved"] >= goal["target"]:

                    st.success("Savings goal completed!")

                # Update the savings amount
                with st.form(f'update_goal_{goal["id"]}'):

                    new_saved = st.number_input(
                        "Update Total Amount Saved ($)",
                        min_value=0.0,
                        value=float(goal["saved"]),
                        step=10.0,
                        format="%.2f",
                        key=f'saved_{goal["id"]}'
                    )

                    update_goal = st.form_submit_button(
                        "Update Savings"
                    )

                    if update_goal:

                        updated_savings = [
                            dict(g, saved=round(new_saved, 2))
                            if g["id"] == goal["id"]
                            else g
                            for g in savings
                        ]

                        if save_data(
                            SAVINGS_FILE, updated_savings
                        ):

                            st.session_state["message"] = (
                                "Savings updated successfully!"
                            )

                            st.rerun()

                # Confirm before deleting a goal
                confirm_goal_delete = st.checkbox(
                    "Confirm goal deletion",
                    key=f'confirm_goal_{goal["id"]}'
                )

                if st.button(
                    "Delete Goal",
                    key=f'delete_goal_{goal["id"]}',
                    disabled=not confirm_goal_delete
                ):

                    updated_savings = [
                        g for g in savings
                        if g["id"] != goal["id"]
                    ]

                    if save_data(
                        SAVINGS_FILE, updated_savings
                    ):

                        st.session_state["message"] = (
                            "Savings goal deleted successfully!"
                        )

                        st.rerun()

    else:

        st.info("You have not created any savings goals yet.")

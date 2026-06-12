import os
import pandas as pd
import numpy as np

def load_data():
    """
    Loads the Indian Finance Transactions dataset.
    First checks the user's local path, then falls back to the workspace copy.
    """
    user_path = r"C:\Users\user\Downloads\Indian_Finance_Transactions_2024 (1).csv"
    local_path = os.path.join("data", "Indian_Finance_Transactions_2024.csv")
    
    if os.path.exists(user_path):
        df = pd.read_csv(user_path)
    elif os.path.exists(local_path):
        df = pd.read_csv(local_path)
    else:
        raise FileNotFoundError("Indian Finance Transactions 2024 CSV file not found.")
        
    return preprocess_data(df)

def preprocess_data(df):
    """
    Cleans and processes the dataset, adding engineered features.
    """
    # Parse date column
    df['date'] = pd.to_datetime(df['date'])
    
    # Sort chronologically
    df = df.sort_values('date').reset_index(drop=True)
    
    # Normalize transaction type column to standard Income/Expense labels
    df['type'] = df['transaction_type'].map({'Credit': 'Income', 'Debit': 'Expense'})
    
    # Year-Month for time-series aggregation
    df['year_month'] = df['date'].dt.strftime('%Y-%m')
    
    # Day name for day-of-week sorting
    df['day_name'] = df['date'].dt.day_name()
    
    # Fix anomaly columns just in case
    df['is_anomaly'] = df['is_anomaly'].astype(bool)
    df['is_recurring'] = df['is_recurring'].astype(bool)
    df['is_weekend'] = df['is_weekend'].astype(bool)
    
    return df

def get_savings_suggestions(df, user_name="All Users"):
    """
    Dynamically analyzes the transactions and returns 5-8 tailored financial recommendations.
    Returns list of dicts: [{'title': str, 'description': str, 'impact': str, 'level': str}]
    """
    # Filter by user if specified
    if user_name != "All Users":
        user_df = df[df['user_name'] == user_name].copy()
    else:
        user_df = df.copy()
        
    suggestions = []
    
    if len(user_df) == 0:
        return suggestions
        
    # Pre-calculate main values
    income_df = user_df[user_df['type'] == 'Income']
    expense_df = user_df[user_df['type'] == 'Expense']
    
    total_income = income_df['amount'].sum()
    total_expense = expense_df['amount'].sum()
    
    # Avoid divide by zero
    if total_income == 0:
        total_income = 1.0
        
    savings = total_income - total_expense
    savings_rate = (savings / total_income) * 100
    
    # 1. Savings Rate Check
    if savings_rate < 20:
        suggestions.append({
            'title': 'Optimize Savings Buffer',
            'description': f"Your savings rate is {savings_rate:.1f}%, which falls below the recommended 20% benchmark. Try automating a savings transfer of 20% on your salary credit day before spending.",
            'impact': 'High Impact',
            'level': 'Warning'
        })
    else:
        suggestions.append({
            'title': 'Maximize Wealth Generation',
            'description': f"Great job! Your savings rate is healthy at {savings_rate:.1f}%. Since you exceed the 20% benchmark, consider routing the surplus ₹{savings:,.0f} into low-cost index funds or high-yield savings instruments.",
            'impact': 'Medium Impact',
            'level': 'Success'
        })
        
    # 2. Food & Dining / Discretionary Spending Check
    discretionary_categories = ['Food & Dining', 'Shopping', 'Entertainment', 'Travel & Leisure']
    disc_spend = expense_df[expense_df['category'].isin(discretionary_categories)]['amount'].sum()
    disc_ratio = (disc_spend / total_expense) * 100 if total_expense > 0 else 0
    
    if disc_ratio > 40:
        savings_boost = disc_spend * 0.10
        suggestions.append({
            'title': 'Trim Discretionary Spending',
            'description': f"Discretionary categories (Food, Shopping, Entertainment, Travel) account for {disc_ratio:.1f}% of your expenses. Trimming these by just 10% could increase your savings by ₹{savings_boost:,.0f} per year.",
            'impact': 'High Impact',
            'level': 'Caution'
        })
        
    # 3. Category MoM Growth Check
    # Find category with highest spend increase in latest months
    monthly_cat_spend = expense_df.groupby(['year_month', 'category'])['amount'].sum().reset_index()
    months = sorted(monthly_cat_spend['year_month'].unique())
    
    if len(months) >= 2:
        m_curr, m_prev = months[-1], months[-2]
        curr_spend = monthly_cat_spend[monthly_cat_spend['year_month'] == m_curr]
        prev_spend = monthly_cat_spend[monthly_cat_spend['year_month'] == m_prev]
        
        merged = pd.merge(curr_spend, prev_spend, on='category', suffixes=('_curr', '_prev'))
        merged['increase'] = merged['amount_curr'] - merged['amount_prev']
        merged['increase_pct'] = (merged['increase'] / merged['amount_prev']) * 100
        
        # Filter for positive increase, sort by percentage increase
        surging = merged[merged['increase'] > 1000].sort_values(by='increase_pct', ascending=False)
        
        if not surging.empty:
            top_surge = surging.iloc[0]
            suggestions.append({
                'title': f"Address Surging {top_surge['category']} Expenses",
                'description': f"Your spend on {top_surge['category']} increased by {top_surge['increase_pct']:.1f}% in {m_curr} compared to {m_prev}. We recommend setting a weekly limit for this category to stabilize your outflow.",
                'impact': 'Medium Impact',
                'level': 'Warning'
            })
            
    # 4. Recurring Expenses Check
    recurring_expense = expense_df[expense_df['is_recurring'] == True]['amount'].sum()
    rec_ratio = (recurring_expense / total_income) * 100
    
    if rec_ratio > 30:
        suggestions.append({
            'title': 'Audit Fixed Commitments',
            'description': f"Fixed recurring bills and subscriptions consume {rec_ratio:.1f}% of your monthly income. Run a audit of active subscriptions and cancel membership plans that have not been used in the past 60 days.",
            'impact': 'High Impact',
            'level': 'Caution'
        })
        
    # 5. Anomaly Alert
    anomalies = user_df[user_df['is_anomaly'] == True]
    if len(anomalies) > 0:
        latest_anomaly = anomalies.sort_values(by='date', ascending=False).iloc[0]
        reason_str = f" ({latest_anomaly['anomaly_reason']})" if pd.notna(latest_anomaly['anomaly_reason']) else ""
        suggestions.append({
            'title': 'Verify Anomalous Outflows',
            'description': f"An unusual transaction of ₹{latest_anomaly['amount']:,.0f} was flagged at {latest_anomaly['merchant_name']}{reason_str} on {latest_anomaly['date'].strftime('%Y-%m-%d')}. Check your account statement to confirm authorization.",
            'impact': 'Critical Impact',
            'level': 'Critical'
        })
        
    # 6. Payment Mode Optimization (UPI impulse buy trigger)
    upi_spend = expense_df[expense_df['payment_mode'] == 'UPI']['amount'].sum()
    upi_pct = (upi_spend / total_expense) * 100 if total_expense > 0 else 0
    if upi_pct > 50:
        suggestions.append({
            'title': 'UPI Friction Check',
            'description': f"UPI accounts for {upi_pct:.1f}% of your expenses. Because instant mobile payments remove purchasing friction, consider setting a daily UPI spending limit in your banking app to curb impulse buys.",
            'impact': 'Medium Impact',
            'level': 'Info'
        })
        
    # 7. Financial Health Score Advisor
    avg_health_score = user_df['financial_health_score'].mean()
    if avg_health_score < 65:
        suggestions.append({
            'title': 'Revitalize Financial Health Score',
            'description': f"Your average Financial Health Score is {avg_health_score:.1f}/100. Improving this score requires reducing your credit utilization ratio, clearing card balances before due dates, and avoiding late penalties.",
            'impact': 'High Impact',
            'level': 'Warning'
        })
    elif avg_health_score >= 80:
        suggestions.append({
            'title': 'Maintain Stellar Financial Health',
            'description': f"Excellent! Your financial health score is in the top tier at {avg_health_score:.1f}/100. Keep maintaining a high savings buffer and low credit card utilization to sustain this rating.",
            'impact': 'Low Impact',
            'level': 'Success'
        })
        
    # 8. Investments check
    investments_spend = expense_df[expense_df['category'] == 'Investments & Savings']['amount'].sum()
    investments_pct = (investments_spend / total_income) * 100
    if investments_pct < 10:
        suggestions.append({
            'title': 'Accelerate Long-term Investments',
            'description': f"You are allocating only {investments_pct:.1f}% of your income to investments. We suggest scaling this up towards 15% by setting up automated Systematic Investment Plans (SIPs) for equity mutual funds.",
            'impact': 'High Impact',
            'level': 'Warning'
        })
        
    # If we have less than 5 suggestions for some reason, append a general check
    while len(suggestions) < 5:
        suggestions.append({
            'title': 'Establish Emergency Reserve',
            'description': 'Ensure you maintain an emergency liquid fund equal to at least 6 months of your non-discretionary living expenses (housing, loans, food) in a high-yield savings account.',
            'impact': 'High Impact',
            'level': 'Info'
        })
        
    return suggestions[:8]  # Limit to max 8 recommendations

def generate_all_transactions_summary(fdf):
    if fdf.empty:
        return "No transactions are available for this selection."
    
    start_date = fdf['date'].min().strftime('%d %b %Y')
    end_date = fdf['date'].max().strftime('%d %b %Y')
    count = len(fdf)
    volume = fdf['amount'].sum()
    
    inc_df = fdf[fdf['type'] == 'Income']
    exp_df = fdf[fdf['type'] == 'Expense']
    
    income = inc_df['amount'].sum()
    expense = exp_df['amount'].sum()
    savings = income - expense
    savings_rate = (savings / income * 100) if income > 0 else 0.0
    
    top_merchant = fdf.groupby("merchant_name")["amount"].sum().idxmax() if not fdf.empty else "N/A"
    
    weekend_df = fdf[fdf['is_weekend'] == True]
    weekend_pct = (weekend_df['amount'].sum() / volume * 100) if volume > 0 else 0.0
    weekend_status = "highly active weekend" if weekend_pct > 35 else "steady, weekday-heavy"
    
    anom_count = len(fdf[fdf['is_anomaly'] == True])
    anom_amt = fdf[fdf['is_anomaly'] == True]['amount'].sum()
    
    text = (
        f"For the period from {start_date} to {end_date}, a total of {count:,} transactions were processed across credit "
        f"and debit accounts, representing a total financial throughput of ₹{volume:,.2f}. The portfolio generated "
        f"₹{income:,.2f} in incoming credit cash flows against ₹{expense:,.2f} in total debit outflows, leading to a net savings "
        f"of ₹{savings:,.2f}. This represents a Savings Rate of {savings_rate:.1f}%. "
    )
    if top_merchant != "N/A":
        text += f"Activity was highly focused around {top_merchant}, which was your top trading counterparty by value. "
    
    text += f"Weekend transactions accounted for {weekend_pct:.1f}% of total volume, indicating a {weekend_status} spending pattern. "
    
    if anom_count > 0:
        text += f"A total of {anom_count} transactions were flagged as anomalous, totaling ₹{anom_amt:,.2f} of irregular outflows."
    else:
        text += "No anomalous transactions were flagged in this scope, indicating a highly compliant and stable spending sequence."
        
    return text

def generate_debit_summary(exp_df):
    if exp_df.empty:
        return "No debit transactions are available for this selection."
        
    count = len(exp_df)
    total_exp = exp_df['amount'].sum()
    avg_exp = exp_df['amount'].mean()
    
    cat_grp = exp_df.groupby("category")["amount"].sum()
    if not cat_grp.empty:
        top_cat = cat_grp.idxmax()
        top_cat_amt = cat_grp.max()
        top_cat_pct = (top_cat_amt / total_exp * 100) if total_exp > 0 else 0.0
    else:
        top_cat, top_cat_amt, top_cat_pct = "N/A", 0.0, 0.0
        
    merchant_grp = exp_df.groupby("merchant_name")["amount"].sum()
    top_merchant = merchant_grp.idxmax() if not merchant_grp.empty else "N/A"
    
    mode_grp = exp_df.groupby("payment_mode")["amount"].sum()
    top_mode = mode_grp.idxmax() if not mode_grp.empty else "N/A"
    
    recurring_expense = exp_df[exp_df['is_recurring'] == True]['amount'].sum()
    recurring_pct = (recurring_expense / total_exp * 100) if total_exp > 0 else 0.0
    variable_pct = 100.0 - recurring_pct
    
    anom_count = len(exp_df[exp_df['is_anomaly'] == True])
    anom_amt = exp_df[exp_df['is_anomaly'] == True]['amount'].sum()
    
    text = (
        f"Total expenses stand at ₹{total_exp:,.2f} across {count:,} outflows, with an average transaction value of "
        f"₹{avg_exp:,.2f}. Outflows were heavily driven by the {top_cat} category, which consumed ₹{top_cat_amt:,.2f} "
        f"({top_cat_pct:.1f}% of total spend). "
    )
    if top_merchant != "N/A":
        text += f"The highest outbound flow was directed to {top_merchant}. "
        
    text += f"Payment channels were dominated by {top_mode}, representing the primary outbound corridor. "
    text += f"Fixed recurring commitments (bills, loans, EMIs) represented {recurring_pct:.1f}% of outflows, indicating that the remaining {variable_pct:.1f}% of spend was discretionary. "
    
    if anom_count > 0:
        text += f"A total of {anom_count} transactions were flagged as anomalous, totaling ₹{anom_amt:,.2f} of irregular outflows."
    else:
        text += "No anomalous outflows were flagged, indicating standard spending behavior."
        
    return text

def generate_credit_summary(inc_df):
    if inc_df.empty:
        return "No credit transactions are available for this selection."
        
    count = len(inc_df)
    total_inc = inc_df['amount'].sum()
    avg_inc = inc_df['amount'].mean()
    
    source_grp = inc_df.groupby("merchant_name")["amount"].sum()
    top_source = source_grp.idxmax() if not source_grp.empty else "N/A"
    
    mode_grp = inc_df.groupby("payment_mode")["amount"].sum()
    top_mode = mode_grp.idxmax() if not mode_grp.empty else "N/A"
    
    recurring_income = inc_df[inc_df['is_recurring'] == True]['amount'].sum()
    recurring_pct = (recurring_income / total_inc * 100) if total_inc > 0 else 0.0
    variable_pct = 100.0 - recurring_pct
    
    text = (
        f"Incoming credit flows generated a total of ₹{total_inc:,.2f} across {count:,} separate transactions. "
        f"The average credit size was ₹{avg_inc:,.2f}. The primary source of incoming funds was {top_source}, "
        f"representing the dominant channel of cash injection. Inbound transfers were mostly routed via {top_mode}. "
        f"Approximately {recurring_pct:.1f}% of total credits were classified as recurring salary or regular transfers, "
        f"providing a stable financial baseline, while {variable_pct:.1f}% was variable or one-time credit inflows."
    )
    
    return text

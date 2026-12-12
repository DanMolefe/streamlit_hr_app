import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Must be the first Streamlit command called in your app
st.set_page_config(layout="wide")

st.title("🛖 HR Analytics & Attrition Dashboard")

st.divider()

# 1. Generate Synthetic HR Data
def load_data():
    np.random.seed(42)
    n_employees = 500
    
    departments = ['Engineering', 'Sales', 'Marketing', 'HR', 'Finance', 'Operations']
    genders = ['Female', 'Male', 'Non-Binary']
    
    df = pd.DataFrame({
        'Employee_ID': range(1001, 1001 + n_employees),
        'Department': np.random.choice(departments, n_employees, p=[0.3, 0.25, 0.15, 0.08, 0.1, 0.12]),
        'Gender': np.random.choice(genders, n_employees, p=[0.48, 0.49, 0.03]),
        'Age': np.random.randint(22, 62, n_employees),
        'Tenure_Years': np.round(np.random.exponential(scale=4, size=n_employees), 1),
        'Salary': np.random.normal(loc=85000, scale=22000, size=n_employees).astype(int),
        'Satisfaction_Score': np.random.randint(1, 6, n_employees),
        'Attrition': np.random.choice(['Yes', 'No'], n_employees, p=[0.16, 0.84])
    })
    df['Salary'] = df['Salary'].clip(lower=42000)
    return df

df = load_data()

# 2. Filters (Placed inline in case the sandbox hides the sidebar)
with st.expander("Filter Data", expanded=True):
    f_col1, f_col2 = st.columns(2)
    selected_dept = f_col1.multiselect(
        "Select Department",
        options=df['Department'].unique(),
        default=df['Department'].unique()
    )
    selected_gender = f_col2.multiselect(
        "Select Gender",
        options=df['Gender'].unique(),
        default=df['Gender'].unique()
    )

filtered_df = df[(df['Department'].isin(selected_dept)) & (df['Gender'].isin(selected_gender))]

# 3. Top-Level KPI Metrics
total_employees = len(filtered_df)
attrition_count = len(filtered_df[filtered_df['Attrition'] == 'Yes'])
attrition_rate = (attrition_count / total_employees * 100) if total_employees > 0 else 0
avg_salary = filtered_df['Salary'].mean() if total_employees > 0 else 0
avg_tenure = filtered_df['Tenure_Years'].mean() if total_employees > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Active & Past Headcount", f"{total_employees:,}")
col2.metric("Attrition Rate", f"{attrition_rate:.1f}%")
col3.metric("Average Salary", f"${avg_salary:,.0f}")
col4.metric("Average Tenure", f"{avg_tenure:.1f} Yrs")

st.divider()

# 4. Visualizations
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Headcount & Attrition by Department")
    dept_attrition = filtered_df.groupby(['Department', 'Attrition']).size().reset_index(name='Count')
    fig_dept = px.bar(
        dept_attrition, 
        x='Department', 
        y='Count', 
        color='Attrition',
        barmode='group',
        color_discrete_map={'No': '#2E86C1', 'Yes': '#E74C3C'}
    )
    st.plotly_chart(fig_dept, use_container_width=True)

with chart_col2:
    st.subheader("Salary Distribution by Department")
    fig_sal = px.box(
        filtered_df, 
        x='Department', 
        y='Salary', 
        color='Department'
    )
    fig_sal.update_layout(showlegend=False)
    st.plotly_chart(fig_sal, use_container_width=True)

chart_col3, chart_col4 = st.columns(2)

with chart_col3:
    st.subheader("Attrition by Satisfaction Score")
    sat_attrition = filtered_df.groupby(['Satisfaction_Score', 'Attrition']).size().reset_index(name='Count')
    fig_sat = px.bar(
        sat_attrition,
        x='Satisfaction_Score',
        y='Count',
        color='Attrition',
        barmode='stack',
        color_discrete_map={'No': '#2E86C1', 'Yes': '#E74C3C'}
    )
    st.plotly_chart(fig_sat, use_container_width=True)

with chart_col4:
    st.subheader("Tenure vs. Salary")
    fig_scatter = px.scatter(
        filtered_df,
        x='Tenure_Years',
        y='Salary',
        color='Attrition',
        opacity=0.7,
        color_discrete_map={'No': '#2E86C1', 'Yes': '#E74C3C'}
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

# 5. Raw Data Table
with st.expander("View Underlying Employee Data"):
    st.dataframe(filtered_df, use_container_width=True)

import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Telco Churn Dashboard", layout="wide")
st.title("Telco Customer Churn Dashboard")

df = pd.read_csv("WA_Fn-UseC_-Telco-Customer-Churn.csv")
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
df = df.dropna(subset=["TotalCharges"]).drop_duplicates()
df["ChurnFlag"] = (df["Churn"] == "Yes").astype(int)
df["Tenure Band"] = pd.cut(df["tenure"], bins=[-1, 12, 24, 48, 72],
                           labels=["0-12 months", "13-24 months", "25-48 months", "49-72 months"])
df["Charges Band"] = pd.cut(df["MonthlyCharges"], bins=[0, 35, 70, 90, 120],
                            labels=["Up to 35", "35-70", "70-90", "Over 90"])

# Filter on the left side
genders = st.sidebar.multiselect("Gender", df["gender"].unique(), default=list(df["gender"].unique()))
df = df[df["gender"].isin(genders)]

# Big numbers on top
c1, c2, c3 = st.columns(3)
c1.metric("Total Customers", f"{len(df):,}")
c2.metric("Customers Who Left", f"{df['ChurnFlag'].sum():,}")
c3.metric("Churn Rate", f"{df['ChurnFlag'].mean() * 100:.1f}%")

def churn_rate(col):
    return df.groupby(col, observed=True)["ChurnFlag"].mean().mul(100).round(1).reset_index(name="Churn Rate (%)")

st.header("Question 1: Which contract types and internet services have the highest churn?")
col1, col2 = st.columns(2)
col1.plotly_chart(px.bar(churn_rate("Contract"), x="Contract", y="Churn Rate (%)",
                         title="Churn Rate by Contract Type"))
col2.plotly_chart(px.bar(churn_rate("InternetService"), x="InternetService", y="Churn Rate (%)",
                         title="Churn Rate by Internet Service"))

st.header("Question 2: Do customers with shorter tenure or higher monthly charges leave more?")
col3, col4 = st.columns(2)
col3.plotly_chart(px.bar(churn_rate("Tenure Band"), x="Tenure Band", y="Churn Rate (%)",
                         title="Churn Rate by Tenure"))
col4.plotly_chart(px.bar(churn_rate("Charges Band"), x="Charges Band", y="Churn Rate (%)",
                         title="Churn Rate by Monthly Charges"))

st.plotly_chart(px.pie(df, names="Churn", title="Customers Who Left vs Stayed"))

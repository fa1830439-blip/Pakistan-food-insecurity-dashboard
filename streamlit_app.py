import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Pakistan Food Insecurity Dashboard", layout="wide")
st.title("Pakistan District Food Insecurity Early-Warning Dashboard")
st.caption("Sample demonstration dashboard. Replace the sample CSV with verified official district-level data.")

@st.cache_data
def load_data():
    return pd.read_csv("data/food_insecurity_pakistan.csv")

df = load_data()

st.sidebar.header("Filters")
province = st.sidebar.multiselect("Province", options=sorted(df["province"].unique()), default=sorted(df["province"].unique()))
min_fies = st.sidebar.slider("Minimum FIES moderate/severe (%)", 0, 50, 0)

df = df[df["province"].isin(province) & (df["fies_moderate_severe_pct"] >= min_fies)]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Districts", len(df))
c2.metric("Average FIES", f"{df['fies_moderate_severe_pct'].mean():.1f}%")
c3.metric("High-Priority Districts", int((df["fies_moderate_severe_pct"] >= 20).sum()))
c4.metric("Average Poverty", f"{df['poverty_pct'].mean():.1f}%")

st.subheader("District Food Insecurity Risk")
fig = px.bar(
    df.sort_values("fies_moderate_severe_pct", ascending=False).head(20),
    x="fies_moderate_severe_pct", y="district", color="province",
    orientation="h", title="Top 20 Districts by Moderate/Severe Food Insecurity"
)
fig.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig, use_container_width=True)

st.subheader("District Detail Table")
st.dataframe(df, use_container_width=True)

st.subheader("Priority Districts for Further Assessment")
high_risk = df[df["fies_moderate_severe_pct"] >= 20].sort_values("fies_moderate_severe_pct", ascending=False)
st.dataframe(high_risk[[
    "district", "province", "fies_moderate_severe_pct", "poverty_pct",
    "stunting_pct", "food_inflation_pct", "improved_water_access_pct"
]], use_container_width=True)

st.info("Recommendation: prioritize high-FIES districts for food assistance, nutrition screening, price monitoring, and field verification.")

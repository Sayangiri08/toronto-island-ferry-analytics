import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Toronto Island Ferry Analytics", page_icon="⛴️", layout="wide")
st.title("Toronto Island Ferry Ticket Sales & Redemption Analytics")
st.caption("Prepared by Sayan Giri | Data Science Intern | Unified Mentor")

@st.cache_data
def load_data(uploaded_file):
    data = pd.read_csv(uploaded_file)
    data["Timestamp"] = pd.to_datetime(data["Timestamp"], errors="coerce")
    for col in ["Sales Count", "Redemption Count"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    data = data.dropna(subset=["Timestamp"]).copy()
    data[["Sales Count", "Redemption Count"]] = data[["Sales Count", "Redemption Count"]].fillna(0).clip(lower=0)
    data = data.sort_values("Timestamp")
    data["Net Movement"] = data["Sales Count"] - data["Redemption Count"]
    data["Hour"] = data["Timestamp"].dt.hour
    data["Day"] = data["Timestamp"].dt.day_name()
    data["Month"] = data["Timestamp"].dt.month_name()
    data["Day Type"] = np.where(data["Timestamp"].dt.dayofweek >= 5, "Weekend", "Weekday")
    data["Season"] = data["Timestamp"].dt.month.map({12:"Winter", 1:"Winter", 2:"Winter", 3:"Spring", 4:"Spring", 5:"Spring", 6:"Summer", 7:"Summer", 8:"Summer", 9:"Autumn", 10:"Autumn", 11:"Autumn"})
    return data

uploaded = st.sidebar.file_uploader("Upload ferry ticket CSV", type=["csv"])
if uploaded is None:
    st.info("Upload the provided Toronto Island Ferry Tickets.csv file to explore the dashboard.")
    st.stop()
data = load_data(uploaded)
min_date, max_date = data["Timestamp"].min().date(), data["Timestamp"].max().date()
date_range = st.sidebar.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1]) + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
    data = data[data["Timestamp"].between(start, end)]
if data.empty:
    st.warning("No records found for the selected date range.")
    st.stop()

sales = int(data["Sales Count"].sum())
redeemed = int(data["Redemption Count"].sum())
net = sales - redeemed
peak_hour = int(data.groupby("Hour")["Sales Count"].sum().idxmax())
c1,c2,c3,c4 = st.columns(4)
c1.metric("Tickets sold", f"{sales:,}")
c2.metric("Tickets redeemed", f"{redeemed:,}")
c3.metric("Net movement (sales − redemptions)", f"{net:,}")
c4.metric("Peak sales hour", f"{peak_hour:02d}:00–{peak_hour+1:02d}:00")

st.subheader("Ticket activity over time")
freq = st.selectbox("Aggregation", ["15 minutes", "Hourly", "Daily"], index=1)
rule = {"15 minutes":"15min", "Hourly":"1h", "Daily":"1D"}[freq]
ts = data.set_index("Timestamp")[["Sales Count","Redemption Count"]].resample(rule).sum().reset_index()
fig = px.line(ts, x="Timestamp", y=["Sales Count","Redemption Count"], title=f"Sales and redemptions — {freq}")
st.plotly_chart(fig, use_container_width=True)

left,right = st.columns(2)
with left:
    st.subheader("Average demand by hour")
    by_hour = data.groupby("Hour")[["Sales Count","Redemption Count"]].mean().reset_index()
    st.plotly_chart(px.line(by_hour, x="Hour", y=["Sales Count","Redemption Count"], markers=True), use_container_width=True)
with right:
    st.subheader("Demand by day of week")
    order=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    by_day=data.groupby("Day")[["Sales Count","Redemption Count"]].mean().reindex(order).reset_index()
    st.plotly_chart(px.bar(by_day, x="Day", y=["Sales Count","Redemption Count"], barmode="group"), use_container_width=True)

st.subheader("Seasonal comparison")
by_season=data.groupby("Season")[["Sales Count","Redemption Count"]].mean().reindex(["Winter","Spring","Summer","Autumn"]).reset_index()
st.plotly_chart(px.bar(by_season, x="Season", y=["Sales Count","Redemption Count"], barmode="group"), use_container_width=True)

st.subheader("Peak vs off-peak")
hourly=data.set_index("Timestamp")[["Sales Count","Redemption Count"]].resample("1h").sum()
hourly["Total Activity"]=hourly.sum(axis=1)
threshold=hourly["Total Activity"].quantile(.75)
hourly["Demand Band"]=np.where(hourly["Total Activity"]>=threshold,"Peak","Off-peak")
comparison=hourly.groupby("Demand Band")[["Sales Count","Redemption Count"]].mean().reindex(["Off-peak","Peak"]).reset_index()
st.plotly_chart(px.bar(comparison, x="Demand Band", y=["Sales Count","Redemption Count"], barmode="group"), use_container_width=True)
st.caption("Peak is defined as hourly combined activity at or above the selected period's 75th percentile.")

st.subheader("Four-hour rolling average")
roll=hourly[["Sales Count","Redemption Count"]].rolling(4,min_periods=1).mean().reset_index()
st.plotly_chart(px.line(roll, x="Timestamp", y=["Sales Count","Redemption Count"]), use_container_width=True)

st.subheader("Data preview")
st.dataframe(data.head(100), use_container_width=True)
st.download_button("Download filtered data", data.to_csv(index=False).encode("utf-8"), "filtered_ferry_data.csv", "text/csv")
st.caption("This app analyses uploaded historical data. It is not connected to a live ferry ticketing feed.")
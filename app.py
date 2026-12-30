import plotly.express as px
import streamlit as st

from queries import change_over, list_products, list_regions, price_history


def format_change(value):
    return "No data" if value is None else f"{value:+.1f}%"


st.set_page_config(page_title="Grocery Price Tracker", layout="wide")
st.title("Grocery Price Tracker")
st.write("Monthly average retail food and household prices across Canada.")

products = list_products()
left, right = st.columns(2)
product = left.selectbox("Product", products, index=products.index("Eggs, 1 dozen"))
region = right.selectbox("Region", list_regions())

history = price_history(product, region)

if history.empty:
    st.info("There is no data for this product in this region.")
else:
    latest = history.iloc[-1]
    first, second, third = st.columns(3)
    first.metric(f"Price in {latest['month']:%B %Y}", f"${latest['price']:.2f}", border=True)
    second.metric("Change over 1 year", format_change(change_over(history, 1)), border=True)
    third.metric("Change over 5 years", format_change(change_over(history, 5)), border=True)

    chart = px.line(history, x="month", y="price", labels={"month": "", "price": "Price ($)"})
    chart.update_traces(line_color="#1d4ed8", line_width=3, hovertemplate="%{x|%B %Y}: $%{y:.2f}<extra></extra>")
    chart.update_yaxes(tickprefix="$", tickformat=".2f")
    chart.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(chart)

st.caption("Source: Statistics Canada, Table 18-10-0245-01. Prices are not adjusted for inflation.")
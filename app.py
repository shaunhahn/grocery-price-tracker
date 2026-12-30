import plotly.express as px
import streamlit as st

from forecast import HORIZON, MIN_MONTHS, backtest, monthly_series, predict
from queries import change_over, latest_month, list_products, list_regions, price_history


def format_change(value):
    return "No data" if value is None else f"{value:+.1f}%"


@st.cache_data(show_spinner="Working out the forecast...")
def build_forecast(series):
    return predict(series), backtest(series)


st.set_page_config(page_title="Grocery Price Tracker", layout="wide")
st.title("Grocery Price Tracker")
st.write("Monthly average retail food and household prices across Canada.")

products = list_products()
left, right = st.columns(2)
product = left.selectbox("Product", products, index=products.index("Strawberries, 454 grams"))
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

    series = monthly_series(history)
    data_end = latest_month()
    can_forecast = len(series) >= MIN_MONTHS and latest["month"] == data_end

    if can_forecast:
        forecast, (model_error, baseline_error) = build_forecast(series)
        chart.add_scatter(
            x=[latest["month"], *forecast.index],
            y=[latest["price"], *forecast],
            mode="lines",
            name="Forecast",
            line=dict(color="#c2410c", width=3, dash="dash"),
            hovertemplate="%{x|%B %Y}: $%{y:.2f}<extra></extra>",
        )

    st.plotly_chart(chart)

    if can_forecast:
        st.subheader(f"Forecast for the next {HORIZON} months")
        first, second, third = st.columns(3)
        first.metric(f"Price in {forecast.index[-1]:%B %Y}", f"${forecast.iloc[-1]:.2f}", border=True)
        second.metric("Typical error of this forecast", f"{model_error:.1f}%", border=True)
        third.metric("Error if the price is assumed flat", f"{baseline_error:.1f}%", border=True)

        if model_error >= baseline_error:
            st.warning("For this product, the forecast has been no better than assuming the price stays the same.")
        st.caption("Errors are measured by forecasting past periods and comparing with the real prices.")
    else:
        st.info("There is not enough recent data to forecast this product in this region.")

st.caption("Source: Statistics Canada, Table 18-10-0245-01. Prices are not adjusted for inflation.")
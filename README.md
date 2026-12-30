# Grocery Price Tracker

A dashboard that shows how Canadian grocery prices have changed and forecasts the next six months.

Live demo: https://grocery-price-tracker-canada.streamlit.app

It covers 110 products across Canada, the provinces and two territorial capitals, from January 2017 to October 2026.

Built with Python, pandas, SQLite, statsmodels, Plotly and Streamlit.

## Forecast accuracy

The forecast uses Holt-Winters exponential smoothing. It was tested on national prices by forecasting four past six month periods and comparing the results with the real prices.

| Method | Average error |
|---|---|
| Holt-Winters | 4.48% |
| Last price repeated | 5.89% |

It was more accurate than the last price for 67 of the 110 products. The method was picked after comparing several on these same periods, so expect slightly higher errors on new data.

To run the test:

    .venv\Scripts\python evaluate.py

## Data

Statistics Canada, [Table 18-10-0245-01](https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810024501). To rebuild the database, place `18100245-eng.zip` in the project folder and run:

    .venv\Scripts\python prepare_data.py

## Screenshots

![Price history and forecast](screenshots/chart.png)

![Forecast accuracy](screenshots/forecast.png)
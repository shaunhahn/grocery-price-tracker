import sqlite3
from contextlib import closing

import pandas as pd

DATABASE = "data/prices.db"


def run_query(sql, params=()):
    with closing(sqlite3.connect(DATABASE)) as connection:
        return pd.read_sql_query(sql, connection, params=params)


def list_products():
    return run_query("SELECT name FROM products ORDER BY name")["name"].tolist()


def list_regions():
    regions = run_query("SELECT name FROM regions ORDER BY name = 'Canada' DESC, name")
    return regions["name"].tolist()


def price_history(product, region):
    history = run_query(
        """
        SELECT prices.month, prices.price
        FROM prices
        JOIN products ON products.id = prices.product_id
        JOIN regions ON regions.id = prices.region_id
        WHERE products.name = ? AND regions.name = ?
        ORDER BY prices.month
        """,
        (product, region),
    )
    history["month"] = pd.to_datetime(history["month"], format="%Y-%m")
    return history


def change_over(history, years):
    """Percent change from the same month a number of years before the latest one."""
    latest = history.iloc[-1]
    earlier = history[history["month"] == latest["month"] - pd.DateOffset(years=years)]
    if earlier.empty:
        return None
    return (latest["price"] / earlier.iloc[0]["price"] - 1) * 100


def latest_month():
    month = run_query("SELECT MAX(month) AS month FROM prices")["month"].iloc[0]
    return pd.to_datetime(month, format="%Y-%m")
import sqlite3
import zipfile
from contextlib import closing
from pathlib import Path

import pandas as pd

SOURCE = "18100245-eng.zip"
DATABASE = "data/prices.db"

SCHEMA = """
DROP TABLE IF EXISTS prices;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS regions;
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE regions (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE prices (
    product_id INTEGER NOT NULL REFERENCES products (id),
    region_id INTEGER NOT NULL REFERENCES regions (id),
    month TEXT NOT NULL,
    price REAL NOT NULL,
    PRIMARY KEY (product_id, region_id, month)
) WITHOUT ROWID;
"""


def load_source():
    with zipfile.ZipFile(SOURCE) as archive:
        with archive.open("18100245.csv") as file:
            return pd.read_csv(file, usecols=["REF_DATE", "GEO", "Products", "VALUE"])


def add_names(connection, table, names):
    ids = {name: number for number, name in enumerate(sorted(set(names)), start=1)}
    connection.executemany(f"INSERT INTO {table} (name, id) VALUES (?, ?)", ids.items())
    return ids


def main():
    data = load_source().dropna()
    Path(DATABASE).parent.mkdir(exist_ok=True)

    with closing(sqlite3.connect(DATABASE)) as connection:
        connection.executescript(SCHEMA)
        products = add_names(connection, "products", data["Products"])
        regions = add_names(connection, "regions", data["GEO"])
        rows = zip(
            data["Products"].map(products).tolist(),
            data["GEO"].map(regions).tolist(),
            data["REF_DATE"],
            data["VALUE"],
        )
        connection.executemany("INSERT INTO prices VALUES (?, ?, ?, ?)", rows)
        connection.commit()
        connection.execute("VACUUM")

    print(f"Saved {len(data):,} prices to {DATABASE}")


if __name__ == "__main__":
    main()
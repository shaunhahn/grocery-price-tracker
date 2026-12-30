import numpy as np

from forecast import HORIZON, TEST_PERIODS, backtest, monthly_series
from queries import list_products, price_history


def main():
    results = [backtest(monthly_series(price_history(p, "Canada"))) for p in list_products()]
    model, baseline = np.mean(results, axis=0)
    wins = sum(m < b for m, b in results)

    print(f"Products tested: {len(results)}")
    print(f"Test periods per product: {TEST_PERIODS} of {HORIZON} months each")
    print(f"Average error, model: {model:.2f}%")
    print(f"Average error, last price repeated: {baseline:.2f}%")
    print(f"Model was more accurate for {wins} of {len(results)} products")


if __name__ == "__main__":
    main()
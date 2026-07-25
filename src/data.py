"""data module — VolBank.

Fetch daily prices, compute log returns, and run data-quality checks for the
6-bank portfolio. This is the single source of the working returns series that
every downstream model (GARCH, LSTM, VaR) consumes.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yfinance as yf

# Repo-root-relative path to the processed-data folder.
PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"


def fetch_prices(tickers: list[str], start: str, end: str | None = None) -> pd.DataFrame:
    """Download daily *adjusted* close for `tickers` via the yfinance API.

    auto_adjust=True folds splits/dividends into the Close column, which is the
    correct price series for return calculations.
    """
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    close = raw["Close"].copy()
    if isinstance(close, pd.Series):  # single-ticker case
        close = close.to_frame()
    return close.sort_index()


def data_quality_report(prices: pd.DataFrame) -> pd.DataFrame:
    """Per-ticker coverage summary: first/last valid date, obs count, gaps."""
    return pd.DataFrame(
        {
            "first_date": prices.apply(lambda s: s.first_valid_index()),
            "last_date": prices.apply(lambda s: s.last_valid_index()),
            "n_obs": prices.notna().sum(),
            "n_missing_internal": prices.apply(
                lambda s: s.loc[s.first_valid_index() : s.last_valid_index()].isna().sum()
            ),
        }
    )


def align_common_start(prices: pd.DataFrame) -> pd.DataFrame:
    """Trim all series to the latest common first-valid date.

    Ensures every ticker has data from day one of the working window, so no
    series is silently padded/misaligned at the left edge.
    """
    common_start = prices.apply(lambda s: s.first_valid_index()).max()
    return prices.loc[common_start:]


def drop_dead_tickers(prices: pd.DataFrame) -> pd.DataFrame:
    """Drop columns that are entirely NaN (tickers that returned no data).

    Prevents downstream crashes (e.g. a zero-size array reaching a statistical
    test). Prints which tickers were dropped so the deviation is never silent.
    """
    dead = [c for c in prices.columns if prices[c].isna().all()]
    if dead:
        print(f"⚠ dropping tickers with no data: {dead}")
    return prices.drop(columns=dead)


def compute_log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Daily log returns: r_t = ln(P_t / P_{t-1})."""
    return np.log(prices / prices.shift(1)).dropna(how="all")


def save_returns(returns: pd.DataFrame, name: str = "log_returns.parquet") -> Path:
    """Persist the working returns series to data/processed/ as parquet."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    path = PROCESSED_DIR / name
    returns.to_parquet(path)
    return path


def load_returns(name: str = "log_returns.parquet") -> pd.DataFrame:
    """Load the saved returns series."""
    return pd.read_parquet(PROCESSED_DIR / name)

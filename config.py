# Central config — single source of truth
TICKERS = ["HDFCBANK.NS","ICICIBANK.NS","SBIN.NS",
           "AXISBANK.NS","KOTAKBANK.NS","INDUSINDBK.NS"]
BENCHMARK = "^NSEBANK"          # Bank Nifty (optional 7th series)
START = "2007-01-01"        # 2007 to include the 2008 crisis in training
TRAIN_END = "2021-12-31"        # fit window ends here
TEST_START = "2022-01-01"       # walk-forward test begins here
WEIGHTS = None                  # None = equal weight
REFIT_EVERY = 10                # retrain cadence (trading days)
VAR_LEVELS = [0.95, 0.99]
PORTFOLIO_VALUE = 1_000_000     # notional for VaR in currency units

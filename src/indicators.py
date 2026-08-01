import pandas as pd


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add yield indicators, keeping yields in percent and changes in bps."""
    if not {"Date", "Yield"}.issubset(df.columns):
        raise ValueError("Sunt necesare coloanele Date și Yield pentru indicatori.")

    out = df.copy()
    out["ChangeBps"] = out["Yield"].diff() * 100.0
    out["MA20"] = out["Yield"].rolling(window=20, min_periods=20).mean()
    out["MA60"] = out["Yield"].rolling(window=60, min_periods=60).mean()

    change_yield = out["Yield"].diff()
    average_gain = change_yield.clip(lower=0).rolling(14, min_periods=14).mean()
    average_loss = (-change_yield.clip(upper=0)).rolling(14, min_periods=14).mean()
    relative_strength = average_gain / average_loss
    rsi = 100.0 - (100.0 / (1.0 + relative_strength))
    rsi = rsi.mask((average_loss == 0) & (average_gain > 0), 100.0)
    rsi = rsi.mask((average_loss == 0) & (average_gain == 0), 50.0)
    out["RSI14"] = rsi
    out["VolatilityBps20"] = out["ChangeBps"].rolling(20, min_periods=20).std()
    return out

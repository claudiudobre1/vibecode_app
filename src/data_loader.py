from pathlib import Path
from typing import Tuple, Dict, List
from urllib.request import urlopen
import pandas as pd

FRED_DGS10_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10"


def _normalise_yield_data(df: pd.DataFrame) -> pd.DataFrame:
    """Return the FRED/local formats with the same Date/Yield schema."""
    renamed = df.rename(columns={"DATE": "Date", "DGS10": "Yield"}).copy()
    if not {"Date", "Yield"}.issubset(renamed.columns):
        raise ValueError("Datele trebuie să conțină coloanele Date și Yield.")

    renamed["Date"] = pd.to_datetime(renamed["Date"], errors="coerce")
    renamed["Yield"] = pd.to_numeric(renamed["Yield"], errors="coerce")
    return (
        renamed[["Date", "Yield"]]
        .dropna(subset=["Date", "Yield"])
        .drop_duplicates(subset=["Date"], keep="last")
        .sort_values("Date")
        .reset_index(drop=True)
    )


def load_yield_data(fallback_path: str | Path = "data/us10y_fallback.csv") -> Tuple[pd.DataFrame, Dict[str, str]]:
    """Try the official FRED DGS10 CSV, then use the bundled local file."""
    try:
        with urlopen(FRED_DGS10_CSV, timeout=8) as response:
            online_df = _normalise_yield_data(pd.read_csv(response))
        if online_df.empty:
            raise ValueError("Seria FRED nu conține observații valide.")
        return online_df, {
            "source": "FRED DGS10 (online)",
            "fallback_used": "no",
        }
    except Exception as exc:  # Network and malformed responses both require fallback.
        fallback_df = _normalise_yield_data(pd.read_csv(fallback_path))
        return fallback_df, {
            "source": f"fișier local de rezervă: {fallback_path}",
            "fallback_used": "yes",
            "online_error": str(exc),
        }


def validate_yield_data(df: pd.DataFrame) -> List[str]:
    """Return plain-language validation messages; an empty list means valid."""
    if df.empty:
        return ["Datele sunt goale."]

    messages: List[str] = []
    missing_columns = {"Date", "Yield"} - set(df.columns)
    if missing_columns:
        return [f"Lipsesc coloanele obligatorii: {', '.join(sorted(missing_columns))}."]
    if df["Date"].isna().any():
        messages.append("Există date calendaristice invalide sau lipsă.")
    if df["Yield"].isna().any():
        messages.append("Există valori de randament invalide sau lipsă.")
    if df["Date"].duplicated().any():
        messages.append("Există date calendaristice duplicate.")
    if not df["Date"].is_monotonic_increasing:
        messages.append("Observațiile nu sunt ordonate cronologic.")
    if ((df["Yield"] < 0) | (df["Yield"] > 25)).any():
        messages.append("Unele randamente sunt în afara intervalului de control -0%–25%; verifică sursa.")
    if len(df) < 60:
        messages.append("Sunt mai puțin de 60 de observații; MA60 nu va fi disponibilă.")
    return messages

"""
data_loader.py
All existing pandas analysis logic lives here — unchanged from the notebook.
Loads once at startup; all pages import from this module.
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings("ignore")

# ── Try pyjanitor for .clean_names(); fall back gracefully ──────────────────
try:
    import janitor  # noqa: F401
    HAS_JANITOR = True
except ImportError:
    HAS_JANITOR = False


def _clean_names(df: pd.DataFrame) -> pd.DataFrame:
    """Replicate janitor.clean_names(): lowercase + replace spaces/special chars with _."""
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(r"[\s\-/]", "_", regex=True)
        .str.replace(r"[^\w]", "", regex=True)
    )
    return df


def load_data(csv_path: str = "avocado.csv") -> pd.DataFrame:
    """
    Load and clean the avocado dataset.
    Mirrors the notebook's loading cell exactly.
    """
    raw = pd.read_csv(csv_path)

    if HAS_JANITOR:
        import janitor  # noqa: F811
        raw = raw.clean_names()
    else:
        raw = _clean_names(raw)

    avocado = (
        raw
        .assign(
            type=lambda d: d["type"].astype("category"),
            region=lambda d: d["region"].astype("category"),
            date=lambda d: pd.to_datetime(d["date"], dayfirst=True),
        )
        .query('region != "TotalUS"')
        .sort_values(["date", "region", "type"])
        .reset_index(drop=True)
    )

    # Derived time columns (notebook cell verbatim)
    avocado["year"]         = avocado["date"].dt.year
    avocado["month"]        = avocado["date"].dt.month
    avocado["month_name"]   = avocado["date"].dt.month_name()
    avocado["quarter"]      = avocado["date"].dt.quarter
    avocado["week_of_year"] = avocado["date"].dt.isocalendar().week.astype(int)

    # Super Bowl period column (Deep Dive 1 — notebook verbatim)
    avocado["period"] = avocado["month"].apply(
        lambda m: "Super Bowl Month (Feb)" if m == 2 else "Rest of Year"
    )

    return avocado


# ── Pre-aggregations shared across pages ────────────────────────────────────

def price_over_time(df: pd.DataFrame) -> pd.DataFrame:
    """Q4: weekly average price by type."""
    return (
        df.groupby(["date", "type"])["average_price"]
        .mean()
        .reset_index()
    )


def monthly_avg_price(df: pd.DataFrame) -> pd.DataFrame:
    """Q5: monthly seasonal pattern."""
    month_order = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ]
    out = (
        df.groupby(["month", "month_name", "type"])["average_price"]
        .mean()
        .reset_index()
    )
    out["month_name"] = pd.Categorical(out["month_name"], categories=month_order, ordered=True)
    return out.sort_values("month_name")


def regional_avg_price(df: pd.DataFrame) -> pd.DataFrame:
    """Q6: average price per region."""
    return (
        df.groupby("region")["average_price"]
        .mean()
        .sort_values(ascending=False)
        .reset_index()
    )


def volume_by_region_type(df: pd.DataFrame) -> pd.DataFrame:
    """Q9: total volume by region and type."""
    return (
        df.groupby(["region", "type"])["total_volume"]
        .sum()
        .reset_index()
        .sort_values("total_volume", ascending=False)
    )


def yearly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Deep Dive 2: yearly average volume and price."""
    return (
        df.groupby(["year", "type"])[["total_volume", "average_price"]]
        .mean()
        .reset_index()
    )


def bag_by_type(df: pd.DataFrame) -> pd.DataFrame:
    """Q8: bag-size totals by avocado type."""
    # Normalise column name: notebook uses 'smal_bags' (typo in source CSV)
    small_col = "smal_bags" if "smal_bags" in df.columns else "small_bags"
    out = (
        df.groupby("type")[[small_col, "large_bags", "xlarge_bags"]]
        .sum()
        .reset_index()
    )
    out.columns = ["type", "Small Bags", "Large Bags", "XLarge Bags"]
    return out.melt(id_vars="type", var_name="Bag Size", value_name="Total Volume")


def superbowl_effect(df: pd.DataFrame, focus_month: int = 2) -> pd.DataFrame:
    """Deep Dive 1: compare a chosen month vs rest of year."""
    label = df["date"].dt.month_name().iloc[0] if len(df) == 0 else (
        pd.Timestamp(2000, focus_month, 1).month_name()
    )
    temp = df.copy()
    temp["period"] = temp["month"].apply(
        lambda m: f"{label} (month {focus_month})" if m == focus_month else "Rest of Year"
    )
    return temp.groupby("period")[["total_volume", "average_price"]].mean().round(2).reset_index()


def price_volume_sample(df: pd.DataFrame, n: int = 3000, seed: int = 42) -> pd.DataFrame:
    """Q7: random sample for scatter plot (notebook verbatim)."""
    return df.sample(min(n, len(df)), random_state=seed)


def type_stats(df: pd.DataFrame) -> dict:
    """Q3 summary stats: price by type."""
    stats = df.groupby("type")["average_price"].mean().round(2)
    conv  = stats.get("conventional", 0)
    org   = stats.get("organic", 0)
    premium = round((org - conv) / conv * 100, 1) if conv else 0
    corr  = round(df["total_volume"].corr(df["average_price"]), 2)
    return {
        "conventional_price": conv,
        "organic_price": org,
        "organic_premium_pct": premium,
        "vol_price_corr": corr,
        "total_rows": len(df),
        "n_regions": df["region"].nunique(),
        "date_min": df["date"].min().strftime("%Y-%m-%d"),
        "date_max": df["date"].max().strftime("%Y-%m-%d"),
    }

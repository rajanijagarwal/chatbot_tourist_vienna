"""
context_builder.py
Converts the DataFrame into a text block for the LLM prompt.

Three tiers based on dataset size — handles context window limits:

  Tier 1 (<=500 rows)   FULL        entire table injected verbatim
  Tier 2 (<=5000 rows)  AGGREGATED  yearly totals per district
  Tier 3 (>5000 rows)   PROFILE     one summary row per district
"""

import pandas as pd


def build_context(df: pd.DataFrame) -> str:
    year_cols = [c for c in df.columns if c != "district"]
    first, last = year_cols[0], year_cols[-1]
    n = len(df)

    if n <= 500:
        table, strategy = _full(df, year_cols, first, last)
    elif n <= 5000:
        table, strategy = _aggregated(df, year_cols, first, last)
    else:
        table, strategy = _profile(df, year_cols, first, last, n)

    return (
        f"Dataset: Tourist overnight stays by Vienna district\n"
        f"Source: MA 23, Stadt Wien | Period: {first}-{last}\n"
        f"Context strategy: {strategy}\n\n"
        + table
    )


def _full(df, year_cols, first, last):
    """Tier 1 — pass everything verbatim."""
    out = df.copy()
    out["growth_abs"] = (df[last].astype(float) - df[first].astype(float)).astype("Int64")
    out["growth_pct"] = (
        (df[last].astype(float) - df[first].astype(float))
        / df[first].astype(float) * 100
    ).round(1)
    return out.to_markdown(index=False), "Full dataset"


def _aggregated(df, year_cols, first, last):
    """Tier 2 — sum to yearly totals per district."""
    agg = (
        df.groupby("district")[year_cols]
        .sum()
        .reset_index()
        .sort_values(last, ascending=False)
    )
    agg["growth_abs"] = (agg[last].astype(float) - agg[first].astype(float)).astype("Int64")
    agg["growth_pct"] = (
        (agg[last].astype(float) - agg[first].astype(float))
        / agg[first].astype(float) * 100
    ).round(1)
    return agg.to_markdown(index=False), "Aggregated (yearly totals per district)"


def _profile(df, year_cols, first, last, n):
    """Tier 3 — one statistical summary row per district."""
    rows = []
    for district, grp in df.groupby("district"):
        vals = grp[year_cols].sum()
        rows.append({
            "district":         district,
            "total":            int(vals.sum()),
            f"value_{first}":   int(vals[first]) if first in vals.index else None,
            f"value_{last}":    int(vals[last])  if last  in vals.index else None,
            "growth_abs":       int(vals[last] - vals[first]),
            "growth_pct":       round((vals[last] - vals[first]) / vals[first] * 100, 1),
            "peak_year":        str(vals.idxmax()),
            "low_year":         str(vals.idxmin()),
        })
    profile = pd.DataFrame(rows).sort_values("total", ascending=False)
    strategy = (
        f"Statistical profile only — original dataset too large ({n} rows). "
        f"Individual year columns are not available."
    )
    return profile.to_markdown(index=False), strategy
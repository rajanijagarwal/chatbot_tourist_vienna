"""
data_loader.py
Loads and parses the MA 23 Vienna tourism CSV.
"""

import pandas as pd


def load_data(path: str) -> pd.DataFrame:
    """
    Parse the MA-23 CSV:
      - Encoding : ISO-8859-1 (Austrian umlauts)
      - Separator: semicolon
      - Row 0    : title line  → skip
      - Last row : source note → skip
      - Numbers  : German thousand-separator dots (1.234.567)
    """
    df = pd.read_csv(
        path,
        encoding="ISO-8859-1",
        sep=";",
        skiprows=1,
        skipfooter=1,
        engine="python",
    )
    df.rename(columns={df.columns[0]: "district"}, inplace=True)
    df = df[df["district"].notna() & (df["district"].str.strip() != "")]
    df.columns = df.columns.astype(str).str.strip()

    year_cols = [c for c in df.columns if c != "district"]
    for col in year_cols:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(".", "", regex=False),
            errors="coerce",
        ).astype("Int64")

    return df.reset_index(drop=True)
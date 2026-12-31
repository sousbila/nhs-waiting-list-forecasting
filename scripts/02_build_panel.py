"""Build a tidy panel from the monthly RTT Full CSV files.

Usage: python 02_build_panel.py rtt_data/csv panel_v2.csv.gz
One row per month x pathway part x provider x specialty (commissioners summed).
Rows with treatment function C_999 (totals) are dropped.
n_total is the sum of the weekly bands; n_all is the "Total All" column
(for Part_3, new RTT periods, the count is only in n_all).

v2 (December 2026): adds two waiting-time bands, n_w26_39 and n_w39_52.
"""
import re
import sys
from pathlib import Path

import pandas as pd

csv_dir, out_file = Path(sys.argv[1]), sys.argv[2]
MONTHS = {m: i for i, m in enumerate(
    "january february march april may june july august september october november december".split(), 1)}
KEYS = ["Provider Parent Org Code", "Provider Org Code", "Provider Org Name",
        "RTT Part Type", "Treatment Function Code", "Treatment Function Name"]

# Weekly band slices: bins[i] is the band "more than i weeks, up to i+1 weeks".
BANDS = {
    "w18": (0, 18),      # waiting up to 18 weeks
    "w26_39": (26, 39),  # more than 26 and up to 39 weeks
    "w39_52": (39, 52),  # more than 39 and up to 52 weeks
    "gt52": (52, None),  # more than 52 weeks
    "gt78": (78, None),
    "gt104": (104, None),
}

OUTPUT_NAMES = {
    "Provider Parent Org Code": "region",
    "Provider Org Code": "provider",
    "Provider Org Name": "provider_name",
    "RTT Part Type": "part",
    "Treatment Function Code": "specialty",
    "Treatment Function Name": "specialty_name",
    "sum_bins": "n_total",
    "w18": "n_w18",
    "w26_39": "n_w26_39",
    "w39_52": "n_w39_52",
    "gt52": "n_gt52",
    "gt78": "n_gt78",
    "gt104": "n_gt104",
    "unknown": "n_unknown",
    "Total All": "n_all",
}


def month_of(period):
    m = re.search(r"RTT-([A-Za-z]+)-(\d{4})", period)
    return f"{m.group(2)}-{MONTHS[m.group(1).lower()]:02d}"


def check_bins(bins, name):
    # The slices above assume 105 bands in weekly order, starting at "Gt 00".
    if len(bins) != 105:
        raise ValueError(f"{name}: expected 105 weekly bands, found {len(bins)}")
    for i in (0, 18, 26, 39, 52, 78, 104):
        if not bins[i].startswith(f"Gt {i:02d}"):
            raise ValueError(f"{name}: band {i} is '{bins[i]}', not 'Gt {i:02d} ...'")


def load(path):
    head = pd.read_csv(path, nrows=0, encoding="utf-8-sig").columns
    bins = [c for c in head if c.startswith("Gt ")]
    check_bins(bins, path.name)
    extra = ["Patients with unknown clock start date", "Total All"]
    dtypes = {c: "float64" for c in bins + extra}
    usecols = ["Period"] + KEYS + bins + extra
    try:
        df = pd.read_csv(path, usecols=usecols, dtype=dtypes, encoding="utf-8-sig")
    except ValueError:
        df = pd.read_csv(path, usecols=usecols, dtype=str, encoding="utf-8-sig")
        df[bins + extra] = df[bins + extra].apply(pd.to_numeric, errors="coerce")
    df[bins + extra] = df[bins + extra].fillna(0)
    return df, bins


parts = []
for path in sorted(csv_dir.glob("*.csv")):
    df, bins = load(path)
    df = df[df["Treatment Function Code"] != "C_999"].copy()
    df["month"] = df["Period"].map(month_of)
    df["sum_bins"] = df[bins].sum(axis=1)
    for band, (start, end) in BANDS.items():
        df[band] = df[bins[start:end]].sum(axis=1)
    df = df.rename(columns={"Patients with unknown clock start date": "unknown"})

    value_cols = ["sum_bins"] + list(BANDS) + ["unknown", "Total All"]
    g = df.groupby(["month"] + KEYS, as_index=False)[value_cols].sum()
    parts.append(g)

    p2 = g[g["RTT Part Type"] == "Part_2"]
    new = g.loc[g["RTT Part Type"] == "Part_3", "Total All"].sum()
    print(f"{path.name[:40]}: {g['month'].iloc[0]} rows={len(g)} "
          f"waiting={p2['sum_bins'].sum():,.0f} w39_52={p2['w39_52'].sum():,.0f} "
          f"gt52={p2['gt52'].sum():,.0f} new={new:,.0f}")

panel = pd.concat(parts, ignore_index=True)
panel = panel.rename(columns=OUTPUT_NAMES)
panel.to_csv(out_file, index=False, compression="gzip")
print(f"saved {out_file}: {len(panel):,} rows, {panel['month'].nunique()} months")

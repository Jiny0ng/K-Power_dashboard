from pathlib import Path
import re

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = DATA_DIR / "processed"

MONTH_COLUMNS = [f"{i}월" for i in range(1, 13)]
SEASON_BY_MONTH = {
    12: "winter",
    1: "winter",
    2: "winter",
    3: "spring",
    4: "spring",
    5: "spring",
    6: "summer",
    7: "summer",
    8: "summer",
    9: "fall",
    10: "fall",
    11: "fall",
}


def clean_label(value):
    if pd.isna(value):
        return None
    return re.sub(r"\s+", "", str(value).strip())


def parse_period_label(value):
    if pd.isna(value):
        return None
    if isinstance(value, (int, float)):
        year = int(value)
        month = round((float(value) - year) * 100)
        if 1 <= month <= 12:
            return f"{year:04d}-{month:02d}"
        return None
    text = str(value).strip()
    if "~" in text:
        return None
    if re.fullmatch(r"\d{4}", text):
        return None
    match = re.fullmatch(r"(\d{4})\.(\d{1,2})", text)
    if match:
        return f"{int(match.group(1)):04d}-{int(match.group(2)):02d}"
    return None


def add_calendar_columns(df):
    out = df.copy()
    out["year"] = out["month"].str.slice(0, 4).astype(int)
    out["month_num"] = out["month"].str.slice(5, 7).astype(int)
    out["quarter"] = "Q" + (((out["month_num"] - 1) // 3) + 1).astype(str)
    out["season"] = out["month_num"].map(SEASON_BY_MONTH)
    return out


def load_hourly_demand():
    path = DATA_DIR / "raw" / "power_demand.csv"
    df = pd.read_csv(path)
    df["datetime"] = pd.to_datetime(df["datetime"], format="%Y.%m.%d %H:%M")
    df["month"] = df["datetime"].dt.to_period("M").astype(str)
    monthly = (
        df.groupby("month", as_index=False)
        .agg(
            demand_hours_observed=("전력수요량_MW", "count"),
            demand_avg_mw=("전력수요량_MW", "mean"),
            demand_peak_mw=("전력수요량_MW", "max"),
            demand_min_mw=("전력수요량_MW", "min"),
            demand_energy_gwh=("전력수요량_MW", lambda x: x.sum() / 1000),
        )
        .sort_values("month")
    )
    monthly["demand_peak_to_avg_ratio"] = monthly["demand_peak_mw"] / monthly["demand_avg_mw"]
    return monthly


def load_region_contract_usage():
    frames = []
    for path in sorted((DATA_DIR / "elec_use").glob("*.xlsx")):
        if path.name.startswith("~$"):
            continue
        df = pd.read_excel(path, sheet_name="계약종별", header=2)
        df = df.dropna(subset=["연도", "시도", "시군구", "계약종별"])
        long_df = df.melt(
            id_vars=["연도", "시도", "시군구", "계약종별"],
            value_vars=MONTH_COLUMNS,
            var_name="month_name",
            value_name="usage_kwh",
        )
        long_df["usage_kwh"] = pd.to_numeric(long_df["usage_kwh"], errors="coerce")
        long_df = long_df.dropna(subset=["usage_kwh"])
        long_df = long_df[long_df["usage_kwh"] > 0]
        long_df["month"] = (
            long_df["연도"].astype(int).astype(str)
            + "-"
            + long_df["month_name"].str.replace("월", "", regex=False).astype(int).astype(str).str.zfill(2)
        )
        long_df = long_df.rename(
            columns={
                "연도": "year_source",
                "시도": "sido",
                "시군구": "sigungu",
                "계약종별": "contract_type",
            }
        )
        long_df["usage_gwh"] = long_df["usage_kwh"] / 1_000_000
        frames.append(
            long_df[
                [
                    "month",
                    "sido",
                    "sigungu",
                    "contract_type",
                    "usage_kwh",
                    "usage_gwh",
                ]
            ]
        )
    return pd.concat(frames, ignore_index=True).sort_values(
        ["month", "sido", "sigungu", "contract_type"]
    )


def load_generation_mix():
    path = DATA_DIR / "2512_전력통계월보.xlsx"
    raw = pd.read_excel(path, sheet_name="9. 발전전력량(에너지원별)", header=None)
    header_row = raw.index[raw.iloc[:, 0].astype(str).str.strip().eq("구분")][0]
    header = raw.iloc[header_row].map(clean_label).tolist()
    df = raw.iloc[header_row + 1 :].copy()
    df.columns = header
    df = df.rename(columns={"구분": "period"})
    df["month"] = df["period"].map(parse_period_label)
    df = df.dropna(subset=["month"])
    source_cols = [c for c in df.columns if c not in ["period", "month", "계"]]
    mix = df.melt(
        id_vars=["month"],
        value_vars=source_cols,
        var_name="energy_source",
        value_name="generation_gwh",
    )
    mix["generation_gwh"] = pd.to_numeric(mix["generation_gwh"], errors="coerce")
    mix = mix.dropna(subset=["generation_gwh"])
    total = mix.groupby("month")["generation_gwh"].transform("sum")
    mix["generation_share_pct"] = mix["generation_gwh"] / total * 100
    return mix.sort_values(["month", "energy_source"])


def load_power_sold_by_contract():
    path = DATA_DIR / "2512_전력통계월보.xlsx"
    raw = pd.read_excel(path, sheet_name="18.계약종별 판매전력량", header=None)
    header_row = raw.index[raw.iloc[:, 0].astype(str).str.contains("구", na=False)][0]
    headers = raw.iloc[header_row].map(clean_label).tolist()
    value_col_indices = [idx for idx, name in enumerate(headers) if name and "증감률" not in name]
    value_headers = [headers[idx] for idx in value_col_indices]
    df = raw.iloc[header_row + 1 :, value_col_indices].copy()
    df.columns = value_headers
    df = df.rename(columns={value_headers[0]: "period"})
    df["month"] = df["period"].map(parse_period_label)
    df = df.dropna(subset=["month"])
    contract_cols = [c for c in df.columns if c not in ["period", "month"]]
    sold = df.melt(
        id_vars=["month"],
        value_vars=contract_cols,
        var_name="contract_type",
        value_name="sold_mwh",
    )
    sold["sold_mwh"] = pd.to_numeric(sold["sold_mwh"], errors="coerce")
    sold = sold.dropna(subset=["sold_mwh"])
    sold["sold_gwh"] = sold["sold_mwh"] / 1000
    return sold.sort_values(["month", "contract_type"])


def load_supply_monthly():
    path = DATA_DIR / "2512_전력통계월보.xlsx"
    raw = pd.read_excel(path, sheet_name="22.전력수급실적(월별)", header=None)
    header_row = raw.index[raw.iloc[:, 0].astype(str).str.contains("구", na=False)][0]
    df = raw.iloc[header_row + 2 :, :13].copy()
    df.columns = [
        "year_or_month",
        "capacity_mw",
        "supply_capacity_mw",
        "peak_power_mw",
        "peak_date",
        "peak_time",
        "avg_power_mw",
        "facility_reserve_mw",
        "facility_reserve_rate_pct",
        "supply_reserve_mw",
        "supply_reserve_rate_pct",
        "load_factor_pct",
        "utilization_rate_pct",
    ]
    df = df.dropna(subset=["year_or_month", "capacity_mw"])
    df["year_marker"] = df["year_or_month"].where(
        df["year_or_month"].astype(str).str.contains(r"\d{4}", regex=True)
    )
    df["year_marker"] = df["year_marker"].ffill()

    def make_month(row):
        value = str(row["year_or_month"]).strip()
        year_text = str(row["year_marker"]).strip()
        year_match = re.search(r"(\d{4})", year_text)
        if not year_match:
            return None
        if re.fullmatch(r"\d{4}", value) or "-" in value:
            return None
        if re.fullmatch(r"\d{1,2}", value):
            return f"{int(year_match.group(1)):04d}-{int(value):02d}"
        return None

    df["month"] = df.apply(make_month, axis=1)
    df = df.dropna(subset=["month"])
    numeric_cols = [
        "capacity_mw",
        "supply_capacity_mw",
        "peak_power_mw",
        "avg_power_mw",
        "facility_reserve_mw",
        "facility_reserve_rate_pct",
        "supply_reserve_mw",
        "supply_reserve_rate_pct",
        "load_factor_pct",
        "utilization_rate_pct",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df[
        [
            "month",
            "capacity_mw",
            "supply_capacity_mw",
            "peak_power_mw",
            "avg_power_mw",
            "supply_reserve_mw",
            "supply_reserve_rate_pct",
            "load_factor_pct",
            "utilization_rate_pct",
        ]
    ].sort_values("month")


def build_national_summary(demand, region_usage, generation_mix, sold_contract, supply):
    summary = demand.copy()
    region_total = (
        region_usage[region_usage["contract_type"].eq("합 계")]
        .groupby("month", as_index=False)
        .agg(region_usage_total_kwh=("usage_kwh", "sum"), region_usage_total_gwh=("usage_gwh", "sum"))
    )
    generation_total = (
        generation_mix.groupby("month", as_index=False)
        .agg(generation_total_gwh=("generation_gwh", "sum"))
    )
    sold_total = (
        sold_contract[sold_contract["contract_type"].eq("계")]
        .rename(columns={"sold_mwh": "sold_total_mwh", "sold_gwh": "sold_total_gwh"})
        [["month", "sold_total_mwh", "sold_total_gwh"]]
    )
    for right in [region_total, generation_total, sold_total, supply]:
        summary = summary.merge(right, on="month", how="left")

    summary = add_calendar_columns(summary)
    summary["generation_minus_demand_gwh"] = (
        summary["generation_total_gwh"] - summary["demand_energy_gwh"]
    )
    summary["generation_to_demand_ratio"] = (
        summary["generation_total_gwh"] / summary["demand_energy_gwh"]
    )
    summary["sold_to_demand_ratio"] = summary["sold_total_gwh"] / summary["demand_energy_gwh"]
    summary["region_usage_to_demand_ratio"] = (
        summary["region_usage_total_gwh"] / summary["demand_energy_gwh"]
    )
    for col in [
        "demand_energy_gwh",
        "demand_peak_mw",
        "region_usage_total_gwh",
        "generation_total_gwh",
        "sold_total_gwh",
    ]:
        summary[f"{col}_yoy_pct"] = summary[col].pct_change(12, fill_method=None) * 100
    return summary.sort_values("month")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    demand = load_hourly_demand()
    region_usage = load_region_contract_usage()
    generation_mix = load_generation_mix()
    sold_contract = load_power_sold_by_contract()
    supply = load_supply_monthly()
    national = build_national_summary(demand, region_usage, generation_mix, sold_contract, supply)

    outputs = {
        "monthly_power_dashboard.csv": national,
        "monthly_region_contract_usage.csv": add_calendar_columns(region_usage),
        "monthly_generation_mix.csv": add_calendar_columns(generation_mix),
        "monthly_power_sold_by_contract.csv": add_calendar_columns(sold_contract),
        "monthly_supply_stats.csv": add_calendar_columns(supply),
    }
    for filename, df in outputs.items():
        df.to_csv(OUTPUT_DIR / filename, index=False, encoding="utf-8-sig")
        print(f"{filename}: {df.shape[0]} rows x {df.shape[1]} columns")


if __name__ == "__main__":
    main()

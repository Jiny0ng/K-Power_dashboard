from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots


st.set_page_config(
    page_title="K-Power verGPT Dashboard",
    page_icon="⚡",
    layout="wide",
)

DATA_DIR = Path("data/processed")
COLORS = {
    "demand": "#ef4444",
    "supply": "#2563eb",
    "generation": "#14b8a6",
    "reserve": "#22c55e",
    "warning": "#ca8a04",
    "alert": "#ea580c",
    "danger": "#dc2626",
    "text": "#0f172a",
    "muted": "#64748b",
}


st.markdown(
    """
    <style>
    html, body, [class*="css"], .stApp {
        font-family: "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    .stApp { background: #f8fafc; color: #0f172a; }
    .main .block-container { padding-top: 1.1rem; max-width: 1540px; }
    h1, h2, h3, h4, h5, h6, p, label, span, div {
        letter-spacing: 0;
    }
    h3 {
        color: #0f172a !important;
        font-size: 1.18rem !important;
        font-weight: 800 !important;
        margin: 0.25rem 0 0.65rem 0 !important;
    }
    .stMarkdown, .stMarkdown p {
        color: #334155;
    }
    div[data-testid="stWidgetLabel"] label,
    div[data-testid="stWidgetLabel"] p {
        color: #334155 !important;
        font-size: 0.91rem !important;
        font-weight: 700 !important;
    }
    .stSelectbox div[data-baseweb="select"] > div {
        background: #ffffff;
        border-color: #cbd5e1;
        border-radius: 8px;
        min-height: 42px;
        color: #0f172a;
        font-weight: 600;
    }
    .stSelectbox div[data-baseweb="select"] span {
        color: #0f172a !important;
        font-weight: 600;
    }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 14px 16px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.05);
    }
    .hero-title {
        display:flex;
        align-items:flex-end;
        justify-content:space-between;
        gap:16px;
        border-bottom:1px solid #e2e8f0;
        padding: 8px 4px 14px 4px;
        margin-bottom:14px;
    }
    .hero-title h1 {
        margin:0;
        font-size:1.82rem;
        line-height:1.15;
        font-weight:800;
        color:#0f172a;
    }
    .hero-title .subtitle {
        display:block;
        margin-top:6px;
        color:#475569;
        font-size:0.98rem;
        font-weight:600;
    }
    .hero-title .date-chip {
        color:#334155;
        font-size:0.95rem;
        font-weight:700;
        background:#ffffff;
        border:1px solid #e2e8f0;
        border-radius:8px;
        padding:10px 14px;
        box-shadow:0 1px 2px rgba(15,23,42,0.04);
        white-space:nowrap;
    }
    .panel {
        background:#ffffff;
        border:1px solid #e2e8f0;
        border-radius:8px;
        padding:16px;
        box-shadow:0 1px 2px rgba(15,23,42,0.04);
    }
    .metric-card {
        min-height: 92px;
        background:#ffffff;
        border:1px solid #e2e8f0;
        border-radius:8px;
        padding:14px 16px;
        display:flex;
        align-items:center;
        gap:13px;
        box-shadow:0 1px 2px rgba(15,23,42,0.05);
    }
    .metric-icon {
        width:38px;
        height:38px;
        border-radius:999px;
        display:flex;
        align-items:center;
        justify-content:center;
        font-size:1.15rem;
        font-weight:800;
        flex:0 0 38px;
    }
    .metric-label {
        color:#334155;
        font-size:0.93rem;
        font-weight:800;
        line-height:1.2;
        margin-bottom:5px;
    }
    .metric-value {
        color:#0f172a;
        font-size:1.43rem;
        line-height:1.15;
        font-weight:800;
        white-space:nowrap;
    }
    .metric-unit {
        color:#475569;
        font-size:0.78rem;
        font-weight:700;
        margin-left:3px;
    }
    .summary-card {
        min-height:86px;
        background:#ffffff;
        border:1px solid #e2e8f0;
        border-radius:8px;
        padding:14px 16px;
        text-align:center;
        box-shadow:0 1px 2px rgba(15,23,42,0.04);
    }
    .summary-label {
        color:#334155;
        font-size:0.95rem;
        font-weight:800;
        margin-bottom:8px;
    }
    .summary-value {
        color:#0f172a;
        font-size:1.18rem;
        font-weight:800;
        line-height:1.25;
    }
    .summary-sub {
        color:#64748b;
        font-size:0.82rem;
        font-weight:600;
        margin-top:3px;
    }
    .hot-row div[data-testid="column"] button {
        border-radius:8px;
        min-height:42px;
        font-weight:800;
        color:#0f172a;
        border:1px solid #cbd5e1;
        background:#ffffff;
        font-size:0.98rem;
    }
    .hot-row div[data-testid="column"] button[kind="primary"] {
        background:#eff6ff;
        border:1px solid #2563eb;
        color:#1d4ed8;
    }
    .small-note {
        color:#64748b;
        font-size:0.88rem;
        margin-top:-6px;
    }
    .chart-heading {
        color:#0f172a;
        font-size:1.22rem;
        font-weight:800;
        margin: 12px 0 8px 0;
    }
    div[data-testid="stDataFrame"] {
        background:#ffffff;
        border:1px solid #e2e8f0;
        border-radius:8px;
        padding:6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data():
    dashboard = pd.read_csv(DATA_DIR / "monthly_power_dashboard.csv", parse_dates=["month"])
    region = pd.read_csv(DATA_DIR / "monthly_region_contract_usage.csv", parse_dates=["month"])
    generation = pd.read_csv(DATA_DIR / "monthly_generation_mix.csv", parse_dates=["month"])
    sold = pd.read_csv(DATA_DIR / "monthly_power_sold_by_contract.csv", parse_dates=["month"])
    supply = pd.read_csv(DATA_DIR / "monthly_supply_stats.csv", parse_dates=["month"])
    for df in [dashboard, region, generation, sold, supply]:
        df["month_str"] = df["month"].dt.strftime("%Y-%m")
    return dashboard, region, generation, sold, supply


def filter_by_month(df, start_month, end_month):
    return df[(df["month_str"] >= start_month) & (df["month_str"] <= end_month)].copy()


def classify_burden(reserve_rate):
    if pd.isna(reserve_rate):
        return "데이터 없음", COLORS["muted"]
    if reserve_rate < 5:
        return "위험", COLORS["danger"]
    if reserve_rate < 7:
        return "경계", COLORS["alert"]
    if reserve_rate < 10:
        return "주의", COLORS["warning"]
    if reserve_rate < 15:
        return "관심", COLORS["supply"]
    return "안정", "#16a34a"


def fmt(value, unit="", decimals=0):
    if pd.isna(value):
        return "데이터 없음"
    if decimals == 0:
        return f"{value:,.0f}{unit}"
    return f"{value:,.{decimals}f}{unit}"


def split_value_unit(text):
    if text == "데이터 없음":
        return text, ""
    for unit in [" GWh", " MW", "%"]:
        if text.endswith(unit):
            return text[: -len(unit)], unit.strip()
    return text, ""


def metric_card(column, label, value, accent, icon):
    value_text, unit = split_value_unit(value)
    column.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-icon" style="color:{accent}; background:{accent}14; border:1px solid {accent}40;">{icon}</div>
            <div>
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value_text}<span class="metric-unit">{unit}</span></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def summary_card(column, label, value, sub=""):
    column.markdown(
        f"""
        <div class="summary-card">
            <div class="summary-label">{label}</div>
            <div class="summary-value">{value}</div>
            <div class="summary-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def common_layout(fig, title, y_title=None, height=560):
    fig.update_layout(
        title=dict(text=title, font=dict(size=20, color=COLORS["text"], family="Apple SD Gothic Neo, Noto Sans KR, sans-serif")),
        template="plotly_white",
        hovermode="x unified",
        height=height,
        margin=dict(l=20, r=20, t=70, b=38),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        font=dict(color=COLORS["text"], size=13, family="Apple SD Gothic Neo, Noto Sans KR, sans-serif"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#e2e8f0", title_text="", tickfont=dict(size=12, color="#475569"))
    if y_title:
        fig.update_yaxes(showgrid=True, gridcolor="#e2e8f0", title_text=y_title, tickfont=dict(size=12, color="#475569"), title_font=dict(size=13, color="#334155"))
    return fig


def render_kpis(df):
    if df.empty:
        st.warning("선택한 기간에 메인 월간 데이터가 없습니다.")
        return
    generation = df["generation_total_gwh"].dropna()
    min_reserve = df["supply_reserve_rate_pct"].dropna().min()
    burden_label, burden_color = classify_burden(min_reserve)
    cols = st.columns(6)
    metric_card(cols[0], "평균 수요", fmt(df["demand_avg_mw"].mean(), " MW"), COLORS["supply"], "A")
    metric_card(cols[1], "최대 피크 수요", fmt(df["demand_peak_mw"].max(), " MW"), COLORS["demand"], "P")
    metric_card(cols[2], "총 수요전력량", fmt(df["demand_energy_gwh"].sum(), " GWh"), "#7c3aed", "D")
    metric_card(cols[3], "총 발전량", fmt(generation.sum() if not generation.empty else np.nan, " GWh"), COLORS["generation"], "G")
    metric_card(cols[4], "최저 공급예비율", fmt(min_reserve, "%", 1), COLORS["reserve"], "%")
    metric_card(cols[5], "전력부담 상태", burden_label, burden_color, "!")


def demand_trend(df):
    if df.empty:
        st.info("선택한 기간에 수요 데이터가 없습니다.")
        return df
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["month"],
            y=df["demand_avg_mw"],
            mode="lines+markers",
            name="평균 수요",
            line=dict(color=COLORS["supply"], width=3),
            customdata=np.stack([df["demand_energy_gwh"].round(1), df["demand_energy_gwh_yoy_pct"].round(1)], axis=-1),
            hovertemplate="%{x|%Y-%m}<br>평균 수요: %{y:,.0f} MW<br>수요전력량: %{customdata[0]:,.1f} GWh<br>YoY: %{customdata[1]:.1f}%<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["month"],
            y=df["demand_peak_mw"],
            mode="lines+markers",
            name="최대 수요",
            line=dict(color=COLORS["demand"], width=3),
        )
    )
    high_peak = df[df["demand_peak_mw"] > df["demand_peak_mw"].mean()]
    fig.add_trace(
        go.Scatter(
            x=high_peak["month"],
            y=high_peak["demand_peak_mw"],
            mode="markers",
            name="평균 이상 피크",
            marker=dict(size=12, color="#f97316", line=dict(color="#ffffff", width=1)),
        )
    )
    st.plotly_chart(common_layout(fig, "월별 전력 수요 추세", "MW"), use_container_width=True)
    return df


def supply_burden(df):
    view = df.dropna(subset=["supply_capacity_mw", "supply_reserve_rate_pct"], how="all").copy()
    if view.empty:
        st.info("선택한 기간에는 공급능력/공급예비율 데이터가 없습니다. 현재 전력통계월보 상세 데이터는 2024-12~2025-12 구간만 포함되어 있습니다.")
        return view
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Scatter(x=view["month"], y=view["supply_capacity_mw"], mode="lines+markers", name="공급능력", line=dict(color=COLORS["supply"], width=3)), secondary_y=False)
    fig.add_trace(go.Scatter(x=view["month"], y=view["demand_peak_mw"], mode="lines+markers", name="최대 수요", line=dict(color=COLORS["demand"], width=3)), secondary_y=False)
    fig.add_trace(go.Scatter(x=view["month"], y=view["supply_reserve_rate_pct"], mode="lines+markers", name="공급예비율", line=dict(color=COLORS["reserve"], width=3, dash="dot")), secondary_y=True)
    for _, row in view.dropna(subset=["supply_reserve_rate_pct"]).iterrows():
        if row["supply_reserve_rate_pct"] < 10:
            fig.add_vrect(
                x0=row["month"] - pd.Timedelta(days=15),
                x1=row["month"] + pd.Timedelta(days=15),
                fillcolor=COLORS["danger"] if row["supply_reserve_rate_pct"] < 5 else COLORS["alert"],
                opacity=0.16,
                line_width=0,
            )
    fig.update_yaxes(title_text="MW", secondary_y=False)
    fig.update_yaxes(title_text="공급예비율 (%)", secondary_y=True, showgrid=False)
    st.plotly_chart(common_layout(fig, "수요-공급 부담과 공급예비율", None), use_container_width=True)
    return view


def generation_bar(dashboard_df, generation_df, selected_energy):
    if selected_energy == "전체":
        view = dashboard_df.dropna(subset=["generation_total_gwh"]).copy()
        if view.empty:
            st.info("선택한 기간에는 발전량 데이터가 없습니다. 현재 전력통계월보 상세 데이터는 2024-12~2025-12 구간만 포함되어 있습니다.")
            return view
        fig = px.bar(view, x="month", y="generation_total_gwh", labels={"generation_total_gwh": "발전량 (GWh)", "month": "월"}, color_discrete_sequence=[COLORS["generation"]])
        st.plotly_chart(common_layout(fig, "월별 총 발전량 비교", "GWh"), use_container_width=True)
        return view
    view = generation_df[generation_df["energy_source"] == selected_energy].copy()
    if view.empty:
        st.info("선택한 기간 또는 발전원에 해당하는 발전량 데이터가 없습니다.")
        return view
    fig = px.bar(view, x="month", y="generation_gwh", color="energy_source", labels={"generation_gwh": "발전량 (GWh)", "energy_source": "발전원"})
    st.plotly_chart(common_layout(fig, f"{selected_energy} 발전량 비교", "GWh"), use_container_width=True)
    return view


def generation_mix(generation_df):
    if generation_df.empty:
        st.info("선택한 기간에는 발전원 믹스 데이터가 없습니다. 현재 전력통계월보 상세 데이터는 2024-12~2025-12 구간만 포함되어 있습니다.")
        return generation_df
    fig = px.bar(generation_df, x="month", y="generation_gwh", color="energy_source", labels={"generation_gwh": "발전량 (GWh)", "energy_source": "발전원"}, custom_data=["generation_share_pct"])
    fig.update_traces(hovertemplate="%{x|%Y-%m}<br>%{legendgroup}: %{y:,.1f} GWh<br>비중: %{customdata[0]:.1f}%<extra></extra>")
    st.plotly_chart(common_layout(fig, "발전원별 월간 발전량 믹스", "GWh"), use_container_width=True)
    return generation_df


def region_compare(region_df, selected_sido, selected_sigungu, selected_contract, top_n):
    view = region_df[region_df["contract_type"] == selected_contract].copy()
    if selected_sido != "전체":
        view = view[view["sido"] == selected_sido]
    if selected_sigungu != "전체":
        view = view[view["sigungu"] == selected_sigungu]
    if view.empty:
        st.info("선택한 기간 또는 필터 조건에 해당하는 지역 사용량 데이터가 없습니다.")
        return view
    group_col = "sido" if selected_sido == "전체" else "sigungu"
    agg = view.groupby(group_col, as_index=False)["usage_gwh"].sum().sort_values("usage_gwh", ascending=False).head(top_n).sort_values("usage_gwh")
    fig = px.bar(agg, x="usage_gwh", y=group_col, orientation="h", color="usage_gwh", color_continuous_scale=["#dbeafe", COLORS["supply"]], labels={"usage_gwh": "사용량 (GWh)", group_col: "지역"})
    st.plotly_chart(common_layout(fig, "지역별 전력 사용량 비교", "GWh"), use_container_width=True)
    return agg


def period_compare(df, metric):
    view = df.dropna(subset=[metric]).copy()
    if view.empty:
        st.info("선택한 기간 또는 지표에 기간별 비교 데이터가 없습니다.")
        return view
    labels = {"demand_energy_gwh": "수요전력량 (GWh)", "demand_peak_mw": "피크 수요 (MW)", "region_usage_total_gwh": "지역 사용량 합계 (GWh)"}
    view["year_str"] = view["year"].astype(str)
    fig = px.bar(view, x="month_num", y=metric, color="year_str", barmode="group", labels={"month_num": "월", metric: labels[metric], "year_str": "연도"}, color_discrete_sequence=["#2563eb", "#14b8a6", "#f97316", "#64748b"])
    st.plotly_chart(common_layout(fig, "기간별 월간 지표 비교", labels[metric]), use_container_width=True)
    return view


def yoy_change(df, metric):
    view = df.dropna(subset=[metric]).copy()
    if view.empty:
        st.info("선택한 지표의 전년동월 대비 데이터가 없습니다.")
        return view
    view["direction"] = np.where(view[metric] >= 0, "증가", "감소")
    fig = px.bar(view, x="month", y=metric, color="direction", color_discrete_map={"증가": COLORS["demand"], "감소": COLORS["supply"]}, labels={metric: "전년동월 대비 (%)"})
    fig.add_hline(y=0, line_width=1, line_color="#64748b")
    st.plotly_chart(common_layout(fig, "전년동월 대비 변화", "%"), use_container_width=True)
    return view


def summary_cards(dashboard_df, region_df):
    st.markdown('<div class="chart-heading">선택 기간 요약</div>', unsafe_allow_html=True)
    if dashboard_df.empty:
        st.info("선택한 기간에 요약할 데이터가 없습니다.")
        return
    cols = st.columns(5)
    peak_row = dashboard_df.loc[dashboard_df["demand_peak_mw"].idxmax()]
    reserve_df = dashboard_df.dropna(subset=["supply_reserve_rate_pct"])
    generation_df = dashboard_df.dropna(subset=["generation_total_gwh"])
    region_total = region_df[region_df["contract_type"] == "합 계"]
    if not region_total.empty:
        top_region = region_total.groupby("sido", as_index=False)["usage_gwh"].sum().sort_values("usage_gwh", ascending=False).iloc[0]
    summary_card(cols[0], "평균 전력수요", fmt(dashboard_df["demand_avg_mw"].mean(), " MW"))
    summary_card(cols[1], "최대 피크월", f"{peak_row['demand_peak_mw']:,.0f} MW", peak_row["month_str"])
    if reserve_df.empty:
        summary_card(cols[2], "최저 공급예비율월", "데이터 없음")
    else:
        reserve_row = reserve_df.loc[reserve_df["supply_reserve_rate_pct"].idxmin()]
        summary_card(cols[2], "최저 공급예비율월", f"{reserve_row['supply_reserve_rate_pct']:.1f}%", reserve_row["month_str"])
    if generation_df.empty:
        summary_card(cols[3], "발전량 최대월", "데이터 없음")
    else:
        generation_row = generation_df.loc[generation_df["generation_total_gwh"].idxmax()]
        summary_card(cols[3], "발전량 최대월", f"{generation_row['generation_total_gwh']:,.0f} GWh", generation_row["month_str"])
    if region_total.empty:
        summary_card(cols[4], "사용량 최대 지역", "데이터 없음")
    else:
        summary_card(cols[4], "사용량 최대 지역", f"{top_region['usage_gwh']:,.0f} GWh", top_region["sido"])


def source_table(active_view, table_df):
    st.markdown('<div class="chart-heading">원천 데이터 확인</div>', unsafe_allow_html=True)
    if table_df.empty:
        st.info("현재 조건으로 표시할 원천 데이터가 없습니다.")
        return
    display = table_df.copy()
    if "month" in display.columns:
        display["month"] = display["month"].dt.strftime("%Y-%m")
    st.caption(f"현재 보기: {active_view}")
    st.dataframe(display, use_container_width=True, height=360)


df_dashboard, df_region, df_generation, df_sold, df_supply = load_data()
views = ["수요 추세", "수요-공급 부담", "발전량 비교", "발전원 믹스", "지역별 비교", "기간별 비교", "YoY 변화"]
if "active_view" not in st.session_state:
    st.session_state.active_view = "수요 추세"

latest_month = df_dashboard["month_str"].max()
st.markdown(
    f"""
    <div class="hero-title">
        <div>
            <h1>K-Power 월간 전력 대시보드 verGPT</h1>
            <span class="subtitle">월 단위 수요·공급·발전·지역 사용량 비교</span>
        </div>
        <span class="date-chip">데이터 기준: {latest_month}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

kpi_slot = st.container()
chart_slot = st.container()
controls_slot = st.container()
summary_slot = st.container()
table_slot = st.container()

with controls_slot:
    st.markdown('<div class="chart-heading">분석 조건</div>', unsafe_allow_html=True)
    available_months = sorted(df_dashboard["month_str"].unique().tolist())
    c1, c2, c3, c4, c5, c6, c7 = st.columns([1, 1, 1.25, 1.1, 1.1, 1, 0.8])
    start_month = c1.selectbox("시작 연월", available_months, index=0)
    end_month = c2.selectbox("종료 연월", available_months, index=len(available_months) - 1)
    selected_view = c3.selectbox("분석 관점", views, index=views.index(st.session_state.active_view))
    if selected_view != st.session_state.active_view:
        st.session_state.active_view = selected_view
    sido_options = ["전체"] + sorted(df_region["sido"].dropna().unique().tolist())
    selected_sido = c4.selectbox("지역", sido_options)
    sigungu_source = df_region[df_region["sido"] == selected_sido] if selected_sido != "전체" else df_region
    selected_sigungu = c5.selectbox("시군구", ["전체"] + sorted(sigungu_source["sigungu"].dropna().unique().tolist()))
    contract_options = ["합 계"] + [x for x in sorted(df_region["contract_type"].dropna().unique().tolist()) if x != "합 계"]
    selected_contract = c6.selectbox("계약종", contract_options)
    top_n = c7.selectbox("Top N", [5, 10, 15, 30], index=1)
    m1, m2, m3 = st.columns([1.2, 1.2, 4.6])
    selected_energy = m1.selectbox("발전원", ["전체"] + sorted(df_generation["energy_source"].dropna().unique().tolist()))
    period_metric = m2.selectbox("비교 지표", ["demand_energy_gwh", "demand_peak_mw", "region_usage_total_gwh"], format_func=lambda x: {"demand_energy_gwh": "수요전력량", "demand_peak_mw": "피크 수요", "region_usage_total_gwh": "지역 사용량"}[x])
    yoy_metric = m3.selectbox("YoY 지표", ["demand_energy_gwh_yoy_pct", "demand_peak_mw_yoy_pct", "region_usage_total_gwh_yoy_pct"], format_func=lambda x: {"demand_energy_gwh_yoy_pct": "수요전력량 YoY", "demand_peak_mw_yoy_pct": "피크 수요 YoY", "region_usage_total_gwh_yoy_pct": "지역 사용량 YoY"}[x])
    if start_month > end_month:
        st.error("시작 연월은 종료 연월보다 늦을 수 없습니다.")
        st.stop()
    st.markdown('<div class="hot-row">', unsafe_allow_html=True)
    hot_cols = st.columns(len(views))
    for idx, view in enumerate(views):
        if hot_cols[idx].button(view, use_container_width=True, type="primary" if st.session_state.active_view == view else "secondary"):
            st.session_state.active_view = view
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

filtered_dashboard = filter_by_month(df_dashboard, start_month, end_month)
filtered_region = filter_by_month(df_region, start_month, end_month)
filtered_generation = filter_by_month(df_generation, start_month, end_month)

with kpi_slot:
    render_kpis(filtered_dashboard)

with chart_slot:
    st.markdown('<div class="chart-heading">중앙 분석 그래프</div>', unsafe_allow_html=True)
    active = st.session_state.active_view
    if active == "수요 추세":
        source = demand_trend(filtered_dashboard)
    elif active == "수요-공급 부담":
        source = supply_burden(filtered_dashboard)
    elif active == "발전량 비교":
        source = generation_bar(filtered_dashboard, filtered_generation, selected_energy)
    elif active == "발전원 믹스":
        source = generation_mix(filtered_generation)
    elif active == "지역별 비교":
        source = region_compare(filtered_region, selected_sido, selected_sigungu, selected_contract, top_n)
    elif active == "기간별 비교":
        source = period_compare(filtered_dashboard, period_metric)
    else:
        source = yoy_change(filtered_dashboard, yoy_metric)

with summary_slot:
    summary_cards(filtered_dashboard, filtered_region)

with table_slot:
    source_table(st.session_state.active_view, source)

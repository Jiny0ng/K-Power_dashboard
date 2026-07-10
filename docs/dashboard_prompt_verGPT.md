# dashboard_prompt_verGPT

너는 Python, Streamlit, Plotly, Pandas에 능숙한 데이터 대시보드 개발자다.

아래 요구사항을 바탕으로 `K-Power_Dashboard` 프로젝트의 Streamlit 월간 전력 대시보드를 구현하라. 사용자는 월 단위 전력 수요량, 공급량, 발전량, 지역별 전력 사용량을 비교 분석하는 페이지형 대시보드를 원한다. 날씨 데이터는 현재 없으므로 이번 버전에서는 날씨 영향 분석을 구현하지 않는다.

## 1. 작업 목표

`K-Power_Dashboard/app.py`를 Streamlit 대시보드 앱으로 완성하라.

대시보드는 다음을 만족해야 한다.

- 월 단위 전력 수요량, 공급량, 발전량, 지역별 사용량을 시각화한다.
- 메인 페이지 중앙에 큰 그래프 영역을 둔다.
- 그래프 하단에 필터와 분석 관점 선택 메뉴를 둔다.
- 시작 연월과 종료 연월은 필수 선택값이다.
- 선택한 분석 관점에 따라 중앙 그래프가 완전히 바뀐다.
- 수요량, 공급량, 발전량 추세는 선 그래프로 볼 수 있어야 한다.
- 발전량 비교는 막대그래프로 볼 수 있어야 한다.
- 지역별 비교, 기간별 비교, 발전원 믹스, YoY 변화 등을 핫버튼으로 빠르게 전환할 수 있어야 한다.
- 공급량과 수요량을 함께 비교하고, 전력부담이 커지는 구간은 시각적으로 눈에 띄게 강조해야 한다.
- 데이터 결측 구간이 있어도 앱이 깨지지 않고 안내 문구를 보여줘야 한다.

## 2. 사용 데이터

데이터는 이미 전처리되어 있으며 아래 경로에 있다.

```text
K-Power_Dashboard/data/processed/
├── monthly_power_dashboard.csv
├── monthly_region_contract_usage.csv
├── monthly_generation_mix.csv
├── monthly_power_sold_by_contract.csv
└── monthly_supply_stats.csv
```

각 파일의 역할은 다음과 같다.

### 2.1 `monthly_power_dashboard.csv`

메인 월간 요약 데이터다.

기간:

- `2023-01 ~ 2025-12`

주요 컬럼:

- `month`: 월
- `demand_hours_observed`: 관측 시간 수
- `demand_avg_mw`: 월 평균 전력수요, MW
- `demand_peak_mw`: 월 최대 전력수요, MW
- `demand_min_mw`: 월 최소 전력수요, MW
- `demand_energy_gwh`: 월 전력수요 에너지 환산값, GWh
- `region_usage_total_gwh`: 지역별 사용량 합계, GWh
- `generation_total_gwh`: 월 총 발전량, GWh
- `sold_total_gwh`: 월 총 판매전력량, GWh
- `supply_capacity_mw`: 공급능력, MW
- `peak_power_mw`: 통계월보 기준 최대전력, MW
- `supply_reserve_mw`: 공급예비력, MW
- `supply_reserve_rate_pct`: 공급예비율, %
- `load_factor_pct`: 부하율, %
- `utilization_rate_pct`: 이용률, %
- `year`: 연도
- `month_num`: 월 숫자
- `quarter`: 분기
- `season`: 계절
- `generation_to_demand_ratio`: 발전량 / 수요량
- `sold_to_demand_ratio`: 판매량 / 수요량
- `region_usage_to_demand_ratio`: 지역 사용량 / 수요량
- `demand_energy_gwh_yoy_pct`: 수요전력량 전년동월 대비 변화율
- `demand_peak_mw_yoy_pct`: 피크 수요 전년동월 대비 변화율
- `region_usage_total_gwh_yoy_pct`: 지역 사용량 전년동월 대비 변화율

주의:

- `generation_total_gwh`, `sold_total_gwh`, `supply_reserve_rate_pct` 등 월보 기반 컬럼은 `2024-12 ~ 2025-12` 구간만 값이 있을 수 있다.

### 2.2 `monthly_region_contract_usage.csv`

지역별, 시군구별, 계약종별 전력 사용량 데이터다.

기간:

- `2023-01 ~ 2026-04`

주요 컬럼:

- `month`
- `sido`
- `sigungu`
- `contract_type`
- `usage_kwh`
- `usage_gwh`
- `year`
- `month_num`
- `quarter`
- `season`

중요:

- `contract_type == "합 계"`는 해당 지역의 총 사용량이다.
- 계약종별 구성 비교를 할 때는 `contract_type != "합 계"`만 사용해야 중복 집계가 발생하지 않는다.

### 2.3 `monthly_generation_mix.csv`

발전원별 월간 발전량과 비중 데이터다.

기간:

- `2024-12 ~ 2025-12`

주요 컬럼:

- `month`
- `energy_source`
- `generation_gwh`
- `generation_share_pct`
- `year`
- `month_num`
- `quarter`
- `season`

### 2.4 `monthly_power_sold_by_contract.csv`

계약종별 판매전력량 데이터다.

기간:

- `2024-12 ~ 2025-12`

주요 컬럼:

- `month`
- `contract_type`
- `sold_mwh`
- `sold_gwh`
- `year`
- `month_num`
- `quarter`
- `season`

### 2.5 `monthly_supply_stats.csv`

월별 공급능력, 최대전력, 공급예비율 데이터다.

기간:

- `2024-12 ~ 2025-12`

주요 컬럼:

- `month`
- `capacity_mw`
- `supply_capacity_mw`
- `peak_power_mw`
- `avg_power_mw`
- `supply_reserve_mw`
- `supply_reserve_rate_pct`
- `load_factor_pct`
- `utilization_rate_pct`
- `year`
- `month_num`
- `quarter`
- `season`

## 3. 구현 파일

기본 구현 대상:

```text
K-Power_Dashboard/app.py
```

필요하면 보조 모듈을 추가해도 된다.

권장 구조:

```text
K-Power_Dashboard/
├── app.py
├── data/
│   └── processed/
├── docs/
└── scripts/
```

## 4. 패키지 의존성

`requirements.txt`에 아래 패키지가 없으면 추가하라.

```text
streamlit
plotly
pandas
numpy
```

기존 의존성은 삭제하지 말라.

## 5. 페이지 기본 설정

Streamlit 페이지는 wide layout으로 설정한다.

```python
st.set_page_config(
    page_title="K-Power 월간 전력 대시보드",
    page_icon="⚡",
    layout="wide",
)
```

전체 화면은 사이드바 중심이 아니라, 메인 페이지 안에서 필터와 그래프를 조작하는 구조로 만든다.

## 6. 데이터 로딩

`@st.cache_data`를 사용해 CSV를 로딩하라.

예시:

```python
from pathlib import Path
import pandas as pd
import streamlit as st

@st.cache_data
def load_data():
    base = Path("data/processed")
    dashboard = pd.read_csv(base / "monthly_power_dashboard.csv", parse_dates=["month"])
    region = pd.read_csv(base / "monthly_region_contract_usage.csv", parse_dates=["month"])
    generation = pd.read_csv(base / "monthly_generation_mix.csv", parse_dates=["month"])
    sold = pd.read_csv(base / "monthly_power_sold_by_contract.csv", parse_dates=["month"])
    supply = pd.read_csv(base / "monthly_supply_stats.csv", parse_dates=["month"])
    return dashboard, region, generation, sold, supply
```

앱이 프로젝트 루트 `K-Power_Dashboard`에서 실행된다는 전제로 작성하라.

실행 명령:

```bash
cd K-Power_Dashboard
streamlit run app.py
```

## 7. 필수 필터

그래프 하단 또는 그래프 바로 아래 컨트롤 영역에 시작 연월과 종료 연월을 둔다.

`monthly_power_dashboard.csv`의 `month` 기준으로 선택 가능한 연월 목록을 만든다.

```python
available_months = sorted(df_dashboard["month"].dt.strftime("%Y-%m").unique())
```

시작 연월과 종료 연월은 반드시 선택해야 한다.

```python
start_month = st.selectbox("시작 연월", available_months, index=0)
end_month = st.selectbox("종료 연월", available_months, index=len(available_months) - 1)
```

검증:

```python
if start_month > end_month:
    st.error("시작 연월은 종료 연월보다 늦을 수 없습니다.")
    st.stop()
```

선택 기간 필터링은 월 문자열 기준으로 해도 된다.

```python
df_dashboard["month_str"] = df_dashboard["month"].dt.strftime("%Y-%m")
filtered = df_dashboard[
    (df_dashboard["month_str"] >= start_month)
    & (df_dashboard["month_str"] <= end_month)
]
```

## 8. 선택 필터

필터 영역에는 아래 선택지를 둔다.

| 필터 | 대상 뷰 | 기본값 |
|---|---|---|
| 분석 관점 | 전체 | 수요 추세 |
| 지역 | 지역별 비교 | 전체 |
| 시군구 | 지역별 비교 상세 | 전체 |
| 계약종 | 지역별 비교, 판매량 비교 | 합 계 |
| 발전원 | 발전량 비교, 발전원 믹스 | 전체 |
| Top N | 지역별 비교 | 10 |

시도 목록:

```python
sido_options = ["전체"] + sorted(df_region["sido"].dropna().unique().tolist())
```

계약종 목록:

```python
contract_options = ["합 계"] + [
    c for c in sorted(df_region["contract_type"].dropna().unique().tolist())
    if c != "합 계"
]
```

발전원 목록:

```python
energy_options = ["전체"] + sorted(df_generation["energy_source"].dropna().unique().tolist())
```

## 9. 핫버튼

분석 관점을 빠르게 바꾸는 버튼을 그래프 하단에 배치한다.

버튼 목록:

- `수요 추세`
- `수요-공급 부담`
- `발전량 비교`
- `발전원 믹스`
- `지역별 비교`
- `기간별 비교`
- `YoY 변화`

상태 저장:

```python
if "active_view" not in st.session_state:
    st.session_state.active_view = "수요 추세"

for view in views:
    if st.button(view):
        st.session_state.active_view = view
```

`st.session_state.active_view` 값에 따라 중앙 그래프를 렌더링한다.

## 10. KPI 카드

선택 기간을 반영해 상단 KPI를 계산한다.

표시할 KPI:

1. 평균 수요
   - 계산: `filtered_dashboard["demand_avg_mw"].mean()`
   - 단위: `MW`

2. 최대 피크 수요
   - 계산: `filtered_dashboard["demand_peak_mw"].max()`
   - 단위: `MW`

3. 총 수요전력량
   - 계산: `filtered_dashboard["demand_energy_gwh"].sum()`
   - 단위: `GWh`

4. 총 발전량
   - 계산: `filtered_dashboard["generation_total_gwh"].sum(skipna=True)`
   - 단위: `GWh`
   - 값이 모두 결측이면 `데이터 없음`

5. 최저 공급예비율
   - 계산: `filtered_dashboard["supply_reserve_rate_pct"].min(skipna=True)`
   - 단위: `%`
   - 값이 모두 결측이면 `데이터 없음`

6. 전력부담 상태
   - 최저 공급예비율 기준으로 산정

전력부담 상태 함수:

```python
def classify_burden(reserve_rate):
    if pd.isna(reserve_rate):
        return "데이터 없음", "#64748b"
    if reserve_rate < 5:
        return "위험", "#dc2626"
    if reserve_rate < 7:
        return "경계", "#ea580c"
    if reserve_rate < 10:
        return "주의", "#ca8a04"
    if reserve_rate < 15:
        return "관심", "#2563eb"
    return "안정", "#16a34a"
```

KPI 카드는 짧고 명확하게 표시한다.

## 11. 그래프 구현 명세

Plotly를 사용하라.

공통 설정:

```python
fig.update_layout(
    template="plotly_white",
    hovermode="x unified",
    height=560,
    margin=dict(l=20, r=20, t=60, b=40),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)
```

### 11.1 수요 추세

데이터:

- `filtered_dashboard`

그래프:

- 선 그래프
- X축: `month`
- Y축: `MW`

Trace:

- `demand_avg_mw`: 평균 수요
- `demand_peak_mw`: 최대 수요

색상:

- 평균 수요: `#2563eb`
- 최대 수요: `#ef4444`

추가:

- `demand_energy_gwh`는 hover 또는 보조 선택 지표로 표시한다.

### 11.2 수요-공급 부담

데이터:

- `filtered_dashboard`

필수 컬럼:

- `demand_peak_mw`
- `supply_capacity_mw`
- `supply_reserve_rate_pct`

그래프:

- 이중축 선 그래프
- 왼쪽 Y축: `MW`
- 오른쪽 Y축: `공급예비율 %`

Trace:

- 최대 수요 `demand_peak_mw`
- 공급능력 `supply_capacity_mw`
- 공급예비율 `supply_reserve_rate_pct`

예비율 강조:

- `supply_reserve_rate_pct < 10`인 달은 배경 band를 표시한다.
- `< 10`: 주황 계열
- `< 5`: 빨강 계열

Plotly `add_vrect`를 사용한다.

```python
for _, row in burden_months.iterrows():
    fig.add_vrect(
        x0=row["month"] - pd.Timedelta(days=15),
        x1=row["month"] + pd.Timedelta(days=15),
        fillcolor="#f97316",
        opacity=0.18,
        line_width=0,
    )
```

결측 처리:

- 선택 기간에 공급 데이터가 전혀 없으면 그래프 대신 안내 문구를 표시한다.

안내 문구:

```text
선택한 기간에는 공급능력/공급예비율 데이터가 없습니다. 현재 전력통계월보 상세 데이터는 2024-12~2025-12 구간만 포함되어 있습니다.
```

### 11.3 발전량 비교

기본 데이터:

- `filtered_dashboard`

그래프:

- 막대그래프
- X축: `month`
- Y축: `generation_total_gwh`

발전원 필터가 `전체`일 때:

- `generation_total_gwh` 기준 월별 총 발전량 표시

발전원 필터가 특정 값일 때:

- `filtered_generation`에서 `energy_source == selected_energy` 필터
- Y축: `generation_gwh`

결측 처리:

- 발전량 데이터가 없는 기간이면 안내 문구 표시

### 11.4 발전원 믹스

데이터:

- `filtered_generation`

그래프:

- stacked bar
- X축: `month`
- Y축: `generation_gwh`
- 색상: `energy_source`

추가:

- hover에 `generation_share_pct` 표시

### 11.5 지역별 비교

데이터:

- `filtered_region`

기본 필터:

- `contract_type == selected_contract`
- 기본값은 `합 계`

지역이 `전체`일 때:

- `sido`별 `usage_gwh` 합산

지역이 특정 시도일 때:

- 해당 시도의 `sigungu`별 `usage_gwh` 합산

그래프:

- 가로 막대그래프
- 정렬: 사용량 내림차순
- Top N 적용

주의:

- `contract_type == "합 계"`와 개별 계약종을 동시에 합산하지 말라.

### 11.6 기간별 비교

데이터:

- `filtered_dashboard`

그래프:

- grouped bar
- X축: `month_num`
- Y축: 선택 지표
- 색상: `year`

기본 지표:

- `demand_energy_gwh`

선택 가능한 지표:

- `demand_energy_gwh`
- `demand_peak_mw`
- `region_usage_total_gwh`

### 11.7 YoY 변화

데이터:

- `filtered_dashboard`

그래프:

- diverging bar
- X축: `month`
- Y축: 선택 YoY 지표

기본 지표:

- `demand_energy_gwh_yoy_pct`

선택 가능한 지표:

- `demand_energy_gwh_yoy_pct`
- `demand_peak_mw_yoy_pct`
- `region_usage_total_gwh_yoy_pct`

색상:

- 0 이상: 빨강 계열
- 0 미만: 파랑 계열

## 12. 하단 요약 영역

그래프 아래에 선택 기간 요약을 표시한다.

표시 항목:

- 평균 전력수요
- 최대 피크월과 값
- 최저 공급예비율월과 값
- 발전량 최대월과 값
- 지역 사용량 최대 지역

예:

```text
평균 전력수요: 65,123 MW
최대 피크월: 2025-08, 95,951 MW
최저 공급예비율월: 2025-08, 9.4%
발전량 최대월: 2025-08, 57,162 GWh
사용량 최대 지역: 경기도
```

## 13. 원천 데이터 테이블

하단에 현재 그래프에 사용된 데이터를 `st.dataframe`으로 보여준다.

뷰별 테이블:

- `수요 추세`: `filtered_dashboard`
- `수요-공급 부담`: 공급 관련 컬럼만 추린 `filtered_dashboard`
- `발전량 비교`: `filtered_dashboard` 또는 `filtered_generation`
- `발전원 믹스`: `filtered_generation`
- `지역별 비교`: 집계 전 또는 집계 후 지역 데이터
- `기간별 비교`: `filtered_dashboard`
- `YoY 변화`: YoY 컬럼 중심 데이터

## 14. 디자인 기준

밝은 배경의 실무형 대시보드로 만든다.

색상:

- 수요: `#ef4444`
- 공급: `#2563eb`
- 발전: `#14b8a6`
- 예비율: `#22c55e`
- 관심: `#2563eb`
- 주의: `#ca8a04`
- 경계: `#ea580c`
- 위험: `#dc2626`
- 배경: `#f8fafc`
- 텍스트: `#0f172a`

CSS는 과하지 않게 사용한다.

요구사항:

- KPI 카드는 8px 이하 radius
- 그래프는 충분히 크게
- 버튼과 필터 텍스트가 모바일/데스크톱에서 잘리지 않게 한다
- 앱 내부에 긴 사용 설명 문구를 넣지 않는다
- 결측 안내는 짧고 명확하게 표시한다

## 15. 결측 데이터 처리

필수 원칙:

- 결측 데이터 때문에 앱이 중단되면 안 된다.
- 그래프에 필요한 핵심 컬럼이 모두 결측이면 그래프 대신 안내 문구를 띄운다.
- 일부만 결측이면 Plotly가 선을 끊어서 표시하게 둔다.

발전/공급 데이터 안내:

```text
현재 전력통계월보 상세 월별 데이터는 2024-12~2025-12 구간만 포함되어 있습니다. 이전 월별 발전/공급 데이터가 필요하면 과거 전력통계월보 파일을 추가해야 합니다.
```

지역 데이터 안내:

```text
선택한 기간 또는 필터 조건에 해당하는 지역 사용량 데이터가 없습니다.
```

## 16. 구현 함수 권장안

`app.py` 내부 함수는 아래처럼 분리하라.

```python
def load_data():
    ...

def classify_burden(reserve_rate):
    ...

def filter_by_month(df, start_month, end_month):
    ...

def render_kpi_cards(filtered_dashboard, filtered_region):
    ...

def render_hot_buttons():
    ...

def render_demand_trend(df):
    ...

def render_supply_burden(df):
    ...

def render_generation_bar(df, generation_df, selected_energy):
    ...

def render_generation_mix(generation_df):
    ...

def render_region_compare(region_df, selected_sido, selected_sigungu, selected_contract, top_n):
    ...

def render_period_compare(df, metric):
    ...

def render_yoy_change(df, metric):
    ...

def render_summary(filtered_dashboard, filtered_region):
    ...

def render_source_table(active_view, ...):
    ...
```

## 17. 완료 기준

구현 완료 후 아래를 확인하라.

- `streamlit run app.py`로 앱이 실행된다.
- 앱 첫 화면에 KPI 카드와 큰 중앙 그래프가 보인다.
- 시작 연월과 종료 연월을 바꾸면 KPI, 그래프, 테이블이 함께 갱신된다.
- 핫버튼을 누르면 중앙 그래프가 바뀐다.
- `수요 추세`는 선 그래프로 표시된다.
- `수요-공급 부담`은 수요, 공급능력, 공급예비율을 함께 표시한다.
- 예비율 10% 미만 구간은 눈에 띄게 강조된다.
- `발전량 비교`는 막대그래프로 표시된다.
- `발전원 믹스`는 stacked bar로 표시된다.
- `지역별 비교`는 선택 기간 합산 기준으로 표시된다.
- `기간별 비교`는 월별/연도별 grouped bar로 표시된다.
- `YoY 변화`는 증감 방향이 잘 보이는 막대그래프로 표시된다.
- 공급/발전 데이터가 없는 기간을 선택해도 앱이 깨지지 않는다.
- 하단에서 현재 그래프에 사용된 원천 데이터를 확인할 수 있다.

## 18. 절대 하지 말아야 할 것

- 날씨 분석을 억지로 구현하지 말라.
- `합 계`와 개별 계약종을 같이 합산하지 말라.
- 결측치를 0으로 채워서 실제 데이터처럼 보이게 하지 말라.
- 기존 원본 CSV를 덮어쓰지 말라.
- 전력통계월보의 부족한 과거 발전량 데이터를 임의로 생성하지 말라.
- 대시보드를 랜딩페이지처럼 만들지 말라.
- 첫 화면을 설명문 중심으로 만들지 말라. 첫 화면은 실제 분석 화면이어야 한다.

## 19. 최종 산출물

필수:

- `K-Power_Dashboard/app.py`
- 필요 시 수정된 `K-Power_Dashboard/requirements.txt`

선택:

- 보조 함수 파일
- 간단한 실행 안내 문서

최종 응답에는 다음을 포함하라.

- 어떤 파일을 수정했는지
- 실행 명령어
- 구현된 분석 뷰 목록
- 데이터 한계로 인해 안내 처리한 부분


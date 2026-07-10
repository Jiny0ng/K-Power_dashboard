# Streamlit 월간 전력 대시보드 구현 제안서

## 1. 목표

월 단위 전력 데이터를 이용해 사용자가 기간을 선택하고, 수요량·공급량·발전량·지역별 사용량·전력부담 상태를 한 화면에서 비교할 수 있는 Streamlit 대시보드를 만든다.

이번 버전의 목표는 예측 모델이나 날씨 분석이 아니라, 현재 보유한 월 단위 데이터를 정확하게 시각화하는 것이다.

## 2. 현재 사용 가능한 데이터

데이터는 `data/processed` 아래 CSV를 기준으로 사용한다.

| 파일 | 용도 | 주요 기간 | 주요 컬럼 |
|---|---|---:|---|
| `monthly_power_dashboard.csv` | 메인 월간 요약 | 2023-01 ~ 2025-12 | `demand_avg_mw`, `demand_peak_mw`, `demand_energy_gwh`, `generation_total_gwh`, `sold_total_gwh`, `supply_reserve_rate_pct` |
| `monthly_region_contract_usage.csv` | 지역/계약종별 사용량 | 2023-01 ~ 2026-04 | `sido`, `sigungu`, `contract_type`, `usage_gwh` |
| `monthly_generation_mix.csv` | 발전원별 발전량/비중 | 2024-12 ~ 2025-12 | `energy_source`, `generation_gwh`, `generation_share_pct` |
| `monthly_power_sold_by_contract.csv` | 계약종별 판매전력량 | 2024-12 ~ 2025-12 | `contract_type`, `sold_gwh` |
| `monthly_supply_stats.csv` | 공급능력/예비율 | 2024-12 ~ 2025-12 | `supply_capacity_mw`, `peak_power_mw`, `supply_reserve_rate_pct` |

### 데이터 한계

- 발전량, 판매량, 공급예비율은 현재 월보 파일 기준으로 `2024-12 ~ 2025-12`만 채워져 있다.
- `2023-01 ~ 2025-12` 전체 기간 비교는 수요량과 지역 사용량 중심으로 가능하다.
- 날씨 데이터가 없으므로 이번 Streamlit 버전에서는 날씨 영향 분석을 제외한다.

## 3. 대시보드 정보 구조

### 첫 화면 구조

1. 상단 헤더
   - 제목: `K-Power 월간 전력 대시보드`
   - 부제: `월 단위 수요·공급·발전·지역 사용량 비교`

2. KPI 카드 영역
   - 선택 기간 평균 수요
   - 선택 기간 최대 피크 수요
   - 선택 기간 총 발전량
   - 최저 공급예비율
   - 전력부담 상태

3. 중앙 메인 그래프 영역
   - 화면에서 가장 큰 영역
   - 선택한 분석 관점에 따라 그래프를 완전히 교체

4. 그래프 하단 필터 영역
   - 시작 연월
   - 종료 연월
   - 분석 지표
   - 그래프 방식
   - 지역
   - 계약종
   - 발전원

5. 핫버튼 영역
   - `수요 추세`
   - `수요-공급 부담`
   - `발전량 비교`
   - `발전원 믹스`
   - `지역별 비교`
   - `기간별 비교`
   - `YoY 변화`

6. 하단 검증 영역
   - 선택 기간 요약
   - 그래프에 사용된 원천 데이터 테이블

## 4. Streamlit 레이아웃 설계

### 권장 파일 구조

```text
K-Power_Dashboard/
├── app.py
├── data/
│   └── processed/
│       ├── monthly_power_dashboard.csv
│       ├── monthly_region_contract_usage.csv
│       ├── monthly_generation_mix.csv
│       ├── monthly_power_sold_by_contract.csv
│       └── monthly_supply_stats.csv
├── scripts/
│   └── build_dashboard_data.py
└── docs/
    └── streamlit_dashboard_implementation_plan.md
```

### 페이지 설정

```python
st.set_page_config(
    page_title="K-Power 월간 전력 대시보드",
    page_icon="⚡",
    layout="wide",
)
```

### 주요 세션 상태

핫버튼을 눌렀을 때 현재 분석 관점을 유지하기 위해 `st.session_state`를 사용한다.

```python
if "active_view" not in st.session_state:
    st.session_state.active_view = "수요 추세"
```

핫버튼 클릭 시:

```python
if st.button("수요-공급 부담"):
    st.session_state.active_view = "수요-공급 부담"
```

## 5. 필터 설계

### 필수 필터

시작 연월과 종료 연월은 반드시 선택하게 한다.

권장 방식:

```python
available_months = sorted(df_dashboard["month"].dt.strftime("%Y-%m").unique())
start_month = st.selectbox("시작 연월", available_months, index=0)
end_month = st.selectbox("종료 연월", available_months, index=len(available_months) - 1)
```

검증 규칙:

```python
if start_month > end_month:
    st.error("시작 연월은 종료 연월보다 늦을 수 없습니다.")
    st.stop()
```

### 선택 필터

| 필터 | 사용 뷰 | 기본값 |
|---|---|---|
| `지역` | 지역별 비교 | 전체 |
| `시군구` | 지역별 비교 상세 | 전체 |
| `계약종` | 지역별 비교, 판매량 비교 | 합 계 |
| `발전원` | 발전원 믹스, 발전량 비교 | 전체 |
| `정렬 기준` | 지역별 비교 | 사용량 내림차순 |
| `Top N` | 지역별 비교 | 10 |

### 계약종 주의

`monthly_region_contract_usage.csv`에는 `합 계`가 포함되어 있다.

- 전체 사용량을 볼 때: `contract_type == "합 계"` 사용
- 계약종별 구성 차트를 볼 때: `contract_type != "합 계"` 사용
- `합 계`와 개별 계약종을 함께 합산하면 중복 집계가 된다.

## 6. 분석 관점별 그래프 명세

### 6.1 수요 추세

목적: 월별 수요 흐름과 피크 변화를 확인한다.

데이터:

- 파일: `monthly_power_dashboard.csv`
- 컬럼:
  - `demand_avg_mw`
  - `demand_peak_mw`
  - `demand_energy_gwh`

그래프:

- 기본: 선 그래프
- X축: `month`
- Y축: `MW` 또는 `GWh`
- 추천 trace:
  - 평균 수요 `demand_avg_mw`
  - 최대 수요 `demand_peak_mw`

추가 표시:

- 피크 수요가 선택 기간 평균보다 높은 달에 마커 강조
- hover에 `전년동월 대비 demand_energy_gwh_yoy_pct` 표시

### 6.2 수요-공급 부담

목적: 수요와 공급능력을 함께 보고, 전력부담이 커지는 달을 눈에 띄게 표시한다.

데이터:

- 파일: `monthly_power_dashboard.csv`
- 컬럼:
  - `demand_peak_mw`
  - `supply_capacity_mw`
  - `supply_reserve_rate_pct`
  - `generation_total_gwh`

그래프:

- 이중축 선 그래프
- 왼쪽 Y축: `MW`
- 오른쪽 Y축: `공급예비율 %`
- trace:
  - 최대 수요 `demand_peak_mw`
  - 공급능력 `supply_capacity_mw`
  - 공급예비율 `supply_reserve_rate_pct`

전력부담 강조:

| 공급예비율 | 상태 | 색상 |
|---:|---|---|
| 15% 이상 | 안정 | 초록 |
| 10% 이상 15% 미만 | 관심 | 파랑 |
| 7% 이상 10% 미만 | 주의 | 노랑 |
| 5% 이상 7% 미만 | 경계 | 주황 |
| 5% 미만 | 위험 | 빨강 |

표시 방식:

- `supply_reserve_rate_pct < 10`인 달은 그래프 배경에 옅은 주황 또는 빨강 band 표시
- 최저 예비율 달은 annotation으로 표시

주의:

- 공급 데이터가 없는 기간을 선택하면 “해당 기간의 공급 데이터가 부족합니다” 안내를 띄운다.

### 6.3 발전량 비교

목적: 월별 총 발전량을 비교한다.

데이터:

- 파일: `monthly_power_dashboard.csv`
- 컬럼:
  - `generation_total_gwh`

그래프:

- 막대 그래프
- X축: `month`
- Y축: `generation_total_gwh`

옵션:

- 발전원 선택이 `전체`면 총 발전량 막대
- 발전원 선택이 특정 값이면 `monthly_generation_mix.csv`에서 해당 발전원만 필터링

### 6.4 발전원 믹스

목적: 발전원별 구성 비중을 비교한다.

데이터:

- 파일: `monthly_generation_mix.csv`
- 컬럼:
  - `energy_source`
  - `generation_gwh`
  - `generation_share_pct`

그래프:

- 월별 stacked bar
- X축: `month`
- Y축: `generation_gwh`
- 색상: `energy_source`

보조 그래프:

- 선택한 월 하나를 기준으로 donut chart를 추가할 수 있다.
- 단, 첫 버전에서는 stacked bar만 구현해도 충분하다.

### 6.5 지역별 비교

목적: 선택 기간 동안 어느 지역의 사용량이 큰지 비교한다.

데이터:

- 파일: `monthly_region_contract_usage.csv`
- 기본 필터:
  - `contract_type == "합 계"`

그래프:

- 가로 막대 그래프
- X축: `usage_gwh`
- Y축: `sido`
- 정렬: 사용량 내림차순

옵션:

- `Top N`: 상위 5, 10, 15, 전체
- `시도` 선택 시 `sigungu` 단위 비교로 전환
- `계약종`을 개별 값으로 선택하면 해당 계약종만 비교

### 6.6 기간별 비교

목적: 같은 월의 연도별 차이 또는 선택 기간 간 차이를 비교한다.

데이터:

- 파일: `monthly_power_dashboard.csv`
- 컬럼:
  - `year`
  - `month_num`
  - `demand_energy_gwh`
  - `region_usage_total_gwh`

그래프:

- grouped bar
- X축: `month_num`
- Y축: 선택 지표
- 색상: `year`

권장 지표:

- 수요전력량 `demand_energy_gwh`
- 지역 사용량 `region_usage_total_gwh`
- 피크 수요 `demand_peak_mw`

### 6.7 YoY 변화

목적: 전년동월 대비 변화율을 빠르게 확인한다.

데이터:

- 파일: `monthly_power_dashboard.csv`
- 컬럼:
  - `demand_energy_gwh_yoy_pct`
  - `demand_peak_mw_yoy_pct`
  - `region_usage_total_gwh_yoy_pct`
  - `generation_total_gwh_yoy_pct`
  - `sold_total_gwh_yoy_pct`

그래프:

- diverging bar
- 0보다 크면 빨강 계열, 작으면 파랑 계열

주의:

- 발전량/판매량 YoY는 현재 데이터상 대부분 비어 있다.
- 첫 버전에서는 `demand_energy_gwh_yoy_pct`, `region_usage_total_gwh_yoy_pct` 중심으로 구현한다.

## 7. KPI 카드 명세

선택 기간 필터가 적용된 뒤 KPI를 계산한다.

| KPI | 계산식 | 표시 |
|---|---|---|
| 평균 수요 | `mean(demand_avg_mw)` | `MW` |
| 최대 피크 수요 | `max(demand_peak_mw)` | `MW` |
| 총 수요전력량 | `sum(demand_energy_gwh)` | `GWh` |
| 총 발전량 | `sum(generation_total_gwh)` | `GWh` |
| 최저 공급예비율 | `min(supply_reserve_rate_pct)` | `%` |
| 전력부담 상태 | 최저 공급예비율 기준 | 안정/관심/주의/경계/위험 |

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

## 8. 시각 디자인 기준

Streamlit 기본 UI를 쓰되, 그래프와 KPI가 중심이 되도록 CSS를 최소한으로 적용한다.

### 컬러

| 용도 | 색상 |
|---|---|
| 수요 | `#ef4444` |
| 공급 | `#2563eb` |
| 발전 | `#14b8a6` |
| 예비율 | `#22c55e` |
| 주의 | `#f59e0b` |
| 위험 | `#dc2626` |
| 배경 | `#f8fafc` |
| 텍스트 | `#0f172a` |

### 디자인 원칙

- 대시보드는 밝은 배경을 기본으로 한다.
- 그래프는 Plotly white template을 사용한다.
- KPI 카드는 8px 이하 radius를 사용한다.
- 카드 안에 장문 설명을 넣지 않는다.
- 그래프 하단의 필터는 한 줄 또는 두 줄로 정리한다.
- 사이드바 중심이 아니라 메인 페이지 하단 컨트롤 중심으로 구성한다.

## 9. 결측 데이터 처리

### 공급/발전 데이터 결측

현재 `2023-01 ~ 2024-11`에는 발전량/공급예비율 데이터가 없다.

처리 방식:

1. 해당 뷰에서 필요한 핵심 컬럼이 모두 결측이면 경고 표시
2. 일부만 결측이면 그래프는 표시하되, 결측 구간은 선이 끊기게 둔다
3. 안내 문구:

```text
현재 전력통계월보 상세 월별 데이터는 2024-12~2025-12 구간만 포함되어 있습니다.
이전 월별 발전/공급 데이터가 필요하면 과거 전력통계월보 파일을 추가해야 합니다.
```

### 지역 사용량 2026 데이터

지역 사용량은 2026-04까지 있지만, 메인 수요 데이터는 2025-12까지 있다.

첫 버전에서는 메인 대시보드 기간 선택 기준을 `monthly_power_dashboard.csv`의 기간으로 제한한다.

## 10. 구현 순서

### Step 1. 의존성 확인

`requirements.txt`에 아래 패키지가 필요하다.

```text
streamlit
plotly
pandas
numpy
```

현재 `requirements.txt`에는 `streamlit`, `plotly`가 없으므로 추가해야 한다.

### Step 2. 데이터 로더 구현

```python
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

### Step 3. 기간 필터 구현

월 문자열 `YYYY-MM` 기준으로 필터링한다.

### Step 4. KPI 함수 구현

선택 기간 데이터프레임을 입력받아 KPI dictionary를 반환한다.

### Step 5. 핫버튼과 active view 구현

`st.session_state.active_view`로 현재 뷰를 저장한다.

### Step 6. 그래프 함수 분리

`app.py`가 길어지지 않도록 아래 함수로 나눈다.

```python
def render_demand_trend(df):
    ...

def render_supply_burden(df):
    ...

def render_generation_bar(df, gen_mix, selected_source):
    ...

def render_generation_mix(gen_mix):
    ...

def render_region_compare(region_df, selected_sido, selected_contract, top_n):
    ...

def render_period_compare(df, metric):
    ...

def render_yoy_change(df, metric):
    ...
```

### Step 7. 원천 데이터 테이블 연결

현재 뷰에 사용된 필터링 데이터만 `st.dataframe`으로 표시한다.

### Step 8. 실행 확인

```bash
cd K-Power_Dashboard
streamlit run app.py
```

## 11. 첫 버전 완성 기준

아래 항목이 동작하면 첫 버전 완료로 본다.

- 앱이 `streamlit run app.py`로 실행된다.
- 시작/종료 연월을 바꾸면 모든 그래프와 KPI가 함께 갱신된다.
- 핫버튼을 누르면 중앙 그래프가 바뀐다.
- 수요 추세는 선 그래프로 표시된다.
- 수요-공급 부담 뷰에서 예비율 10% 미만 구간이 강조된다.
- 발전량 비교는 막대 그래프로 표시된다.
- 지역별 비교는 선택 기간 합산 기준으로 표시된다.
- 그래프 하단 또는 하단 섹션에서 원천 데이터를 확인할 수 있다.
- 공급/발전 데이터 결측 기간을 선택해도 앱이 깨지지 않고 안내 문구를 보여준다.

## 12. 이후 확장 아이디어

첫 버전 이후에 추가하면 좋은 기능:

- 과거 전력통계월보 파일을 추가해 2023~2024 월별 발전/공급 데이터 보강
- 월별 기온 데이터를 추가해 날씨 영향 분석 복원
- 지역별 지도 시각화
- 선택 기간 리포트 PDF 다운로드
- 특정 월을 클릭하면 상세 요약 패널 표시
- 이상치 탐지: 피크 수요가 전년동월 대비 급증한 달 자동 표시

## 13. 구현 시 우선순위

1. 기간 필터와 데이터 로딩 안정화
2. KPI 카드
3. 수요 추세 그래프
4. 수요-공급 부담 그래프
5. 발전량/발전원 믹스
6. 지역별 비교
7. 기간별 비교와 YoY 변화
8. 스타일 정리와 결측 안내


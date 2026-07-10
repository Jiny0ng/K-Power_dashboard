<div align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white"/>
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white"/>
  <img src="https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white"/>
</div>

<br/>

<div align="center">
  <h1>⚡ K-Power Analytics Dashboard</h1>
  <p><strong>대한민국 전력 수급 및 지역별 소비 트렌드를 한눈에 파악하는 인터랙티브 대시보드</strong></p>
</div>

---

## 💡 프로젝트 소개 (Project Overview)
**K-Power Analytics**는 국가 단위의 거시적인 전력망 데이터(수요, 공급, 발전량)와 미시적인 지역구 단위의 전력 소비 데이터를 결합하여 **인사이트를 도출**하는 데이터 시각화 웹 어플리케이션입니다.

단순히 숫자를 나열하는 것을 넘어, **"언제 국가 전력망의 예비율이 위험 수준에 도달했는지"**, **"어떤 지역과 발전원이 그 흐름을 주도했는지"**를 직관적인 차트와 UI로 풀어냅니다. 데이터 기반의 의사결정(Data-Driven Decision)과 에너지 모니터링의 중요성을 강조하기 위해 기획되었습니다.

<br/>

## ✨ 핵심 기능 (Key Features)

### 1. 📊 한눈에 들어오는 Executive 요약 (Top KPIs)
- **월 단위 핵심 지표 요약**: 최대 전력 수요, 총 발전량, 공급 예비율 등 핵심 지표(KPI)를 대시보드 상단에 카드 형태로 배치.
- **YoY(전년 동월 대비) 분석**: 과거 동월 대비 증감률을 즉시 표기하여 트렌드의 상승/하강 국면을 빠르게 인지.

### 2. 📉 수요-공급 예비율 복합 추이 (Dual-Axis Charting)
- **부담 구간 자동 감지**: 전력 공급 예비율이 10% 미만으로 떨어지는 달을 주의 구간으로, 5% 미만 구간은 위험 구간으로 차트상에 시각화.
- **다차원 데이터 병합**: `Plotly`의 이중 Y축을 활용하여 전력량(MW)과 예비율(%)이라는 다른 단위의 데이터를 하나의 유기적인 흐름으로 시각화.

### 3. 🎯 전력부담 상태 카드 및 구간 강조 (Burden Status)
- 공급 예비율 데이터를 바탕으로 선택 기간의 전력부담 상태를 KPI 카드로 요약.
- 예비율이 낮은 달을 그래프 배경색과 범례로 표시하여 전력부담 구간을 빠르게 식별.

### 4. 🗺️ 다각도 인사이트 뷰 (Interactive Views)
- **지역별 비교**: 선택한 지역(시도/시군구)의 월별 전력 사용량 변화 추이를 그룹 막대그래프로 비교.
- **발전원 믹스**: 원자력, 석탄, 가스, 신재생 등 에너지원별 발전 비중을 누적 차트로 제공.
- **기간별 YoY 변화**: 특정 지표들의 연도별 동월 변화 흐름을 한눈에 볼 수 있는 비교 분석 탭 제공.

<br/>

## 🛠️ 기술 스택 (Tech Stack)
- **Data Manipulation**: `Pandas` (결측치 처리, Data Merge, 파생 변수 및 YoY 계산 연산 수행)
- **Frontend / Web Framework**: `Streamlit` (반응형 웹 UI, Custom CSS 적용을 통한 미려한 레이아웃 설계)
- **Data Visualization**: `Plotly Graph Objects` & `Plotly Express` (고급 인터랙티브 차트 구현)
- **Environment**: Python 3.11+, Jupyter Notebook

<br/>

## ⚙️ 데이터 파이프라인 (Data Pipeline)
본 프로젝트의 백엔드 데이터 처리는 강력한 병합(Merge) 프로세스를 거칩니다.
1. **Raw Data**: 시간 단위 전국 전력 수요, 월 단위 시군구 전력 사용량, KEPCO 전력통계월보.
2. **Aggregation**: 시간 단위 데이터를 월 단위 피크/평균치로 리샘플링 및 집계.
3. **Data Mart**: `month` 기준 전국 월간 요약 데이터(`monthly_power_dashboard.csv`)를 만들고, 지역·발전원·공급 통계는 분석 목적별 보조 CSV로 분리 관리.

<br/>

## 🚀 시작하기 (Getting Started)

### 1. 가상환경 설정 및 패키지 설치
```bash
# 레포지토리 클론 후 프로젝트 디렉토리 이동
cd K-Power_Dashboard

# 가상환경 활성화 (macOS/Linux)
source .venv/bin/activate

# 의존성 패키지 설치
pip install -r requirements.txt
```

### 2. 대시보드 실행
```bash
streamlit run Dashboard_verGPT_app.py --server.port 8503
```
> 터미널 실행 후 브라우저에서 `http://localhost:8503` 에 접속하여 대시보드를 확인하세요.

### (선택) Jupyter Notebook을 통한 실행
- `Dashboard_verGPT.ipynb` 파일을 열어 셀을 순차적으로 실행하면, 코드를 업데이트하고 백그라운드에서 스트림릿 서버를 손쉽게 구동할 수 있습니다.

<br/>

## 📂 프로젝트 구조 (Project Structure)
```text
K-Power_Dashboard/
├── Dashboard_verGPT.ipynb      # 대시보드 코드 생성 및 실행 관리용 노트북
├── Dashboard_verGPT_app.py     # Streamlit 대시보드 메인 어플리케이션 코드
├── DataLoad.ipynb              # 원천 데이터 탐색 및 EDA 노트북
├── data/
│   ├── raw/                    # 원천 데이터 (전력수요, 통계월보 등)
│   ├── elec_use/               # 지역별 전력사용량 Raw Excel
│   └── processed/              # 병합 및 정제 완료된 Data Mart (CSV)
├── scripts/
│   └── build_dashboard_data.py # 데이터 전처리 자동화 스크립트
├── requirements.txt            # 프로젝트 의존성 패키지 명세
└── README.md                   # 프로젝트 개요 및 가이드
```

<br/>

## 🌱 향후 발전 방향 (Future Works)
- [ ] 기상청 데이터(월평균 기온, 폭염 일수 등)를 API로 연동하여 기상 이변이 전력 수요에 미치는 상관관계 분석 추가.
- [ ] 지도 공간 데이터(GeoJSON)를 결합한 대한민국 지역별 전력 소비량 Choropleth Map 시각화.
- [ ] 대용량 데이터를 원활하게 쿼리하기 위한 가벼운 RDBMS(SQLite 또는 DuckDB) 연동 설계.

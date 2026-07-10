# ⚡ K-Power Risk Dashboard

> **날씨와 태양광 발전량을 반영한 전력수요 및 순수요 위험도 분석 대시보드**

공공 전력·기상·태양광 데이터를 결합하여 전력 수급 상태를 분석하고,  
예비율 기반 위험도와 태양광 완충 효과를 실시간으로 시각화하는 웹 대시보드입니다.

---

## 📌 프로젝트 개요

전력망 부담은 단순 전력수요 하나로 판단할 수 없습니다.  
이 프로젝트는 다음 핵심 질문에 답하는 것을 목표로 합니다.

- 날씨(기온·습도)가 전력수요를 얼마나 증가시키는가?
- 태양광 발전은 전력수요를 얼마나 완충하는가?
- 현재 전력망의 예비율은 안전한 수준인가?
- 전력 수급 위기 상황을 사전에 감지할 수 있는가?

```
전력망 부담도 =
  전력수요
  + 날씨로 인한 냉난방 수요
  - 태양광 발전 완충 효과
  + 예비율 하락 위험©
```

> ⚠️ **면책 고지**  
> 본 위험도는 공개 데이터 기반의 자체 분석 지표이며,  
> 실제 정전 발생 확률이나 공식 전력경보를 의미하지 않습니다.

---

## 🗂 사용 데이터

| 구분 | 데이터 | 출처 |
|------|--------|------|
| 전력 | 시간별 전력수요, 공급능력, 공급예비력, 예비율 | 한국전력거래소 (data.go.kr) |
| 태양광 | 지역별 시간별 태양광 발전량, 발전원별 발전량 | 한국전력거래소 (data.go.kr) |
| 날씨 | 기온, 습도, 강수량, 풍속, 하늘상태, 최고·최저기온 | 기상청 ASOS (data.go.kr) |
| 일정 | 시간, 요일, 주말, 공휴일, 계절 | 자체 생성 |

### 공공 API 목록

| API | 엔드포인트 |
|-----|-----------|
| 한국전력거래소 시간별 전국 전력수요량 | `https://infuser.odcloud.kr/oas/docs?namespace=15065266/v1` |
| 한국전력거래소 발전원별 발전량 (태양광) | `https://apis.data.go.kr/B552115/PvAmountByPwrGen/getPvAmountByPwrGen` |
| 기상청 지상(종관, ASOS) 일자료 조회서비스 | `https://apis.data.go.kr/1360000/AsosDalyInfoService/getWthrDataList` |
| 가구평균 전력사용량 | `api.odcloud.kr/api` |

---

## 📊 핵심 분석 지표

### 예비율
```
예비율(%) = 공급예비력 / 현재수요 × 100
```

### 순수요
```
순수요 = 전체 전력수요 - 태양광 발전량
```

### 태양광 완충지수
```
태양광 완충지수 = 동시간대 태양광 발전량 / 동시간대 전력수요
```

---

## 🚨 위험도 기준

| 예비율 | 위험 단계 | 색상 |
|--------|-----------|------|
| 15% 이상 | 🟢 안정 | Green |
| 10 ~ 15% | 🔵 관심 | Blue |
| 7 ~ 10% | 🟡 주의 | Yellow |
| 5 ~ 7% | 🟠 경계 | Orange |
| 5% 미만 | 🔴 위험 | Red |

---

## 🖥 대시보드 페이지 구성

### 1. 전력 수급 현황
- 현재 전력수요 / 공급능력 / 공급예비력 / 예비율
- 태양광 발전량 / 순수요
- 현재 위험 단계 표시

### 2. 날씨 기반 전력수요 분석
- 기온과 전력수요의 관계 분석
- 습도와 전력수요의 관계 분석
- 폭염일 / 비폭염일 비교
- 평일 / 주말 수요 패턴 비교

### 3. 태양광 발전 및 순수요 분석
- 태양광 발전량 시계열 그래프
- 전력수요와 태양광 발전량 비교
- 순수요 변화 추이
- 태양광 완충 효과 시각화

### 4. 전력수요 예측
- 24시간 전력수요 예측
- 실제값과 예측값 비교
- 예측 오차 시각화
- 피처 중요도 차트

---

## 🛠 기술 스택

### Frontend
```
Next.js · TypeScript · Recharts / Plotly
```

### Backend
```
FastAPI · Python
```

### Database
```
PostgreSQL
```

### ML / 분석
```
LightGBM · XGBoost · scikit-learn
SHAP · pandas · numpy
```

### 스케줄러
```
APScheduler
```

### 배포
```
Vercel (Frontend) · Render / Railway (Backend) · Docker
```

---

## 📁 프로젝트 구조

```
K-Power_Risk_DashBoard/
│
├── frontend/               # Next.js 대시보드
│   ├── components/         # 재사용 UI 컴포넌트
│   ├── pages/              # 라우팅 페이지
│   └── public/             # 정적 자원
│
├── backend/                # FastAPI 서버
│   ├── api/                # 라우터 및 엔드포인트
│   ├── models/             # ML 모델 학습·추론
│   ├── scheduler/          # 데이터 수집 스케줄러
│   └── db/                 # DB 연결 및 스키마
│
├── data/
│   ├── raw/                # 공공 API 원본 데이터
│   ├── processed/          # 정제된 데이터
│   └── features/           # 피처 엔지니어링 결과
│
├── notebooks/              # 탐색적 데이터 분석 (EDA)
│
├── .env.example            # 환경변수 예시
├── docker-compose.yml
└── README.md
```

---

## 🚀 개발 순서

```
Step 1. 데이터 확보
  ├── 전력수요 API 연동
  ├── 기상청 날씨 데이터 연동
  └── 태양광 발전량 데이터 연동

Step 2. 데이터 정제
  ├── 시간 단위 통합
  ├── 결측치 및 이상치 처리
  └── 날짜·시간 피처 생성 (요일, 공휴일, 계절 등)

Step 3. 분석
  ├── 기온과 전력수요 관계 분석
  ├── 태양광 발전량과 전력수요 비교
  ├── 순수요 계산
  └── 예비율 기반 위험도 산출

Step 4. 모델링
  ├── 기준선 모델 생성
  ├── LightGBM / XGBoost 학습
  ├── 24시간 전력수요 예측
  └── MAE · RMSE · MAPE 평가

Step 5. 대시보드 구현
  ├── 실시간 현황 카드
  ├── 시계열 그래프
  ├── 예측 그래프
  ├── 위험도 게이지
  └── 날짜·지역 필터
```

---

## ⚙️ 환경 설정

### 사전 요구 사항

- Python 3.10+
- Node.js 18+
- PostgreSQL 15+
- 공공데이터포털 API 키 ([data.go.kr](https://www.data.go.kr) 회원가입 필요)

### 설치 및 실행

```bash
# 1. 저장소 클론
git clone https://github.com/your-username/K-Power_Risk_DashBoard.git
cd K-Power_Risk_DashBoard

# 2. 환경변수 설정
cp .env.example .env
# .env 파일에 API 키 및 DB 정보 입력

# 3. 백엔드 실행
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# 4. 프론트엔드 실행
cd frontend
npm install
npm run dev
```

### 환경변수 (.env)

```env
# 공공 API 키
DATA_GO_KR_API_KEY=your_api_key_here

# 데이터베이스
DATABASE_URL=postgresql://user:password@localhost:5432/kpower

# 서버 설정
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
```

---

## 📈 MVP 핵심 분석 질문

이 대시보드는 다음 질문에 데이터 기반으로 답합니다.

1. 기온이 올라가면 전력수요가 얼마나 증가하는가?
2. 습도나 열대야가 수요 증가에 추가 영향을 주는가?
3. 강우량이나 흐린 날씨는 전력수요와 발전량에 어떤 영향을 주는가?
4. 인구가 많은 지역은 단순 사용량이 높은가, 1인당 사용량도 높은가?
5. 전력수요가 증가했을 때 공급가능량 대비 여유가 얼마나 줄어드는가?
6. 예비율이 특정 기준 이하로 떨어질 가능성이 있는가?
7. 현재 상태는 **안정 / 관심 / 주의 / 경계 / 위험** 중 어디에 해당하는가?

---

## 🤝 기여 방법

```bash
# 1. 이슈 생성 후 작업 시작
# 2. feature 브랜치 생성
git checkout -b feature/your-feature-name

# 3. 커밋
git commit -m "feat: 기능 설명"

# 4. PR 생성
```

---

## 📄 라이선스

MIT License

---

<p align="center">
  <sub>공개 데이터 기반 자체 분석 지표 · 공식 전력 경보와 무관</sub>
</p>

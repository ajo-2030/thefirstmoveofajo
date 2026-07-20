# FareStrip — 항공권 최저가 비교 웹사이트 (학습용 데모)

Amadeus와 Kiwi(Tequila) 두 항공권 API를 동시에 호출해서, 결과를 합친 뒤
가격이 가장 저렴한 순서로 보여주는 웹사이트입니다.

## 폴더 구조와 각 파일의 역할

```
flight-finder/
├── backend/                 → "주방": 요청을 처리하는 서버
│   ├── app.py                  메인 서버. 요청을 받아 두 API를 호출하고 결과를 합침
│   ├── amadeus_client.py       Amadeus API 전용 통신 담당 (인증 + 검색)
│   ├── kiwi_client.py          Kiwi API 전용 통신 담당 (검색)
│   ├── requirements.txt        이 프로젝트가 필요로 하는 Python 라이브러리 목록
│   └── .env.example            API 키를 넣는 설정 파일의 견본
│
└── frontend/                 → "홀": 사용자가 실제로 보는 화면
    ├── index.html               페이지의 뼈대 (검색창, 결과 영역)
    ├── style.css                디자인 (탑승권 컨셉의 카드 UI)
    └── script.js                버튼 클릭 시 서버에 요청하고 결과를 그려주는 동작
```

## 왜 이렇게 나눴나요?

- **backend와 frontend를 분리**한 이유: 화면(frontend)과 실제 항공사 데이터를 다루는 로직(backend)을 분리해두면, 나중에 화면 디자인만 바꾸거나 데이터 로직만 바꿀 때 서로 건드리지 않아도 됩니다.
- **amadeus_client.py / kiwi_client.py를 따로 뺀 이유**: 두 API는 인증 방식도, 응답 형식도, 날짜 형식도 다릅니다. 각자의 "번역 담당자"를 따로 두고, 그 결과를 `app.py`에서 공통된 형식으로 합치는 구조예요. 나중에 API를 하나 더 추가하고 싶으면(예: Skyscanner), `skyscanner_client.py`만 새로 만들면 됩니다.

## 실행 방법

### 1) API 키 발급받기
- Amadeus: https://developers.amadeus.com 에서 무료 가입 후 "Self-Service" API 키 발급 (API Key, API Secret 두 개를 줍니다)
- Kiwi: https://tequila.kiwi.com 에서 가입 후 API 키 발급

### 2) 백엔드 설정 및 실행
```bash
cd backend
pip install -r requirements.txt

# .env.example을 복사해서 .env 파일을 만들고, 발급받은 키를 채워 넣으세요
cp .env.example .env

python app.py
```
서버가 `http://localhost:5000` 에서 실행됩니다.

### 3) 프론트엔드 열기
`frontend/index.html` 파일을 브라우저로 그냥 더블클릭해서 열면 됩니다.
(혹은 VS Code의 "Live Server" 확장 프로그램을 쓰면 더 편합니다.)

### 4) 사용해보기
출발/도착 공항 코드(예: ICN → NRT)와 날짜를 입력하고 "최저가 검색"을 누르면,
Amadeus와 Kiwi 양쪽에서 받아온 항공권을 가격순으로 정렬해서 보여줍니다.
가장 저렴한 항공권에는 "최저가" 표시가 붙습니다.

## 다음에 발전시켜볼 수 있는 방향
1. 가격 알림 기능 (특정 노선이 목표가 이하로 떨어지면 이메일 발송)
2. 검색 결과를 데이터베이스에 저장해서 "가격 변동 그래프" 보여주기
3. 회원가입/로그인 추가해서 관심 노선 저장하기
4. 캐싱(Redis) 추가해서 같은 검색을 반복 호출하지 않도록 최적화

## 주의할 점
- 이 코드는 **학습/데모 목적**입니다. 실제 서비스로 운영하려면 API 요청량 제한(rate limit),
  에러 처리, 보안(키 노출 방지) 등을 더 꼼꼼히 다뤄야 합니다.
- Amadeus의 test 환경은 실제 항공권을 100% 정확하게 반영하지 않을 수 있습니다 (운영 환경은 별도 심사가 필요합니다).
 

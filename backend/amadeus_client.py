"""
amadeus_client.py
------------------
역할: Amadeus 항공권 검색 API와 통신하는 부분만 전담합니다.

Amadeus API를 쓰려면 두 단계가 필요합니다.
  1) 로그인(인증) 해서 "액세스 토큰"을 받는다 (OAuth2 client_credentials 방식)
  2) 그 토큰을 들고 실제 항공권 검색 API를 호출한다

즉 은행 창구에 비유하면:
  - get_access_token()  = 신분증 보여주고 출입증(토큰) 받는 것
  - search_flights()    = 그 출입증을 들고 창구(검색 API)에 가서 항공권 물어보는 것
"""

import os
import time
import requests

# Amadeus는 "테스트(sandbox)" 환경과 "운영(production)" 환경 URL이 다릅니다.
# 처음 개발할 땐 무료인 test 환경을 사용합니다.
AMADEUS_BASE_URL = "https://test.api.amadeus.com"

# 토큰을 매 요청마다 새로 받으면 느리고 비효율적이므로,
# 한 번 받은 토큰을 잠깐 메모리에 저장해서 재사용합니다. (캐싱)
_token_cache = {"access_token": None, "expires_at": 0}


def get_access_token():
    """
    Amadeus API 서버에 로그인해서 access_token(출입증)을 받아오는 함수.
    이미 유효한 토큰이 있으면 재사용하고, 없거나 만료됐으면 새로 발급받습니다.
    """
    now = time.time()
    if _token_cache["access_token"] and _token_cache["expires_at"] > now:
        return _token_cache["access_token"]

    api_key = os.environ.get("AMADEUS_API_KEY")
    api_secret = os.environ.get("AMADEUS_API_SECRET")

    if not api_key or not api_secret:
        raise RuntimeError(
            "AMADEUS_API_KEY / AMADEUS_API_SECRET 환경변수가 설정되지 않았습니다. "
            ".env 파일을 확인하세요."
        )

    response = requests.post(
        f"{AMADEUS_BASE_URL}/v1/security/oauth2/token",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={
            "grant_type": "client_credentials",
            "client_id": api_key,
            "client_secret": api_secret,
        },
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()

    _token_cache["access_token"] = data["access_token"]
    # expires_in은 보통 1799초(약 30분). 여유를 두고 60초 일찍 만료 처리.
    _token_cache["expires_at"] = now + data.get("expires_in", 1800) - 60

    return _token_cache["access_token"]


def search_flights(origin: str, destination: str, date: str, adults: int = 1):
    """
    실제 항공권을 검색하는 함수.

    매개변수:
      origin      - 출발지 공항 코드 (예: "ICN")
      destination - 도착지 공항 코드 (예: "NRT")
      date        - 출발 날짜, "YYYY-MM-DD" 형식 (예: "2026-08-10")
      adults      - 성인 승객 수

    반환값: 우리 웹사이트 전체에서 공통으로 쓸 "표준 형식"의 리스트.
    (Amadeus든 Kiwi든 결과 형식을 통일해야 화면에서 같이 정렬/표시하기 쉬움)
    """
    token = get_access_token()

    response = requests.get(
        f"{AMADEUS_BASE_URL}/v2/shopping/flight-offers",
        headers={"Authorization": f"Bearer {token}"},
        params={
            "originLocationCode": origin,
            "destinationLocationCode": destination,
            "departureDate": date,
            "adults": adults,
            "currencyCode": "KRW",
            "max": 10,  # 최대 10개 결과만 받아서 서버 부담 줄이기
        },
        timeout=15,
    )
    response.raise_for_status()
    raw_offers = response.json().get("data", [])

    return [_to_standard_format(offer) for offer in raw_offers]


def _to_standard_format(offer):
    """
    Amadeus가 돌려주는 복잡한 응답을,
    화면에서 쓰기 쉬운 간단한 형태로 바꿔주는 내부 함수.
    (사용자가 직접 호출할 일은 없어서 앞에 _ 를 붙였습니다)
    """
    itinerary = offer["itineraries"][0]
    first_segment = itinerary["segments"][0]
    last_segment = itinerary["segments"][-1]

    return {
        "source": "Amadeus",
        "airline": first_segment["carrierCode"],
        "price": float(offer["price"]["total"]),
        "currency": offer["price"]["currency"],
        "depart_time": first_segment["departure"]["at"],
        "arrive_time": last_segment["arrival"]["at"],
        "stops": len(itinerary["segments"]) - 1,
        "duration": itinerary.get("duration", ""),
    }

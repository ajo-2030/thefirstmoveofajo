"""
kiwi_client.py
---------------
역할: Kiwi.com의 Tequila API와 통신하는 부분만 전담합니다.

Kiwi는 Amadeus와 다르게 "API 키 하나"만 있으면 바로 검색이 가능해서
인증 절차(토큰 발급)가 없습니다. 그래서 이 파일은 amadeus_client.py보다
훨씬 짧습니다 - 검색 함수 하나면 끝!
"""

import os
import requests

KIWI_BASE_URL = "https://api.tequila.kiwi.com"


def search_flights(origin: str, destination: str, date: str, adults: int = 1):
    """
    Kiwi에서 항공권을 검색하는 함수.

    매개변수:
      origin      - 출발지 공항/도시 코드 (예: "ICN")
      destination - 도착지 공항/도시 코드 (예: "NRT")
      date        - 출발 날짜, "DD/MM/YYYY" 형식 (Kiwi는 이 날짜 형식을 씁니다!)
      adults      - 성인 승객 수

    반환값: amadeus_client.py와 동일한 "표준 형식" 리스트.
    """
    api_key = os.environ.get("KIWI_API_KEY")
    if not api_key:
        raise RuntimeError("KIWI_API_KEY 환경변수가 설정되지 않았습니다. .env 파일을 확인하세요.")

    # 프론트엔드는 "YYYY-MM-DD"로 보내주지만, Kiwi는 "DD/MM/YYYY"를 요구하므로 변환
    year, month, day = date.split("-")
    kiwi_date_format = f"{day}/{month}/{year}"

    response = requests.get(
        f"{KIWI_BASE_URL}/v2/search",
        headers={"apikey": api_key},
        params={
            "fly_from": origin,
            "fly_to": destination,
            "date_from": kiwi_date_format,
            "date_to": kiwi_date_format,
            "adults": adults,
            "curr": "KRW",
            "limit": 10,
            "sort": "price",
        },
        timeout=15,
    )
    response.raise_for_status()
    raw_results = response.json().get("data", [])

    return [_to_standard_format(item) for item in raw_results]


def _to_standard_format(item):
    """Kiwi 응답을 우리 웹사이트 공통 형식으로 변환하는 내부 함수."""
    return {
        "source": "Kiwi",
        "airline": ", ".join(item.get("airlines", [])),
        "price": float(item["price"]),
        "currency": "KRW",
        "depart_time": item["local_departure"],
        "arrive_time": item["local_arrival"],
        "stops": len(item.get("route", [])) - 1,
        "duration": str(item.get("duration", {}).get("total", "")),
    }

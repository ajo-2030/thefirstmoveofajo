"""
app.py
-------
역할: 우리 웹사이트의 "주방" 역할을 하는 서버 본체입니다.

흐름:
  1) 사용자가 프론트엔드(화면)에서 "서울 -> 도쿄, 8/10 검색" 버튼을 누름
  2) 브라우저가 이 서버의 /api/search 로 요청을 보냄
  3) 이 파일이 amadeus_client와 kiwi_client에게 "이 조건으로 검색해줘" 시킴
  4) 두 곳에서 받은 결과를 하나로 합치고, 가격 순으로 정렬
  5) 정렬된 결과를 다시 사용자 화면으로 전송

실행 방법 (README.md 참고):
  python app.py
"""

import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

import amadeus_client
import kiwi_client

# .env 파일에 적어둔 API 키들을 환경변수로 불러옵니다.
load_dotenv()

app = Flask(__name__)
# CORS: 프론트엔드(다른 주소/포트)에서 이 서버로 요청을 보낼 수 있게 허용해주는 설정.
CORS(app)


@app.route("/api/search", methods=["GET"])
def search():
    """
    예시 요청: /api/search?origin=ICN&destination=NRT&date=2026-08-10
    """
    origin = request.args.get("origin", "").upper()
    destination = request.args.get("destination", "").upper()
    date = request.args.get("date", "")

    # 입력값 검증: 셋 다 있어야 검색 가능
    if not origin or not destination or not date:
        return jsonify({"error": "origin, destination, date 파라미터가 모두 필요합니다."}), 400

    results = []
    errors = []

    # Amadeus 검색 - 실패해도 Kiwi 결과는 보여줄 수 있도록 각각 try/except로 분리
    try:
        results.extend(amadeus_client.search_flights(origin, destination, date))
    except Exception as e:
        errors.append(f"Amadeus 오류: {str(e)}")

    # Kiwi 검색
    try:
        results.extend(kiwi_client.search_flights(origin, destination, date))
    except Exception as e:
        errors.append(f"Kiwi 오류: {str(e)}")

    # 가격 낮은 순으로 정렬 -> 이게 바로 "최저가 분석"의 핵심 로직
    results.sort(key=lambda flight: flight["price"])

    return jsonify({
        "count": len(results),
        "cheapest": results[0] if results else None,
        "results": results,
        "errors": errors,  # 프론트엔드에서 "일부 데이터를 못 불러왔어요" 안내에 사용
    })


@app.route("/api/health", methods=["GET"])
def health():
    """서버가 잘 켜져 있는지 확인하는 용도 (배포 후 상태 체크에 유용)"""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)

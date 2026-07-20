// script.js
// ---------
// 역할: 사용자의 클릭/입력에 반응해서 백엔드(app.py)에 데이터를 요청하고,
//       받아온 결과를 화면에 "탑승권 카드" 형태로 그려주는 부분입니다.

// 백엔드 서버 주소. 배포할 땐 실제 서버 도메인으로 바꿔주세요.
const API_BASE_URL ="https://thefirstmoveofajo.onrender.com"

const form = document.getElementById("search-form");
const statusArea = document.getElementById("status-area");
const resultsArea = document.getElementById("results-area");
const searchBtn = document.getElementById("search-btn");

form.addEventListener("submit", async (event) => {
  // 폼 제출 시 페이지가 새로고침되는 기본 동작을 막습니다.
  event.preventDefault();

  const origin = document.getElementById("origin").value.trim().toUpperCase();
  const destination = document.getElementById("destination").value.trim().toUpperCase();
  const date = document.getElementById("date").value;

  await runSearch(origin, destination, date);
});

async function runSearch(origin, destination, date) {
  setLoading(true);
  resultsArea.innerHTML = "";
  statusArea.innerHTML = "";

  try {
    const url = `${API_BASE_URL}/api/search?origin=${origin}&destination=${destination}&date=${date}`;
    const response = await fetch(url);

    if (!response.ok) {
      const errData = await response.json().catch(() => ({}));
      throw new Error(errData.error || `서버 오류 (${response.status})`);
    }

    const data = await response.json();
    renderResults(data);
  } catch (err) {
    showError(`검색에 실패했습니다: ${err.message}`);
  } finally {
    setLoading(false);
  }
}

function renderResults(data) {
  // 일부 API만 실패했을 경우, 성공한 데이터는 보여주되 경고를 함께 표시
  if (data.errors && data.errors.length > 0) {
    statusArea.innerHTML = `<div class="status-error">${data.errors.join("<br/>")}</div>`;
  }

  if (!data.results || data.results.length === 0) {
    resultsArea.innerHTML = `<div class="empty-state">검색 결과가 없습니다. 공항 코드와 날짜를 확인해보세요.</div>`;
    return;
  }

  const cheapestPrice = data.cheapest ? data.cheapest.price : null;

  resultsArea.innerHTML = data.results
    .map((flight) => ticketCardHtml(flight, flight.price === cheapestPrice))
    .join("");
}

function ticketCardHtml(flight, isCheapest) {
  const departTime = formatTime(flight.depart_time);
  const arriveTime = formatTime(flight.arrive_time);
  const stopsLabel = flight.stops === 0 ? "직항" : `경유 ${flight.stops}회`;

  return `
    <div class="ticket ${isCheapest ? "cheapest" : ""}">
      <div class="ticket-main">
        <span class="ticket-source">${flight.source}</span>
        <div class="ticket-route">
          ${departTime}<span class="arrow">→</span>${arriveTime}
        </div>
        <div class="ticket-meta">
          <span>${flight.airline || "항공사 정보 없음"}</span>
          <span>${stopsLabel}</span>
        </div>
      </div>
      <div class="ticket-stub">
        <div class="ticket-price">${formatPrice(flight.price)}</div>
        ${isCheapest ? '<div class="ticket-badge">최저가</div>' : ""}
      </div>
    </div>
  `;
}

function formatPrice(price) {
  return `₩${Math.round(price).toLocaleString("ko-KR")}`;
}

function formatTime(isoString) {
  if (!isoString) return "--:--";
  const d = new Date(isoString);
  if (isNaN(d.getTime())) return isoString;
  return d.toLocaleTimeString("ko-KR", { hour: "2-digit", minute: "2-digit" });
}

function setLoading(isLoading) {
  searchBtn.disabled = isLoading;
  searchBtn.textContent = isLoading ? "검색 중..." : "최저가 검색";
}

function showError(message) {
  statusArea.innerHTML = `<div class="status-error">${message}</div>`;
}

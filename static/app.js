let allTokens = [];

function formatMoney(value) {
    const num = Number(value || 0);
    if (num >= 1_000_000_000_000) return (num / 1_000_000_000_000).toFixed(2) + "T";
    if (num >= 1_000_000_000) return (num / 1_000_000_000).toFixed(2) + "B";
    if (num >= 1_000_000) return (num / 1_000_000).toFixed(2) + "M";
    if (num >= 1_000) return (num / 1_000).toFixed(2) + "K";
    return num.toFixed(2);
}

function renderTable() {
    const tableBody = document.getElementById("tableBody");
    const searchValue = document.getElementById("searchInput").value.toLowerCase().trim();
    const filterValue = document.getElementById("filterSelect").value;

    let filtered = allTokens.filter(token => {
        const text = `${token.symbol} ${token.name}`.toLowerCase();
        return text.includes(searchValue);
    });

    if (filterValue === "gainers") {
        filtered = filtered.filter(token => Number(token.percent_change_24h) > 0);
    }

    if (filterValue === "losers") {
        filtered = filtered.filter(token => Number(token.percent_change_24h) < 0);
    }

    filtered = filtered.slice(0, 50);

    if (!filtered.length) {
        tableBody.innerHTML = `<tr><td colspan="8" class="empty">没有符合条件的数据</td></tr>`;
        return;
    }

    tableBody.innerHTML = filtered.map((token, index) => {
        const change = Number(token.percent_change_24h || 0);
        const changeClass = change >= 0 ? "green" : "red";

        return `
            <tr>
                <td>${index + 1}</td>
                <td class="symbol">${token.symbol}</td>
                <td>${token.name}</td>
                <td>$${Number(token.price || 0).toFixed(4)}</td>
                <td class="${changeClass}">${change.toFixed(2)}%</td>
                <td>${formatMoney(token.volume_24h)}</td>
                <td>${formatMoney(token.market_cap)}</td>
                <td class="muted">${token.chain}</td>
            </tr>
        `;
    }).join("");
}

async function loadData() {
    const statusEl = document.getElementById("status");
    const countEl = document.getElementById("count");
    const updatedAtEl = document.getElementById("updatedAt");

    statusEl.textContent = "加载中...";

    try {
        const response = await fetch("/api/tokens");
        const data = await response.json();

        if (!data.success) {
            statusEl.textContent = "失败";
            return;
        }

        allTokens = data.tokens || [];
        statusEl.textContent = "正常";
        countEl.textContent = data.count;
        updatedAtEl.textContent = new Date().toLocaleString();
        renderTable();
    } catch (error) {
        statusEl.textContent = "失败";
    }
}

document.getElementById("searchInput").addEventListener("input", renderTable);
document.getElementById("filterSelect").addEventListener("change", renderTable);

loadData();
setInterval(loadData, 30000);

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
import requests

app = FastAPI(title="Trading Skills Web")

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


def safe_float(value, default=0.0):
    try:
        if value == "" or value is None:
            return default
        return float(value)
    except (ValueError, TypeError):
        return default


def fetch_alpha_tokens():
    url = "https://www.binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/cex/alpha/all/token/list"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def fetch_future_tokens():
    url = "https://www.binance.com/fapi/v1/exchangeInfo"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def extract_alpha_tokens(alpha_data):
    if not alpha_data or "data" not in alpha_data:
        return {}

    tokens = {}

    for token in alpha_data["data"]:
        if token.get("offline", False) is True or token.get("offline") == "true":
            continue

        if "symbol" in token:
            tokens[token["symbol"]] = {
                "symbol": token.get("symbol", "N/A"),
                "name": token.get("name", "N/A"),
                "price": safe_float(token.get("price", 0)),
                "percent_change_24h": safe_float(token.get("percentChange24h", 0)),
                "volume_24h": safe_float(token.get("volume24h", 0)),
                "market_cap": safe_float(token.get("marketCap", 0)),
                "chain": token.get("chainName", "N/A"),
                "contract_address": token.get("contractAddress", "N/A"),
            }

    return tokens


def extract_future_symbols(future_data):
    if not future_data or "symbols" not in future_data:
        return set()

    base_assets = set()

    for symbol_info in future_data["symbols"]:
        symbol = symbol_info.get("symbol")
        if not symbol:
            continue

        if symbol_info.get("status") != "TRADING":
            continue

        if symbol.endswith("USDT"):
            base_assets.add(symbol[:-4])

    return base_assets


def get_common_tokens():
    alpha_data = fetch_alpha_tokens()
    future_data = fetch_future_tokens()

    alpha_tokens = extract_alpha_tokens(alpha_data)
    future_symbols = extract_future_symbols(future_data)

    common_symbols = set(alpha_tokens.keys()) & future_symbols

    common_tokens = []
    for symbol in sorted(common_symbols):
        common_tokens.append(alpha_tokens[symbol])

    common_tokens_sorted = sorted(common_tokens, key=lambda x: x["market_cap"])
    return common_tokens_sorted


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request, "index.html")




@app.get("/api/tokens")
def api_tokens():
    try:
        tokens = get_common_tokens()
        return {
            "success": True,
            "count": len(tokens),
            "tokens": tokens,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "tokens": [],
        }

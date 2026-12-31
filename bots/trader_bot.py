import os
import requests

def get_crypto_data(symbol="BTCUSDT", interval="1h", limit=100):
    kc_symbol = symbol.replace("USDT", "-USDT")
    kc_interval = "1hour" if "1h" in interval else "15min"
    
    # 1. KuCoin Public API (Works inside Iran without VPN)
    try:
        url = f"https://api.kucoin.com/api/v1/market/candles?type={kc_interval}&symbol={kc_symbol}"
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            res_json = res.json()
            if res_json.get("code") == "200000":
                raw_candles = res_json.get("data", [])[:limit]
                raw_candles.reverse()
                candles = []
                for c in raw_candles:
                    candles.append({
                        "time": int(c[0]) * 1000,
                        "open": float(c[1]),
                        "high": float(c[3]),
                        "low": float(c[4]),
                        "close": float(c[2]),
                        "volume": float(c[5])
                    })
                if candles:
                    return candles
    except Exception:
        pass

    # 2. Binance Data Vision Mirror
    try:
        url = f"https://data-api.binance.vision/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
        res = requests.get(url, timeout=7)
        if res.status_code == 200:
            data = res.json()
            candles = []
            for c in data:
                candles.append({
                    "time": c[0],
                    "open": float(c[1]),
                    "high": float(c[2]),
                    "low": float(c[3]),
                    "close": float(c[4]),
                    "volume": float(c[5])
                })
            if candles:
                return candles
    except Exception:
        pass

    return "Error: Could not retrieve market data from public endpoints."

def run(user_message: str) -> str:
    symbol = "BTCUSDT"
    interval = "1h"

    candles = get_crypto_data(symbol, interval, limit=100)
    if isinstance(candles, str):
        return candles

    candles_summary = "\n".join([
        f"[{c['time']}, {c['open']}, {c['high']}, {c['low']}, {c['close']}, {c['volume']}]"
        for c in candles[-50:]
    ])

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        return "Error: GROQ_API_KEY environment variable is not set."

    prompt = f"""
You are an elite, disciplined proprietary firm trader strictly executing the 4-Step SMC Mechanical Strategy.
Analyze these 50 candles for {symbol} ({interval}).

Candle Format: [Timestamp, Open, High, Low, Close, Volume]
Candles (oldest to newest):
{candles_summary}

### MECHANICAL 4-STEP CHECKLIST:
1. Liquidity Sweep: Has price swept a key previous High (BSL) or Low (SSL) with a wick?
2. Structure Shift (CHoCH): Following the sweep, did a candle close with a solid body beyond the counter structural point?
3. Imbalance (FVG) / Order Block: Did the impulsive displacement create a clear Fair Value Gap (FVG) or unmitigated Order Block (OB)?
4. Risk-to-Reward: Is there a minimum 1:2.5 or 1:3 R:R setup available toward opposing liquidity?

### OUTPUT FORMAT REQUIREMENTS:
- **Checklist Status**:
  - Liquidity Sweep: [Confirmed / Not Found] (specify price level)
  - CHoCH: [Confirmed / Not Found] (specify break level)
  - POI (FVG/OB): [Identified / Absent] (specify range)
  - Target Liquidity: [Identified / Absent]
- **DECISION**: [ENTRY LONG / ENTRY SHORT / NO ENTRY]
*(Rule: If ANY checklist item fails, you MUST output NO ENTRY)*
- **Trade Setup** (Only if ENTRY):
  - Entry Price:
  - Stop Loss: (Strictly beyond the sweep wick)
  - Take Profit (TP1 & TP2):
  - Risk to Reward (R:R):
- **Technical Breakdown**: 2-3 concise bullet points.
"""

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "qwen/qwen-2.5-32b",
        "messages": [
            {"role": "system", "content": "You are a professional SMC quantitative crypto analyst."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1,
        "max_tokens": 800
    }

    try:
        res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=20)
        res_json = res.json()
        if "error" in res_json:
            return f"Groq API Error: {res_json['error']['message']}"
        return res_json["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Request Error: {e}"



def handle_task(user_message: str) -> str:
    return run(user_message)

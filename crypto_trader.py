import os
import requests
import json

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "qwen/qwen3.8-27b"

def get_crypto_candles(symbol="BTCUSDT", interval="1h", limit=150):
    print(f"Fetching {limit} candles ({interval}) for {symbol}...")
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    res = requests.get(url, timeout=15)
    res.raise_for_status()
    raw = res.json()
    # Format: [Time, Open, High, Low, Close, Volume]
    candles = []
    for c in raw:
        candles.append({
            "open": float(c[1]),
            "high": float(c[2]),
            "low": float(c[3]),
            "close": float(c[4]),
            "volume": float(c[5])
        })
    return candles

def analyze_with_ai(symbol, candles):
    system_prompt = """You are an elite Crypto Prop Trader specializing in Smart Money Concepts (SMC) and Price Action.
Analyze the provided hourly OHLCV data. 
Identify:
1. Market Structure (BOS / CHoCH)
2. Liquidity pools and liquidity grabs / fakeouts
3. Valid Order Blocks (OB) and Imbalances (FVG)
4. Key Support/Resistance levels

Rules:
- Be conservative. If there is no high-probability setup, output Decision: NO ENTRY.
- If there is an entry setup, provide Entry Price, Stop Loss (SL), and Take Profit (TP).

Output format:
- Market Bias: (Bullish / Bearish / Ranging)
- SMC Observations: (Brief bullets on Liquidity, CHoCH/BOS, and Order Blocks)
- Decision: (ENTRY LONG / ENTRY SHORT / NO ENTRY)
- Entry Price: (if any)
- Stop Loss: (if any)
- Take Profit: (if any)
- Technical Justification: (Short explanation in Persian)
"""

    user_prompt = f"Asset: {symbol}\nRecent candle data (chronological):\n{json.dumps(candles[-60:])}\n\nProvide your SMC trade analysis."

    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.2
    }
    
    print("AI Trader is analyzing the market structure...")
    res = requests.post(API_URL, headers=headers, json=payload, timeout=40)
    res.raise_for_status()
    return res.json()["choices"][0]["message"]["content"]

if __name__ == "__main__":
    symbol = "BTCUSDT"
    candles = get_crypto_candles(symbol=symbol, interval="1h", limit=100)
    analysis = analyze_with_ai(symbol, candles)
    print("\n================ AI ANALYSIS RESULT ================")
    print(analysis)
    print("====================================================")

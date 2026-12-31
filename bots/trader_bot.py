import os
import requests

def analyze_market(symbol="BTCUSDT", interval="1h", limit=100):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    try:
        res = requests.get(url, timeout=10)
        data = res.json()
    except Exception as e:
        return f"Error fetching Binance data: {e}"

    candles_summary = []
    for c in data[-30:]:
        candles_summary.append(f"O:{c[1]} H:{c[2]} L:{c[3]} C:{c[4]}")
    candles_text = "\n".join(candles_summary)

    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        return "Error: GROQ_API_KEY environment variable is not set."

    groq_url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {groq_api_key}",
        "Content-Type": "application/json"
    }

    prompt = f"""
You are an expert SMC (Smart Money Concepts) Crypto Trader Bot.
Analyze the following last 30 candles of {symbol} ({interval}):
{candles_text}

Provide:
1. Market Structure (BOS / CHoCH)
2. Liquidity Pools & Grabs
3. Order Blocks (OB) / FVG
4. Verdict: 'ENTRY' (Long/Short with SL/TP) or 'NO ENTRY' with justification.
Keep it concise and practical.
"""

    payload = {
        "model": "qwen/qwen3.8-27b",
        "messages": [
            {"role": "system", "content": "You are a professional SMC crypto trading bot."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2
    }

    try:
        response = requests.post(groq_url, headers=headers, json=payload, timeout=30)
        res_json = response.json()
        if "choices" in res_json:
            return res_json['choices'][0]['message']['content']
        else:
            return f"API Error from Groq: {res_json}"
    except Exception as e:
        return f"Request Exception: {e}"

def handle_task(user_query):
    symbol = "BTCUSDT"
    q = user_query.lower()
    if "eth" in q or "اتریوم" in q:
        symbol = "ETHUSDT"
    elif "sol" in q or "سولانا" in q:
        symbol = "SOLUSDT"

    print(f"🤖 [Trader Bot] در حال دریافت داده‌ها و تحلیل {symbol} به سبک SMC...")
    return analyze_market(symbol=symbol)

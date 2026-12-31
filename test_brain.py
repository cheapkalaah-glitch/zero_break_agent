import os
import requests

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    print("خطا: کلید API پیدا نشد.")
    exit(1)

url = "https://api.groq.com/openai/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "qwen/qwen3.8-27b",
    "messages": [
        {"role": "system", "content": "You are a precise coding assistant."},
        {"role": "user", "content": "سلام! در یک جمله کوتاه بگو که آماده‌ای برای توسعه کد بدون خرابی."}
    ],
    "temperature": 0.2
}

try:
    print("در حال ارسال درخواست به Qwen...")
    res = requests.post(url, headers=headers, json=payload, timeout=20)
    res.raise_for_status()
    data = res.json()
    reply = data["choices"][0]["message"]["content"]
    print("\n✅ پاسخ Qwen دریافت شد:")
    print(reply)
except Exception as e:
    print(f"\n❌ خطا: {e}")
    if 'res' in locals():
        print(res.text)

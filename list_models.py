import os
import requests

api_key = os.getenv("GROQ_API_KEY")
url = "https://api.groq.com/openai/v1/models"
headers = {"Authorization": f"Bearer {api_key}"}

try:
    res = requests.get(url, headers=headers, timeout=15)
    data = res.json()
    print("مدل‌های در دسترس شما:")
    for m in data.get("data", []):
        print(" -", m["id"])
except Exception as e:
    print("خطا:", e)

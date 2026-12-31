import sys
import os
import requests
from bots import trader_bot

# دیکشنری نام‌های مستعار برای هر ربات
BOT_ALIASES = {
    "trader": ["@trader", "trader:", "تریدر:", "تریدر", "trader"],
    "coder": ["@coder", "coder:", "کدر:", "کدنویس:", "برنامه‌نویس:", "coder"],
    "general": ["@bot", "bot:", "دستیار:", "دستیار", "general"]
}

def detect_direct_bot(query):
    """بررسی می‌کند آیا کاربر صراحتاً رباتی را صدا زده است یا خیر"""
    query_clean = query.strip()
    words = query_clean.split()
    if not words:
        return None, query

    first_word = words[0].lower()

    for bot_name, aliases in BOT_ALIASES.items():
        for alias in aliases:
            if first_word == alias.lower():
                # حذف تگ نام ربات از ابتدای پیام و برگرداندن بقیه متن
                clean_query = " ".join(words[1:]).strip()
                return bot_name.upper(), clean_query
            
            # در صورتی که با دونقطه چسبیده باشد مثل @trader:تحلیل
            if query_clean.lower().startswith(alias.lower()):
                clean_query = query_clean[len(alias):].strip()
                return bot_name.upper(), clean_query

    return None, query

def route_with_ai(query):
    """فقط در صورت مشخص نبودن اسم ربات، هوش مصنوعی تصمیم می‌گیرد"""
    groq_api_key = os.getenv("GROQ_API_KEY")
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {groq_api_key}",
        "Content-Type": "application/json"
    }

    router_prompt = f"""
Categorize the following user request into ONE category:
- 'TRADER' (crypto, trading, market, bitcoin, smc, charts)
- 'CODER' (code, programming, debugging, scripts)
- 'GENERAL' (other questions)

Request: "{query}"
Respond ONLY with one word: TRADER, CODER, or GENERAL.
"""
    payload = {
        "model": "qwen/qwen3.8-27b",
        "messages": [{"role": "user", "content": router_prompt}],
        "temperature": 0.0
    }

    try:
        res = requests.post(url, headers=headers, json=payload, timeout=10)
        return res.json()['choices'][0]['message']['content'].strip().upper()
    except Exception:
        return "GENERAL"

def dispatch(user_input):
    # ۱. ابتدا بررسی نام مستقیم
    target_bot, clean_message = detect_direct_bot(user_input)

    if target_bot:
        print(f"🎯 [Direct Routing] مستقیماً ارسال شد به: {target_bot}")
    else:
        print("🧠 [AI Routing] نام ربات ذکر نشده؛ در حال تشخیص خودکار...")
        target_bot = route_with_ai(user_input)
        print(f"📌 [AI Decision] انتخاب روتر: {target_bot}")

    # ۲. ارسال پیام به ربات مربوطه
    if "TRADER" in target_bot:
        result = trader_bot.handle_task(clean_message)
        print("\n" + "="*20 + " TRADER RESPONSE " + "="*20)
        print(result)
    elif "CODER" in target_bot:
        print("🛠️ [Coder Bot] این ربات آماده اضافه شدن است.")
    else:
        print(f"💬 [General Bot] پاسخ عمومی به: {clean_message}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("راهنما:")
        print("  python main.py '@trader وضعیت اتریوم چطوره؟'")
        print("  python main.py 'تریدر: بیت‌کوین رو تحلیل کن'")
        print("  python main.py '@coder تابع فیبوناچی بنویس'")
    else:
        user_input = " ".join(sys.argv[1:])
        dispatch(user_input)

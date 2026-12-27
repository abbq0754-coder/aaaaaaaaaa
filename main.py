import os
import requests
import hashlib
import time

BOT_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
URL = os.environ.get("TARGET_URL", "https://ieltsregistration.britishcouncil.org/")

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    requests.post(url, data=payload)

def check_once():
    print("جاري التحقق من الصفحة...")
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(URL, headers=headers, timeout=20)
        current_hash = hashlib.md5(res.text.encode("utf-8")).hexdigest()
    except Exception as e:
        print(f"خطأ أثناء جلب الصفحة: {e}")
        return

    old_hash = ""
    if os.path.exists("last_hash.txt"):
        with open("last_hash.txt", "r") as f:
            old_hash = f.read().strip()

    if current_hash != old_hash:
        send_telegram_message(
            "🚨 <b>تنبيه!</b>\nحدث تغيير في صفحة مواعيد IELTS في الجزائر! تحقق من الموقع الآن:\n" + URL
        )
        with open("last_hash.txt", "w") as f:
            f.write(current_hash)
    else:
        print("لا توجد تغييرات جديدة.")

def main():
    # يفحص الموقع 5 مرات متتالية، بين كل فحص وآخر 60 ثانية (دقيقة واحدة)
    for i in range(5):
        print(f"--- الفحص رقم {i+1} ---")
        check_once()
        if i < 4:
            time.sleep(60)

if __name__ == "__main__":
    main()

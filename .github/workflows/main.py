import os
import requests
import hashlib

# قراءة بيانات تيليغرام من أسرار GitHub (Secrets)
BOT_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

# رابط الصفحة التي يراقبها البوت (تأكد من إبقاء رابطك الأصلي هنا إن لم يكن في الـ Secrets)
URL = os.environ.get("TARGET_URL", "https://ieltsregistration.britishcouncil.org/")

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    response = requests.post(url, data=payload)
    print(f"Telegram response status: {response.status_code}")
    print(f"Telegram response body: {response.text}")

def main():
    print("جاري التحقق من الصفحة...")
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(URL, headers=headers, timeout=20)
        current_hash = hashlib.md5(res.text.encode("utf-8")).hexdigest()
    except Exception as e:
        print(f"خطأ أثناء جلب الصفحة: {e}")
        current_hash = "error_hash"

    old_hash = ""
    if os.path.exists("last_hash.txt"):
        with open("last_hash.txt", "r") as f:
            old_hash = f.read().strip()

    # ==========================================================
    # وضع الاختبار: تم تغيير الشرط إلى if True ليرسل لك رسالة فوراً
    # ==========================================================
    if True:
        send_telegram_message(
            "✅ <b>تجربة ناجحة!</b>\nالبوت متصل بتيليغرام ويعمل بشكل ممتاز لمراقبة مواعيد IELTS في الجزائر."
        )
        with open("last_hash.txt", "w") as f:
            f.write(current_hash)
    else:
        print("لا توجد تغييرات جديدة.")

if __name__ == "__main__":
    main()

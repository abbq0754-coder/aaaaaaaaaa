import os
import re
import time
import requests

BOT_TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
URL = os.environ.get("TARGET_URL", "https://ieltsregistration.britishcouncil.org/")

# عبارات عدم توفر المواعيد
NO_DATES_PHRASES = [
    "لم يتم العثور على مواعيد للامتحان",
    "لا توجد مواعيد متاحة للامتحان",
    "no test dates found",
    "no test dates available",
    "no dates available",
]

# أنماط لاستخراج التواريخ فقط من النص (لتجاهل أي أكواد متغيرة في الصفحة)
DATE_PATTERNS = [
    r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+202\d\b",
    r"\b202\d-\d{2}-\d{2}\b",
    r"\b\d{2}/\d{2}/202\d\b",
]

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    requests.post(url, data=payload)

def extract_dates(text):
    found = set()
    for pattern in DATE_PATTERNS:
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        for m in matches:
            found.add(m.strip())
    return sorted(found)

def load_last_dates():
    if os.path.exists("last_dates.txt"):
        with open("last_dates.txt", "r", encoding="utf-8") as f:
            return set(line.strip() for line in f if line.strip())
    return set()

def save_dates(dates):
    with open("last_dates.txt", "w", encoding="utf-8") as f:
        for d in dates:
            f.write(d + "\n")

def check_once():
    print("جاري التحقق من المواعيد...")
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "ar,en-US;q=0.9,en;q=0.8"
        }
        res = requests.get(URL, headers=headers, timeout=20)
        page_text = res.text

        if res.status_code != 200 or len(page_text) < 500:
            print(f"لم تُحمّل الصفحة بشكل طبيعي (status={res.status_code})")
            return

        # 1. التحقق من وجود عبارة "لا توجد مواعيد"
        found_no_dates = any(phrase in page_text.lower() for phrase in NO_DATES_PHRASES)
        if found_no_dates:
            print("لا توجد مواعيد متاحة حالياً.")
            save_dates([])
            return

        # 2. استخراج التواريخ الموجودة حالياً
        current_dates = set(extract_dates(page_text))
        old_dates = load_last_dates()

        # مقارنة التواريخ الجديدة بالقديمة
        new_dates = current_dates - old_dates

        if new_dates:
            dates_list = "\n".join(f"• {d}" for d in sorted(new_dates))
            send_telegram_message(
                f"🚨 <b>تم إضافة مواعيد IELTS جديدة!</b>\n\n"
                f"<b>المواعيد الجديدة:</b>\n{dates_list}\n\n"
                f"🔗 احجز الآن قبل امتلائها:\n{URL}"
            )
            print(f"تم إرسال تنبيه بمواعيد جديدة: {sorted(new_dates)}")
            save_dates(current_dates)
        elif not current_dates and not old_dates:
            # اختفت رسالة "لا توجد مواعيد" لكن لم يُلتقط نمط تاريخ واضح
            send_telegram_message(
                f"⚠️ <b>تغيير في صفحة IELTS!</b>\n"
                f"اختفت عبارة 'لا توجد مواعيد'، تحقق من الموقع الآن:\n{URL}"
            )
            print("تم إرسال تنبيه عام باختفاء رسالة عدم التوفر.")
        else:
            print(f"لا توجد مواعيد جديدة. المواعيد الحالية: {sorted(current_dates)}")

    except Exception as e:
        print(f"خطأ أثناء جلب الصفحة: {e}")

def main():
    for i in range(5):
        print(f"--- الفحص رقم {i+1} ---")
        check_once()
        if i < 4:
            time.sleep(60)

if __name__ == "__main__":
    main()

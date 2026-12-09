import urllib.request
import json
import time
import ssl

# ۱. تنظیمات اولیه
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
API_URL = f"https://tapi.bale.ai/bot{BOT_TOKEN}"
CTX = ssl._create_unverified_context()
last_id = 0
users = {}

# ۲. ابزار ارسال پیام
def send(chat_id, text, kb_type=None):
    payload = {"chat_id": chat_id, "text": text}
    if kb_type == "main":
        payload["reply_markup"] = {"keyboard": [[{"text": "🖼️ عکس"}, {"text": "🎬 ویدیو"}], [{"text": "🎵 موسیقی"}, {"text": "📝 متن"}]], "resize_keyboard": True}
    elif kb_type == "cancel":
        payload["reply_markup"] = {"keyboard": [[{"text": "❌ لغو"}]], "resize_keyboard": True}
    elif kb_type == "remove":
        payload["reply_markup"] = {"remove_keyboard": True}
        
    req = urllib.request.Request(f"{API_URL}/sendMessage", data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
    try: urllib.request.urlopen(req, context=CTX)
    except Exception as e: print(f"Error: {e}")

# ۳. منطق اصلی پردازش پیام‌ها
def process_message(chat_id, text):
    if text in ["/start", "/help", "❌ لغو"]:
        users[chat_id] = {"step": "type"}
        return send(chat_id, "🌟 سلام! چه چیزی می‌خوای تولید کنی؟", "main")

    user = users.get(chat_id, {"step": "none"})

    if user["step"] == "type":
        if text in ["🖼️ عکس", "🎬 ویدیو", "🎵 موسیقی", "📝 متن"]:
            user.update({"type": text, "step": "subject"})
            send(chat_id, "موضوع چیه؟ (مثلاً: شهر سایبرپانک)", "cancel")
        else:
            send(chat_id, "لطفاً از دکمه‌ها استفاده کن.", "main")
            
    elif user["step"] == "subject":
        user.update({"subject": text, "step": "style"})
        send(chat_id, "چه سبکی داشته باشه؟ (مثلاً: سینمایی)", "cancel")
        
    elif user["step"] == "style":
        user.update({"style": text, "step": "none"})
        t, s, st = user["type"], user["subject"], text
        prompt = f"A {st} image of {s}" if "عکس" in t else f"Cinematic video of {s}, {st}" if "ویدیو" in t else f"A {st} track about {s}" if "موسیقی" in t else f"A {st} story about {s}"
        send(chat_id, f"✅ پرامپت شما:\n\n{prompt}\n\nبرای شروع مجدد /start را بزنید.", "remove")

# ۴. حلقه اصلی ربات
print("🚀 Bot is running...")
while True:
    try:
        req = urllib.request.Request(f"{API_URL}/getUpdates?offset={last_id + 1}")
        with urllib.request.urlopen(req, context=CTX, timeout=10) as res:
            for upd in json.loads(res.read().decode()).get("result", []):
                last_id = upd["update_id"]
                msg = upd.get("message", {})
                if msg.get("text") and msg.get("chat", {}).get("id"):
                    print(f"📩 {msg['text']}")
                    process_message(msg["chat"]["id"], msg["text"].strip())
        time.sleep(1)
    except Exception:
        time.sleep(2) # اگر اینترنت قطع شد، ۲ ثانیه صبر میکنه و دوباره وصل میشه
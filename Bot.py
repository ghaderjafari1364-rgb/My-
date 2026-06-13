import requests
import time

BOT_TOKEN = "توکن_جدید_اینجا"
ADMIN_ID = 6645861151

BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"
last_update_id = 0

session = requests.Session()

waiting_for_message = {}

main_keyboard = {
    "keyboard": [
        [{"text": "📨 ارسال پیام"}],
        [{"text": "ℹ️ راهنما"}, {"text": "👤 درباره ما"}]
    ],
    "resize_keyboard": True
}

admin_keyboard = {
    "keyboard": [
        [{"text": "📊 آمار ربات"}],
        [{"text": "📢 پیام همگانی"}],
        [{"text": "📋 لیست کاربران"}]
    ],
    "resize_keyboard": True
}

users = set()
broadcast_mode = False

def send_message(chat_id, text, keyboard=None):
    payload = {
        "chat_id": chat_id,
        "text": text
    }

    if keyboard:
        payload["reply_markup"] = keyboard

    try:
        session.post(
            f"{BASE_URL}/sendMessage",
            json=payload,
            timeout=15
        )
    except Exception as e:
        print("Send Error:", e)

def forward_message(chat_id, from_chat_id, message_id):
    try:
        session.post(
            f"{BASE_URL}/forwardMessage",
            json={
                "chat_id": chat_id,
                "from_chat_id": from_chat_id,
                "message_id": message_id
            },
            timeout=15
        )
    except Exception as e:
        print("Forward Error:", e)

def get_updates():
    global last_update_id
    global broadcast_mode

    try:
        response = session.get(
            f"{BASE_URL}/getUpdates",
            params={
                "offset": last_update_id + 1,
                "timeout": 30
            },
            timeout=35
        )

        data = response.json()

        for update in data.get("result", []):

            last_update_id = update["update_id"]

            if "message" not in update:
                continue

            msg = update["message"]

            chat_id = msg["chat"]["id"]
            text = msg.get("text", "")
            sender_id = msg.get("from", {}).get("id")

            users.add(chat_id)

            # استارت
            if text == "/start":

                if sender_id == ADMIN_ID:
                    send_message(
                        chat_id,
                        "👑 پنل مدیریت فعال شد",
                        admin_keyboard
                    )
                else:
                    send_message(
                        chat_id,
                        "👋 به ربات خوش آمدید",
                        main_keyboard
                    )

                continue

            # پنل ادمین
            if sender_id == ADMIN_ID:

                if text == "📊 آمار ربات":

                    send_message(
                        chat_id,
                        f"👥 تعداد کاربران:\n{len(users)}"
                    )
                    continue

                if text == "📋 لیست کاربران":

                    user_text = "\n".join([str(x) for x in users])

                    send_message(
                        chat_id,
                        f"📋 کاربران:\n\n{user_text}"
                    )
                    continue

                if text == "📢 پیام همگانی":

                    broadcast_mode = True

                    send_message(
                        chat_id,
                        "✍️ پیام همگانی را ارسال کنید."
                    )
                    continue

                # ارسال همگانی
                if broadcast_mode:

                    for user_id in users:

                        if user_id != ADMIN_ID:

                            send_message(
                                user_id,
                                f"📢 پیام مدیریت:\n\n{text}",
                                main_keyboard
                            )

                    send_message(
                        chat_id,
                        "✅ پیام همگانی ارسال شد."
                    )

                    broadcast_mode = False
                    continue

            # راهنما
            if text == "ℹ️ راهنما":

                send_message(
                    chat_id,
                    "از دکمه ارسال پیام استفاده کنید."
                )
                continue

            # درباره ما
            if text == "👤 درباره ما":

                send_message(
                    chat_id,
                    "🤖 ربات پشتیبانی حرفه‌ای"
                )
                continue

            # ارسال پیام
            if text == "📨 ارسال پیام":

                waiting_for_message[chat_id] = True

                send_message(
                    chat_id,
                    "✍️ پیام خود را ارسال کنید."
                )
                continue

            # ارسال به ادمین
            if sender_id != ADMIN_ID and waiting_for_message.get(chat_id):

                forward_message(
                    ADMIN_ID,
                    chat_id,
                    msg["message_id"]
                )

                user = msg["from"]

                send_message(
                    ADMIN_ID,
                    f"👤 {user.get('first_name')}\n"
                    f"🆔 {user.get('id')}\n\n"
                    f"/reply {user.get('id')} سلام"
                )

                send_message(
                    chat_id,
                    "✅ پیام شما ارسال شد.",
                    main_keyboard
                )

                waiting_for_message[chat_id] = False
                continue

            # پاسخ ادمین
            if (
                sender_id == ADMIN_ID
                and text.startswith("/reply")
            ):

                parts = text.split(maxsplit=2)

                if len(parts) >= 3:

                    target = parts[1]
                    reply = parts[2]

                    send_message(
                        target,
                        f"📨 پاسخ مدیریت:\n{reply}",
                        main_keyboard
                    )

                    send_message(
                        chat_id,
                        "✅ پاسخ ارسال شد."
                    )

    except Exception as e:
        print("Main Error:", e)

print("🚀 Admin Panel Bot Online")

while True:
    get_updates()
    time.sleep(1)

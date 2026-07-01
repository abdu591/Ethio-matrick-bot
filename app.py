import requests
import time
import json
import os
from flask import Flask
import threading

app = Flask(__name__)

BOT_TOKEN = "8842264336:AAHIRC4efdNbgp27IPyLf4MpMq_S6xajyfc"
CHANNEL_ID = "@ethio_matrick"
CHANNEL_LINK = "https://t.me/ethio_matrick"

WORKSHEETS = {
    "biology": {
        "name": "🧬 Biology Materials",
        "files": [
            {"name": "📄 Cell Biology PDF", "link": "https://t.me/ethio_matrick/1"},
            {"name": "📄 Genetics Notes PDF", "link": "https://t.me/ethio_matrick/2"}
        ]
    },
    "chemistry": {
        "name": "🧪 Chemistry Materials",
        "files": [
            {"name": "📄 Atomic Structure PDF", "link": "https://t.me/ethio_matrick/3"},
            {"name": "📄 Chemical Reactions PDF", "link": "https://t.me/ethio_matrick/4"}
        ]
    }
}

def check_member(user_id):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getChatMember"
    params = {"chat_id": CHANNEL_ID, "user_id": user_id}
    try:
        response = requests.get(url, params=params).json()
        if response.get("ok"):
            status = response["result"].get("status")
            return status in ["member", "administrator", "creator"]
    except:
        return False
    return False

def send_message(chat_id, text, keyboard=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    if keyboard:
        data["reply_markup"] = json.dumps(keyboard)
    try:
        requests.post(url, data=data)
    except:
        pass

def send_worksheet(chat_id, subject):
    if subject in WORKSHEETS:
        worksheet = WORKSHEETS[subject]
        text = f"📚 *{worksheet['name']}*\n\n"
        for i, file in enumerate(worksheet['files'], 1):
            text += f"{i}. [{file['name']}]({file['link']})\n"
        keyboard = {
            "inline_keyboard": [
                [{"text": "🔙 Back to Menu", "callback_data": "menu"}]
            ]
        }
        send_message(chat_id, text, keyboard)
    else:
        send_message(chat_id, "❌ Subject not found.")

def send_quiz_bio(chat_id):
    questions = [
        {
            "question": "What type of enzyme inhibitor binds to the active site?",
            "options": ["Competitive", "Non-competitive", "Allosteric", "Uncompetitive"],
            "correct": 0,
            "explanation": "Competitive inhibitors bind directly to the active site."
        }
    ]
    for q in questions:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPoll"
        data = {
            "chat_id": chat_id,
            "question": q["question"],
            "options": json.dumps(q["options"]),
            "type": "quiz",
            "correct_option_id": q["correct"],
            "explanation": q["explanation"],
            "is_anonymous": True
        }
        try:
            requests.post(url, data=data)
        except:
            pass

def run_bot():
    last_update_id = 0
    while True:
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
            params = {"offset": last_update_id + 1, "timeout": 30}
            response = requests.get(url, params=params).json()
            
            if response.get("ok"):
                for update in response["result"]:
                    last_update_id = update["update_id"]
                    
                    if "message" in update:
                        msg = update["message"]
                        chat_id = msg["chat"]["id"]
                        user_id = msg["from"]["id"]
                        text = msg.get("text", "").lower()
                        
                        is_member = check_member(user_id)
                        
                        if text == "/start":
                            if is_member:
                                keyboard = {
                                    "inline_keyboard": [
                                        [{"text": "📚 Access PDFs", "callback_data": "worksheets"}],
                                        [{"text": "📝 Practice Quiz", "callback_data": "quiz"}],
                                        [{"text": "📢 Visit Channel", "url": CHANNEL_LINK}]
                                    ]
                                }
                                send_message(chat_id, "✅ Welcome to Ethio Matric Bot!", keyboard)
                            else:
                                keyboard = {
                                    "inline_keyboard": [[{"text": "🔗 Join Channel", "url": CHANNEL_LINK}]]
                                }
                                send_message(chat_id, "❌ Please join @ethio_matrick first!", keyboard)
                        
                        elif text == "/help":
                            send_message(chat_id, "Commands:\n/start - Menu\n/help - Help\n/pdf - PDFs\n/quiz - Quiz")
                        
                        elif text in ["/pdf", "/worksheets"]:
                            keyboard = {
                                "inline_keyboard": [
                                    [{"text": "🧬 Biology", "callback_data": "worksheet_biology"}],
                                    [{"text": "🧪 Chemistry", "callback_data": "worksheet_chemistry"}]
                                ]
                            }
                            send_message(chat_id, "📚 Select a subject:", keyboard)
                        
                        elif text in ["/biology", "/chemistry"]:
                            subject = text.replace("/", "")
                            send_worksheet(chat_id, subject)
                        
                        elif text == "/quiz":
                            send_quiz_bio(chat_id)
                    
                    elif "callback_query" in update:
                        callback = update["callback_query"]
                        chat_id = callback["message"]["chat"]["id"]
                        data = callback["data"]
                        
                        if data == "worksheets":
                            keyboard = {
                                "inline_keyboard": [
                                    [{"text": "🧬 Biology", "callback_data": "worksheet_biology"}],
                                    [{"text": "🧪 Chemistry", "callback_data": "worksheet_chemistry"}]
                                ]
                            }
                            send_message(chat_id, "📚 Select a subject:", keyboard)
                        
                        elif data.startswith("worksheet_"):
                            subject = data.replace("worksheet_", "")
                            send_worksheet(chat_id, subject)
                        
                        elif data == "quiz":
                            send_quiz_bio(chat_id)
                        
                        elif data == "menu":
                            keyboard = {
                                "inline_keyboard": [
                                    [{"text": "📚 Access PDFs", "callback_data": "worksheets"}],
                                    [{"text": "📝 Practice Quiz", "callback_data": "quiz"}]
                                ]
                            }
                            send_message(chat_id, "📚 Main Menu:", keyboard)
            
            time.sleep(1)
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)

@app.route('/')
def home():
    return "Bot is running!"

@app.route('/health')
def health():
    return "OK", 200

if __name__ == '__main__':
    print("🤖 Starting bot...")
    bot_thread = threading.Thread(target=run_bot)
    bot_thread.daemon = True
    bot_thread.start()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
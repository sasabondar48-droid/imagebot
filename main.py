from flask import Flask, request
import requests
import os
import threading

app = Flask(__name__)
TOKEN = os.environ.get("TELEGRAM_TOKEN")

@app.route('/', methods=['GET', 'POST'])
def webhook():
    if request.method == 'POST':
        update = request.get_json()
        if update and "message" in update:
            threading.Thread(target=handle_message, args=(update["message"],)).start()
    return "OK", 200

def handle_message(message):
    chat_id = message["chat"]["id"]
    text = message.get("text", "")

    if text.startswith("/start"):
        send_message(chat_id, "Бот работает! Напиши описание картинки.")
    else:
        send_message(chat_id, "Генерирую...")
        generate_and_send(chat_id, text)

def send_message(chat_id, text):
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"chat_id": chat_id, "text": text})

def generate_and_send(chat_id, prompt):
    try:
        r = requests.post("https://image-generation.perchance.org/api", json={"prompt": prompt, "width": 1024, "height": 1024}, timeout=60)
        if r.status_code == 200:
            url = r.json().get("image_url") or r.json().get("url")
            if url:
                requests.post(f"https://api.telegram.org/bot{TOKEN}/sendPhoto", json={"chat_id": chat_id, "photo": url})
                return
    except:
        pass
    send_message(chat_id, "Не получилось. Попробуй позже.")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

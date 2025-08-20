import requests
import time
import random
import ast
import string
from datetime import datetime

# --- OpenRouter AI sozlamalari ---
OPENROUTER_API_KEY = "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"
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = "mistralai/mistral-7b-instruct"  # bepul model

# --- Telegram bot ---
TOKEN = '8388126323:AAH3ILPE_iIqupDVfXCBNd2JOpWYL3eoEx0'
URL = f'https://api.telegram.org/bot{TOKEN}/'

ADMINS = {6987313495, 42757, 554103742,909437832}
ADMIN_CONTACT = (
    "@my_mailk | +998 93 116 78 90\n"
    "@SANJAR_HM | +998 93 385 70 07\n"
    "@BMIMI_5 | +998 99 790 15 63\n"
    "@lazypr0grammer | +998 "
)

users = set()
banned_users = set()
users_info = {}
users_lang = {}  # {chat_id: "uz"/"ru"/"en"}  # foydalanuvchi tili

# --- Til matnlari ---
LANG_TEXTS = {
    "uz": {
        "start": "👋 Salom! Mafix botiga xush kelibsiz!\n\n🛠 Yordam: /help\nℹ️ /about",
        "help": "🤖 Mafix Bot Yordam\n\n"
                "/start — Botni ishga tushirish\n"
                "/help — Yordam oynasini ko‘rsatish\n"
                "/about — Bot haqida ma’lumot\n"
                "/reset — Yangi suhbatni boshlash\n\n"
                "/myid — Sizning ID raqamingiz\n"
                "/myusername — Sizning Telegram username’ingiz\n"
                "/contact — Admin bilan bog‘lanish ma’lumotlari\n"
                "/feedback <xabar> — Fikr yoki taklif yuborish\n\n"
                "/time — Hozirgi vaqtni ko‘rsatish\n"
                "/date — Hozirgi sanani ko‘rsatish\n"
                "/random <n> — 1 dan n gacha tasodifiy son\n"
                "/calc <ifoda> — Hisoblash (masalan: 2+3*4)\n"
                "/quote — Tasodifiy iqtibos chiqarish\n\n"
                "— Qiziqarli:\n"
                "/joke — Tasodifiy hazil\n"
                "/fact — Qiziqarli fakt\n"
                "/rps — Tosh-Qog‘oz-Qaychi\n"
                "/reverse <matn> — Matnni teskari chiqarish\n"
                "/password [uzunlik] — Tasodifiy parol (4–32)\n"
                "/dice — Kubik tashlash\n"
                "/ask <savol> — AI bilan suhbat\n\n"
                "🌐 Tilni o‘zgartirish: /lang uz | ru | en",
        "about": "ℹ️ Mafix — savollarga tez va tushunarli javob beruvchi AI bot.",
        "lang_changed": "✅ Til o‘zgartirildi: O‘zbekcha 🇺🇿",
        "unknown_lang": "❌ Noto‘g‘ri til. Faqat: uz, ru yoki en"
    },
    "ru": {
        "start": "👋 Привет! Добро пожаловать в Mafix бот!\n\n🛠 Помощь: /help\nℹ️ /about",
        "help": "🤖 Помощь Mafix Бот\n\n"
                "/start — Запустить бота\n"
                "/help — Показать окно помощи\n"
                "/about — Информация о боте\n"
                "/reset — Начать новый диалог\n\n"
                "/myid — Ваш ID\n"
                "/myusername — Ваш username\n"
                "/contact — Контакты админов\n"
                "/feedback <текст> — Отправить отзыв\n\n"
                "/time — Текущее время\n"
                "/date — Сегодняшняя дата\n"
                "/random <n> — Случайное число 1..n\n"
                "/calc <выражение> — Калькулятор (например: 2+3*4)\n"
                "/quote — Случайная цитата\n\n"
                "— Интересное:\n"
                "/joke — Случайная шутка\n"
                "/fact — Интересный факт\n"
                "/rps — Камень-Ножницы-Бумага\n"
                "/reverse <текст> — Обратный текст\n"
                "/password [длина] — Случайный пароль (4–32)\n"
                "/dice — Кость (кубик)\n"
                "/ask <вопрос> — Общение с AI\n\n"
                "🌐 Сменить язык: /lang uz | ru | en",
        "about": "ℹ️ Mafix — бот для быстрых и понятных ответов с помощью AI.",
        "lang_changed": "✅ Язык изменен: Русский 🇷🇺",
        "unknown_lang": "❌ Неверный язык. Только: uz, ru или en"
    },
    "en": {
        "start": "👋 Hello! Welcome to Mafix Bot!\n\n🛠 Help: /help\nℹ️ /about",
        "help": "🤖 Mafix Bot Help\n\n"
                "/start — Start the bot\n"
                "/help — Show help menu\n"
                "/about — About the bot\n"
                "/reset — Start a new conversation\n\n"
                "/myid — Your ID\n"
                "/myusername — Your Telegram username\n"
                "/contact — Contact admins\n"
                "/feedback <text> — Send feedback\n\n"
                "/time — Show current time\n"
                "/date — Show current date\n"
                "/random <n> — Random number from 1 to n\n"
                "/calc <expr> — Calculator (e.g. 2+3*4)\n"
                "/quote — Random quote\n\n"
                "— Fun:\n"
                "/joke — Random joke\n"
                "/fact — Interesting fact\n"
                "/rps — Rock-Paper-Scissors\n"
                "/reverse <text> — Reverse text\n"
                "/password [length] — Random password (4–32)\n"
                "/dice — Dice roll\n"
                "/ask <question> — Chat with AI\n\n"
                "🌐 Change language: /lang uz | ru | en",
        "about": "ℹ️ Mafix — AI bot that gives quick and clear answers.",
        "lang_changed": "✅ Language changed: English 🇬🇧",
        "unknown_lang": "❌ Invalid language. Only: uz, ru or en"
    }
}

# --- AI so'rov ---
def ask_ai(question: str) -> str:
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {"model": OPENROUTER_MODEL,"messages":[{"role":"user","content":question}]}
    try:
        res = requests.post(OPENROUTER_API_URL, json=payload, headers=headers, timeout=15)
        data = res.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"❌ AI javob bera olmadi: {e}"

# --- Asosiy funksiya ---
def get_lang(chat_id):
    return users_lang.get(chat_id, "uz")

def main():
    print("🚀 Bot ishga tushdi!")
    offset = None
    while True:
        updates = requests.get(URL + 'getUpdates', params={'timeout':100,'offset':offset}).json()
        if 'result' in updates:
            for update in updates['result']:
                if 'message' in update:
                    msg = update['message']
                    chat_id = msg['chat']['id']
                    text = msg.get('text','')
                    lang = get_lang(chat_id)

                    # --- /lang komanda ---
                    if text.startswith('/lang'):
                        arg = text.replace('/lang','',1).strip().lower()
                        if arg in ["uz","ru","en"]:
                            users_lang[chat_id] = arg
                            reply = LANG_TEXTS[arg]["lang_changed"]
                        else:
                            reply = LANG_TEXTS[lang]["unknown_lang"]
                        requests.post(URL+'sendMessage',params={'chat_id':chat_id,'text':reply})
                        offset = update['update_id']+1
                        continue

                    if text == '/start':
                        reply = LANG_TEXTS[lang]["start"]
                    elif text == '/help':
                        reply = LANG_TEXTS[lang]["help"]
                    elif text == '/about':
                        reply = LANG_TEXTS[lang]["about"]
                    
                    else:
                        reply = ask_ai(text)

                    requests.post(URL+'sendMessage',params={'chat_id':chat_id,'text':reply})
                    offset = update['update_id']+1
        time.sleep(1)

if __name__ == '__main__':
    main()

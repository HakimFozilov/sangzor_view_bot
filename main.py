import time
import random
import logging
import os
import requests
import feedparser
import telebot
from contextlib import suppress

# 🔹 Sozlamalar (Koyeb Environment Variables orqali olinadi)
# Agar Koyeb-da o'zgaruvchi topilmasa, bot ishlamay qolmasligi uchun bo'sh matn beriladi
TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
RSS_URL = "https://sangzor.uz/rss.xml"

# Loggingni sozlash (xatolarni terminalda ko'rish uchun)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Botni tekshirib ishga tushirish
if not TOKEN or not CHAT_ID:
    logging.error("❌ XATO: BOT_TOKEN yoki CHAT_ID topilmadi! Koyeb sozlamalarini tekshiring.")
    exit(1)

bot = telebot.TeleBot(TOKEN)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
]

def get_articles():
    try:
        feed = feedparser.parse(RSS_URL)
        links = [entry.link for entry in feed.entries]
        if links:
            return links
        logging.warning("⚠️ RSS-dan maqolalar topilmadi.")
        return []
    except Exception as e:
        logging.error(f"❌ RSS xatosi: {e}")
        return []

def visit(url):
    headers = {
        "User-Agent": random.choice(USER_AGENTS),
        "Referer": "https://yandex.uz/",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive"
    }
    try:
        # stream=True butun sahifani RAM-ga yuklamaslik uchun kerak
        with requests.get(url, headers=headers, timeout=15, stream=True) as r:
            logging.info(f"✅ Tashrif: {url} | Status: {r.status_code}")
            return r.status_code == 200
    except Exception as e:
        logging.error(f"❌ Tashrifda xatolik: {url} -> {e}")
        return False

if __name__ == "__main__":
    # Bot ishga tushganini bildirish
    with suppress(Exception):
        bot.send_message(CHAT_ID, "🚀 Bot Koyeb platformasida muvaffaqiyatli ishga tushdi!")

    counter = 0
    while True:
        try:
            links = get_articles()
            if not links:
                logging.info("♻️ Maqolalar yo'q, 5 daqiqa kutilmoqda...")
                time.sleep(300)
                continue
                
            # Bir siklda 5 tadan 15 tagacha tasodifiy maqolani ochish
            batch_size = random.randint(5, 15)
            logging.info(f"📦 Yangi sikl boshlandi. {batch_size} ta maqola ochiladi.")

            for _ in range(batch_size):
                link = random.choice(links)
                if visit(link):
                    counter += 1
                
                # Sayt adminlari shubhalanmasligi uchun tanaffus
                time.sleep(random.randint(15, 45))
            
            # Har 100 ta ko'rishdan keyin hisobot yuborish
            if counter >= 100:
                with suppress(Exception):
                    bot.send_message(CHAT_ID, f"📊 Hisobot: {counter} ta sahifa muvaffaqiyatli ochildi.")
                counter = 0
            
            # Keyingi katta siklgacha uzoqroq dam olish (10-20 daqiqa)
            wait_time = random.randint(600, 1200)
            logging.info(f"😴 Sikl tugadi. {wait_time//60} daqiqa dam olinadi.")
            time.sleep(wait_time)

        except Exception as e:
            logging.error(f"🆘 Global xatolik: {e}")
            time.sleep(60)
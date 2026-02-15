import time
import random
import logging
import os
import requests
import feedparser
import telebot
import pytz
from datetime import datetime
from bs4 import BeautifulSoup
from contextlib import suppress

# 🔹 Sozlamalar
TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
RSS_URL = "https://sangzor.uz/rss.xml"
TIMEZONE = pytz.timezone('Asia/Tashkent')

bot = telebot.TeleBot(TOKEN)
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")

# Maqola nomlarini va sonini saqlash uchun
daily_stats = {}
report_sent = False # Bir kunda bir marta hisobot yuborish uchun

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) Chrome/121.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (Linux; Android 11; Pixel 5) Chrome/121.0.0.0 Mobile Safari/537.36"
]

def get_article_title(url):
    try:
        r = requests.get(url, timeout=10)
        soup = BeautifulSoup(r.text, 'html.parser')
        title = soup.find('h1') or soup.find('title')
        return title.text.strip()[:60] if title else url
    except:
        return url

def get_proxies():
    try:
        res = requests.get("https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=5000", timeout=10)
        return res.text.splitlines() if res.status_code == 200 else []
    except:
        return []

def visit(url, proxies):
    proxy = random.choice(proxies) if proxies else None
    proxy_dict = {"http": f"http://{proxy}", "https": f"http://{proxy}"} if proxy else None
    headers = {"User-Agent": random.choice(USER_AGENTS), "Referer": "https://yandex.uz/"}
    try:
        with requests.get(url, headers=headers, proxies=proxy_dict, timeout=15, stream=True) as r:
            if r.status_code == 200:
                time.sleep(random.randint(15, 35))
                return True
    except:
        return False
    return False

def send_daily_report():
    global daily_stats
    if not daily_stats:
        bot.send_message(CHAT_ID, "📊 Bugun hech qanday tashrif amalga oshirilmadi.")
        return

    msg = "📝 **Kunlik Tashriflar Hisoboti**\n\n"
    # Eng ko'p o'qilgan 10 ta maqola
    sorted_stats = sorted(daily_stats.items(), key=lambda x: x[1], reverse=True)[:10]
    
    total = sum(daily_stats.values())
    for title, count in sorted_stats:
        msg += f"✅ {title}: **{count}**\n"
    
    msg += f"\n📈 **Jami tashriflar:** {total}"
    
    with suppress(Exception):
        bot.send_message(CHAT_ID, msg, parse_mode="Markdown")
    
    daily_stats.clear() # Yangi kun uchun tozalash

if __name__ == "__main__":
    with suppress(Exception):
        bot.send_message(CHAT_ID, "🤖 Bot faollashtirildi!\n🕒 Ish vaqti: 06:00 - 23:59\n📊 Hisobot: 23:00 da")

    while True:
        try:
            now = datetime.now(TIMEZONE)
            
            # 1. Hisobot yuborish (23:00 va 23:10 oralig'ida)
            if now.hour == 23 and 0 <= now.minute <= 10 and not report_sent:
                send_daily_report()
                report_sent = True
            
            # 2. report_sent bayrog'ini yarim tunda tiklash
            if now.hour == 0:
                report_sent = False

            # 3. Ish vaqti tekshiruvi (06:00 - 23:59)
            if 6 <= now.hour < 24:
                proxy_list = get_proxies()
                feed = feedparser.parse(RSS_URL)
                articles = [entry.link for entry in feed.entries]

                if articles:
                    batch = random.sample(articles, min(len(articles), random.randint(2, 5)))
                    for link in batch:
                        if visit(link, proxy_list):
                            title = get_article_title(link)
                            daily_stats[title] = daily_stats.get(title, 0) + 1
                        time.sleep(random.randint(40, 100))
                
                time.sleep(random.randint(600, 1200)) # Navbatdagi siklgacha tanaffus
            else:
                logging.info("🌙 Tun rejimi. Bot dam olmoqda...")
                time.sleep(1800)

        except Exception as e:
            logging.error(f"Xatolik: {e}")
            time.sleep(60)
# kanal2.py - negativsiz kanali, telebot uchun
# 00:00 ovoz, 12:00 video, 18:00 video, 22:00 ovoz. Ovoz: erkak
import random, asyncio, requests, edge_tts
from apscheduler.schedulers.background import BackgroundScheduler

CHANNEL_ID = "@negativsiz"
PIXABAY_KEY = "59236723-138c6e29821f9afe6364a5880"
OVOZ = "uz-UZ-SardorNeural"
MAVZULAR = ["man running sunrise","climbing mountain","athlete training",
            "sunrise nature","man working focus","sport motivation"]
used = set()

def setup_kanal(bot, ask_ai, admin_id):
    def video_top():
        r = requests.get("https://pixabay.com/api/videos/",
            params={"key": PIXABAY_KEY, "q": random.choice(MAVZULAR),
                    "per_page": 20, "safesearch": "true"}, timeout=30).json()
        vids = r.get("hits", []); random.shuffle(vids)
        for v in vids:
            if v["id"] not in used:
                used.add(v["id"])
                return v["videos"]["small"]["url"]
        return None

    def video_tashla():
        url = video_top()
        if not url: return
        caption = ask_ai("Sen negativsiz motivatsiya kanali adminisan. "
            "Ozbek tilida lotin yozuvida 2-3 gaplik kuchli pozitiv caption yoz. "
            "Mavzu: sabr, harakat, intizom, ishonch yoki taslim bolmaslik. "
            "Oxirida bitta emoji va #motivatsiya #negativsiz hashtaglari bolsin.")
        try:
            import subprocess
            open("video.mp4","wb").write(requests.get(url, timeout=300).content)
            subprocess.run(["ffmpeg","-y","-f","lavfi","-i","anoisesrc=color=brown:duration=180,lowpass=f=600,tremolo=f=0.2:d=0.5,volume=1.5","fon.mp3"], check=True, capture_output=True)
            subprocess.run(["ffmpeg","-y","-i","video.mp4","-stream_loop","-1","-i","fon.mp3","-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-shortest","tayyor.mp4"], check=True, capture_output=True)
            bot.send_video(CHANNEL_ID, open("tayyor.mp4","rb"), caption=caption, supports_streaming=True)
        except Exception as e:
            print("musiqa xato:", e)
            bot.send_video(CHANNEL_ID, url, caption=caption)

    def ovozli_tashla():
    return  # ovozli o'chirilgan, faqat video
        matn = ask_ai("Ozbek tilida 4-5 gaplik motivatsion nutq yoz, "
            "tinglovchiga sen deb murojaat qil. Mavzu: sabr, intizom, "
            "taslim bolmaslik yoki bugundan boshlash. Emoji va hashtag yozma.")
        asyncio.run(edge_tts.Communicate(matn, OVOZ).save("motivatsiya.ogg"))
        with open("motivatsiya.ogg", "rb") as f:
            bot.send_voice(CHANNEL_ID, f,
                caption="🎙 Kunlik motivatsiya\n\n#motivatsiya #negativsiz")

    @bot.message_handler(commands=["testvideo"])
    def test_video(m):
        if m.from_user.id != admin_id: return
        bot.reply_to(m, "🎬 Musiqali video tayyorlayapman...")
        try:
            video_tashla(); bot.reply_to(m, "✅ Tashlandi, kanalni tekshir")
        except Exception as e:
            bot.reply_to(m, f"❌ Xato: {e}")

    @bot.message_handler(commands=["testovoz"])
    def test_ovoz(m):
        if m.from_user.id != admin_id: return
        bot.reply_to(m, "🎙 Ovoz tayyorlayapman...")
        try:
            ovozli_tashla(); bot.reply_to(m, "✅ Tashlandi, kanalni tekshir")
        except Exception as e:
            bot.reply_to(m, f"❌ Xato: {e}")

    s = BackgroundScheduler(timezone="Asia/Tashkent")
    s.add_job(ovozli_tashla, "cron", hour=0, minute=0)
    s.add_job(video_tashla, "cron", hour=12, minute=0)
    s.add_job(video_tashla, "cron", hour=18, minute=0)
    s.add_job(ovozli_tashla, "cron", hour=22, minute=0)
    s.start()

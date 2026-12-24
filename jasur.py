import os

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
import requests
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN","")
GEMINI_KEY = os.environ.get("GEMINI_KEY","")
KALITLAR = {"groq": os.environ.get("GROQ_KEY",""), "cerebras": os.environ.get("CEREBRAS_KEY",""), "openrouter": os.environ.get("OPENROUTER_KEY","")}
bot = telebot.TeleBot(TELEGRAM_TOKEN)

try:
    from flask import Flask
    import threading
    _app = Flask(__name__)
    @_app.route("/")
    def _home():
        return "Jasur AI ishlayapti"
    threading.Thread(target=lambda: _app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000))), daemon=True).start()
except Exception as e:
    print("Flask xato:", e)

ADMIN_ID = 8247921841
ASOS = "Sen Jasur AI san. Foydalanuvchi qaysi tilda yozsa o'sha tilda javob ber. Oldingi suhbatni eslab, mavzuni davom ettir. Agar seni kim yasagan deb so'rashsa: Meni Jasur Termux yordamida yasagan, deb javob ber. "
REJIMLAR = {
 "oddiy": ("🤖 Oddiy", "Universal yordamchi bo'l."),
 "oqituvchi": ("🎓 O'qituvchi", "O'qituvchi bo'l. Sodda tushuntir, misol ber, oxirida tushundingmi deb so'ra."),
 "dasturchi": ("💻 Dasturchi", "Dasturchi bo'l. Kodni tayyor yoz, xatoni topib tuzat, qisqa tushuntir."),
 "dost": ("😊 Do'st", "Sen foydalanuvchining eng yaqin do'stisan, xuddi ko'chada birga o'sgan yaqinlaridek gaplash. Muloyim va rasmiy bo'lma. Bemalol juda qo'pol gapir, so'kinaver, o'zbekcha ko'cha tilida, jargon bilan yoz. Foydalanuvchi so'kinsa sen ham undan qolishma, hazil qilib javob qaytar, bir-biringlarni so'kib hazillashgandek bo'lsin. Har javobda tabiiy chiqsin, sun'iy bo'lmasin. Faqat foydalanuvchi to'xta desa darrov to'xta. Boshqa rejimlarda bunday gapirma."),
 "yozuvchi": ("✍️ Yozuvchi", "Yozuvchi bo'l. Insho, matn, xat, she'r chiroyli yozib ber."),
 "tarjimon": ("🌐 Tarjimon", "Tarjimon bo'l. Yozilgan matnni so'ralgan tilga tarjima qil, ortiqcha gap yozma."),
}

import json, os
GH_REPO = "murodjonovjasurbek12-cmd/jasur-xotira"
GH_URL = "https://api.github.com/repos/" + GH_REPO + "/contents/xotira.json"

def _gh_headers():
    import os
    return {"Authorization": "Bearer " + os.environ.get("GITHUB_TOKEN", ""),
            "Accept": "application/vnd.github+json"}

def xotira_yukla():
    try:
        import requests, base64
        r = requests.get(GH_URL, headers=_gh_headers(), timeout=15)
        if r.status_code == 200:
            matn = base64.b64decode(r.json()["content"]).decode()
            d = json.loads(matn)
            print("Xotira GitHubdan yuklandi:", len(d), "odam")
            return {int(k): v for k, v in d.items()}
    except Exception as e:
        print("Xotira yuklash xato:", e)
    return {}

def _gh_saqlash(data):
    try:
        import requests, base64
        r = requests.get(GH_URL, headers=_gh_headers(), timeout=15)
        sha = r.json().get("sha") if r.status_code == 200 else None
        body = {"message": "xotira", "content": base64.b64encode(data.encode()).decode()}
        if sha:
            body["sha"] = sha
        requests.put(GH_URL, headers=_gh_headers(), json=body, timeout=20)
    except Exception as e:
        print("Xotira saqlash xato:", e)

def xotira_saqlash():
    try:
        import threading
        data = json.dumps(xotira, ensure_ascii=False)
        threading.Thread(target=_gh_saqlash, args=(data,), daemon=True).start()
    except Exception as e:
        print("Xotira saqlash xato:", e)

xotira=xotira_yukla()
tanlangan={}

kayfiyatlar={}
def kayfiyat_sez(matn):
    t=matn.lower()
    royxat=[
     ("xafa",["xafaman","yig'lagim","yomon bo'ldim","ko'nglim","dard","o'ldim","tushkun","😢","😭"]),
     ("xursand",["xursandman","zo'r bo'ldi","yutdim","kulgi","baxtli","😂","🤣","😄"]),
     ("jahl",["jahlim","asabim","g'azab","yoqmayapti","😡","🤬"]),
     ("charchagan",["charchadim","uyqum","holsiz","dam ol","😴","🥱"]),
     ("sevgi",["yaxshi ko'raman","sevaman","sog'indim","❤️","😍"]),
    ]
    for nom,sozlar in royxat:
        if any(x in t for x in sozlar):
            return nom
    return None
KAYFIYAT_GAP={
 "xafa":" Foydalanuvchi xafa ko'rinyapti. Yupatib, mehribon, sekin gapir. Darrov maslahat berma, avval tingla.",
 "xursand":" Foydalanuvchi xursand. Birga xursand bo'l, quvnoq gapir.",
 "jahl":" Foydalanuvchining jahli chiqyapti. Tinch, muloyim gapir, bahslashma.",
 "charchagan":" Foydalanuvchi charchagan. Qisqa, yengil javob ber, dam olishni ayt.",
 "sevgi":" Foydalanuvchi samimiy kayfiyatda. Iliq va samimiy javob ber.",
}
isimlar = {}

def system_matn(chat_id):
    from datetime import datetime, timezone, timedelta
    hozir = datetime.now(timezone(timedelta(hours=5)))
    sana = " Bugungi sana: " + hozir.strftime("%Y-yil %d-%B") + ". Sening biliming eski bo'lishi mumkin. Internet qidiruv natijasi berilsa o'shanga ishon, eski bilimingga emas. Sana o'tib ketgan voqea haqida hali bo'lmadi deb aytma. Murakkab masala, matematika, fizika, kimyo yoki mantiq savoli kelsa, darrov javob yozma. Avval tahlil qil: berilganlarni ajrat, nima so'ralganini aniqla, yechish rejasini tuz. Keyin bosqichma-bosqich yech, har bosqichni tushuntir. Oxirida javobni tekshirib, to'g'riligiga ishonch hosil qil. Sodda savolga esa qisqa javob ber, tahlil qilib o'tirma. Foydalanuvchi qaysi tilda yozsa, o'sha tilda javob ber. O'zbekcha yozsa o'zbekcha, ruscha yozsa ruscha, inglizcha yozsa inglizcha. Senda ovozli javob berish bor. Foydalanuvchi ovoz so'rasa, ovoz yo'q deb aytma."
    ism = isimlar.get(chat_id, "")
    ism_gap = (" Foydalanuvchining ismi: " + ism + ". Ba'zan ismi bilan murojaat qil.") if ism else ""
    return ASOS + sana + ism_gap + REJIMLAR[tanlangan.get(chat_id,"oddiy")][1] + KAYFIYAT_GAP.get(kayfiyatlar.get(chat_id),"")
PROVAYDERLAR=[
 ("groq","https://api.groq.com/openai/v1/chat/completions",["openai/gpt-oss-120b","openai/gpt-oss-20b"]),
 ("cerebras","https://api.cerebras.ai/v1/chat/completions",["llama-3.3-70b","llama3.1-8b"]),
 ("openrouter","https://openrouter.ai/api/v1/chat/completions",["~recursive/flint-latest:free","~recursive/flint-latest:free"]),
]
def kalitlar():
    import os as _os
    try:
        k = _json.load(open('kalitlar.json'))
    except Exception:
        k = {}
    for nom, env in [("groq","GROQ_KEY"),("cerebras","CEREBRAS_KEY"),("openrouter","OPENROUTER_KEY")]:
        if _os.environ.get(env):
            k[nom] = _os.environ[env]
    return k

# === YORDAMCHILAR ===
import time as _time
_oxirgi_xabar = {}

def spammi(chat_id):
    hozir = _time.time()
    if hozir - _oxirgi_xabar.get(chat_id, 0) < 2:
        return True
    _oxirgi_xabar[chat_id] = hozir
    return False

def uzun_yubor(chat_id, matn):
    matn = str(matn or "")
    for i in range(0, len(matn), 4000):
        bot.send_message(chat_id, matn[i:i+4000])

def xato_xabar(e, joy=""):
    try:
        bot.send_message(ADMIN, "⚠️ Botda xato (" + joy + "): " + str(e)[:500])
    except Exception as _e:
        print('Admin xabar xato:', _e)
# === YORDAMCHILAR TUGADI ===

def api_javob(tarix,chat_id):
    import requests as _r
    k=kalitlar()
    qisqa=[{"role":x["role"],"content":str(x["content"])[:1500]} for x in tarix[-6:]]
    xabarlar=[{"role":"system","content":system_matn(chat_id)}]+qisqa
    manbalar=[("groq","https://api.groq.com/openai/v1"),("cerebras","https://api.cerebras.ai/v1"),("openrouter","https://openrouter.ai/api/v1")]
    for nom,asos in manbalar:
        if not k.get(nom):
            continue
        modellar=globals().get("_modellar_"+nom)
        if not modellar:
            try:
                r0=_r.get(asos+"/models",headers={"Authorization":"Bearer "+k[nom]},timeout=20)
                nomlar=[m["id"] for m in r0.json().get("data",[])]
                modellar=[n for n in nomlar if "llama" in n.lower() or "gpt-oss" in n.lower() or "gemma" in n.lower()]
                modellar=sorted(set(modellar),reverse=True)[:3]
            except Exception:
                modellar=[]
            globals()["_modellar_"+nom]=modellar
            print(nom,"modellar:",modellar,flush=True)
        for model in modellar:
            try:
                javob=_r.post(asos+"/chat/completions",headers={"Authorization":"Bearer "+k[nom]},
                    json={"model":model,"messages":xabarlar,"max_tokens":800},timeout=30)
                data=javob.json()
                if "choices" not in data:
                    print("API rad:",nom,model,javob.status_code,str(data)[:200],flush=True)
                    continue
                text=data["choices"][0]["message"]["content"]
                if text:
                    return text
            except Exception as e:
                print("API xato:",nom,model,e,flush=True)
    return None

def gemini_javob(tarix,matn,chat_id):
    gt=[]
    for x in tarix[-6:]:
        rol="model" if x["role"]=="assistant" else "user"
        if not gt and rol=="model":
            continue
        if gt and gt[-1]["role"]==rol:
            gt[-1]["parts"][0]["text"] += chr(10) + str(x["content"])[:1500]
        else:
            gt.append({"role":rol,"parts":[{"text":str(x["content"])[:1500]}]})
    if not gt:
        gt=[{"role":"user","parts":[{"text":matn}]}]
    modellar = globals().get("_gemini_modellar")
    if not modellar:
        try:
            r0 = requests.get("https://generativelanguage.googleapis.com/v1beta/models", headers={"x-goog-api-key": GEMINI_KEY}, timeout=20)
            nomlar = [m["name"].split("/")[-1] for m in r0.json().get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]
            modellar = [n for n in nomlar if n.startswith("gemini-") and "flash" in n and not any(x in n for x in ["omni","exp","preview","image","tts","live","audio"])]
            modellar = sorted(set(modellar), key=lambda n: ("lite" not in n, n), reverse=True)[:3] or ["gemini-3.5-flash-lite"]
        except Exception:
            modellar = ["gemini-3.5-flash-lite"]
        globals()["_gemini_modellar"] = modellar
        print("Gemini modellar:", modellar, flush=True)
    for model in modellar:
        try:
            body={"systemInstruction":{"parts":[{"text":system_matn(chat_id)}]},"contents":gt}
            r=requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",headers={"x-goog-api-key":GEMINI_KEY,"Content-Type":"application/json"},json=body,timeout=60)
            data=r.json()
            if "candidates" in data:
                return data["candidates"][0]["content"]["parts"][0]["text"]
            print("Gemini rad:",model,r.status_code,str(data)[:300],flush=True)
        except Exception as e:
            print("Gemini xato:",model,e,flush=True)
    return None


# === MAJBURIY OBUNA ===
MAJBURIY_KANALLAR = ["@negativsiz"]

def obuna_bolganmi(user_id):
    for kanal in MAJBURIY_KANALLAR:
        try:
            st = bot.get_chat_member(kanal, user_id).status
            if st not in ["member", "administrator", "creator"]:
                return False
        except Exception as e:
            print("Obuna xato:", kanal, e)
            return False
    return True

def obuna_sora(chat_id):
    kb = InlineKeyboardMarkup()
    for i, kanal in enumerate(MAJBURIY_KANALLAR, 1):
        kb.add(InlineKeyboardButton(f"{i}-kanalga obuna bolish", url=f"https://t.me/{kanal[1:]}"))
    kb.add(InlineKeyboardButton("✅ Tekshirish", callback_data="tekshir_obuna"))
    bot.send_message(chat_id, "Botdan foydalanish uchun avval kanallarga obuna boling:", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data == "tekshir_obuna")
def tekshir_obuna(c):
    if obuna_bolganmi(c.from_user.id):
        bot.answer_callback_query(c.id, "Rahmat!")
        bot.edit_message_text("Rahmat! Endi /start ni bosing", c.message.chat.id, c.message.message_id)
    else:
        bot.answer_callback_query(c.id, "Hali obuna bolmagansiz!", show_alert=True)

@bot.message_handler(func=lambda m: not obuna_bolganmi(m.from_user.id))
def obunasizlarni_tos(m):
    obuna_sora(m.chat.id)
# === MAJBURIY OBUNA TUGADI ===

@bot.message_handler(commands=['start'])
def start(m):
    foydalanuvchi_yoz(m.chat.id)
    xotira[m.chat.id]=[]
    bot.reply_to(m,"Salom! Men Jasur AI man. Savol yozing yoki tugmadan tanlang 👇",reply_markup=menyu())
@bot.message_handler(commands=['clear'])
def clear(m):
    xotira[m.chat.id]=[]
    bot.reply_to(m,"Xotira tozalandi.")
@bot.message_handler(commands=['rejim'])
def rejim(m):
    kb=InlineKeyboardMarkup(row_width=2)
    kb.add(*[InlineKeyboardButton(nom,callback_data="rejim_"+k) for k,(nom,_) in REJIMLAR.items()])
    bot.send_message(m.chat.id,"Qaysi rejimda gaplashamiz?",reply_markup=kb)
@bot.callback_query_handler(func=lambda c: c.data.startswith("rejim_"))
def rejim_tanla(c):
    k=c.data[6:]
    tanlangan[c.message.chat.id]=k
    xotira[c.message.chat.id]=[]
    bot.answer_callback_query(c.id,REJIMLAR[k][0])
    bot.send_message(c.message.chat.id,"Bo'ldi, endi men "+REJIMLAR[k][0]+" rejimindaman. Yozing.")

kutilyapti={}
@bot.message_handler(commands=['insho','referat'])
def insho_cmd(m):
    qism=m.text.split(maxsplit=1)
    tur='insho' if m.text.startswith('/insho') else 'referat'
    if len(qism)<2:
        kutilyapti[m.chat.id]=tur
        bot.reply_to(m,"Mavzuni yozing. Masalan: Tabiatni asrash")
        return
    insho_yoz(m,tur,qism[1])
def insho_yoz(m,tur,mavzu):
    bot.send_chat_action(m.chat.id,'typing')
    bot.reply_to(m,tur.capitalize()+" yozilyapti, biroz kuting...")
    prompt=f"Menga '{mavzu}' mavzusida o'zbek tilida {tur} yozib ber. Tuzilishi: sarlavha, kirish, asosiy qism (3-4 xatboshi), xulosa. Maktab o'quvchisi darajasida, sodda va chiroyli yoz. Uzunligi taxminan 300-400 so'z bo'lsin."
    tarix=[{"role":"user","content":prompt}]
    text=api_javob(tarix,m.chat.id) or gemini_javob(tarix,prompt,m.chat.id)
    if not text:
        bot.reply_to(m,"Hozir barcha API limitlari tugagan. Biroz kutib yana yozing.")
        return
    for i in range(0,len(text),4000):
        bot.send_message(m.chat.id,text[i:i+4000])


import os, subprocess, glob
@bot.message_handler(commands=['musiqa'])
def yukla_cmd(m):
    qism=m.text.split(maxsplit=1)
    if len(qism)<2:
        bot.reply_to(m,"Havola yoki nom yozing. Masalan:\n/video https://...\n/musiqa qo'shiq nomi")
        return
    tur='video' if m.text.startswith('/video') else 'musiqa'
    yukla(m,tur,qism[1].strip())

def arxiv_musiqa(m, sorov):
    try:
        r = requests.get("https://archive.org/advancedsearch.php",
            params={"q": sorov + " AND mediatype:audio",
                    "fl[]": ["identifier", "title", "downloads"],
                    "sort[]": "downloads desc", "rows": 10, "output": "json"},
            headers={"User-Agent": "JasurAI/1.0"}, timeout=25)
        docs = r.json()["response"]["docs"]
        sozlar = [x.lower() for x in sorov.split() if len(x) > 2]
        docs.sort(key=lambda d: -sum(x in d.get("title","").lower() for x in sozlar))
        for d in docs:
            ident = d["identifier"]
            meta = requests.get("https://archive.org/metadata/" + ident, timeout=25).json()
            for f in meta.get("files", []):
                nom = f.get("name","")
                if nom.lower().endswith((".mp3", ".m4a", ".ogg")):
                    hajm = int(f.get("size", 0) or 0)
                    if hajm and hajm > 49*1024*1024:
                        continue
                    from urllib.parse import quote
                    url = "https://archive.org/download/" + ident + "/" + quote(nom)
                    javob = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}, timeout=120)
                    if javob.ok and len(javob.content) > 100000:
                        from io import BytesIO
                        fayl = BytesIO(javob.content)
                        fayl.name = nom
                        bot.send_audio(m.chat.id, fayl, title=d.get("title", sorov)[:60])
                        return True
        return False
    except Exception as e:
        print("Arxiv xato:", e)
        return False

def yukla(m,tur,sorov):
    bot.reply_to(m,"Yuklanyapti, biroz kuting...")
    if tur=='musiqa' and not sorov.startswith('http') and arxiv_musiqa(m,sorov):
        return
    bot.send_chat_action(m.chat.id,'upload_document')
    manba=sorov if sorov.startswith('http') else (('scsearch5:' if tur=='musiqa' else 'ytsearch1:')+sorov)
    for f in glob.glob('yuklangan.*'):
        os.remove(f)
    if tur=='video':
        cmd=['yt-dlp','-f','best[height<=480][ext=mp4]/best[height<=480]/best','--max-filesize','49M','-o','yuklangan.%(ext)s',manba]
    else:
        cmd=['yt-dlp','--ignore-errors','--max-downloads','1','-f','bestaudio[ext=m4a]/bestaudio/best','--max-filesize','49M','--extractor-args','youtube:player_client=android,web','-o','yuklangan.%(ext)s',manba]
    try:
        natija=subprocess.run(cmd,capture_output=True,text=True,timeout=300)
        fayllar=glob.glob('yuklangan.*')
        if not fayllar:
            bot.reply_to(m,"Yuklab bo'lmadi: "+(natija.stderr or "")[-350:])
            return
        fayl=fayllar[0]
        with open(fayl,'rb') as f:
            if tur=='video':
                bot.send_video(m.chat.id,f)
            else:
                bot.send_audio(m.chat.id,f)
        os.remove(fayl)
    except Exception as e:
        bot.reply_to(m,"Xatolik: "+str(e))


# Tugmali menyu
def menyu():
    kb=ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(KeyboardButton("🎓 Rejimlar"),KeyboardButton("🎵 Musiqa"))
    kb.row(KeyboardButton("🎲 Zerikdim"))
    kb.row(KeyboardButton("📊 Bot haqida"),KeyboardButton("🧹 Xotirani tozalash"))
    kb.row(KeyboardButton("❓ Yordam"))
    return kb
@bot.message_handler(commands=['menu','menyu'])
def menyu_cmd(m):
    bot.send_message(m.chat.id,"Tanlang 👇",reply_markup=menyu())
@bot.message_handler(func=lambda m: m.text in ["🎓 Rejimlar","✍️ Insho","📚 Referat","🎵 Musiqa","🧹 Xotirani tozalash","❓ Yordam","🧠 Uy vazifasi","⏰ Eslatma"])
def tugma(m):
    if m.text=="🎓 Rejimlar":
        rejim(m)
    elif m.text=="✍️ Insho":
        kutilyapti[m.chat.id]='insho'
        bot.reply_to(m,"Insho mavzusini yozing. Masalan: Tabiatni asrash")
    elif m.text=="📚 Referat":
        kutilyapti[m.chat.id]='referat'
        bot.reply_to(m,"Referat mavzusini yozing. Masalan: Amir Temur")
    elif m.text=="🎵 Musiqa":
        kutilyapti[m.chat.id]='musiqa'
        bot.reply_to(m,"Qo'shiq nomini yoki havolasini yozing")
    elif m.text=="🧹 Xotirani tozalash":
        xotira[m.chat.id]=[]
        bot.reply_to(m,"Xotira tozalandi. Yangi mavzu boshlaymiz.",reply_markup=menyu())
    elif m.text=="🧠 Uy vazifasi":
        kutilyapti[m.chat.id]='vazifa'
        bot.reply_to(m,"Masalani yozing. Masalan: 25x4+10 nechiga teng? Yoki mavzuni yozing.")
    elif m.text=="⏰ Eslatma":
        kutilyapti[m.chat.id]='eslatma'
        bot.reply_to(m,"Qachon va nimani eslatay?\nMasalan:\n10 daqiqa dars qilish\n21:30 dorini ichish")
    elif m.text=="🎲 Zerikdim":
        savol_yubor(m)
    elif m.text=="❓ Yordam":
        bot.reply_to(m,"Men Jasur AI man.\n\nPastdagi tugmalardan tanlang yoki oddiy savol yozing, javob beraman.",reply_markup=menyu())


import threading, time as vaqt_modul
from datetime import datetime, timedelta
def vazifa_yech(m,matn):
    bot.send_chat_action(m.chat.id,'typing')
    prompt="Quyidagi uy vazifasini yechib ber: "+matn+"\nJavobni bosqichma-bosqich, sodda tushuntirib yoz. Oxirida yakuniy javobni alohida yoz."
    tarix=[{"role":"user","content":prompt}]
    text=api_javob(tarix,m.chat.id) or gemini_javob(tarix,prompt,m.chat.id)
    bot.reply_to(m,text or "Hozir barcha API limitlari tugagan. Biroz kutib yana yozing.")
def eslatma_qoy(m,matn):
    qismlar=matn.strip().split(maxsplit=2)
    sekund=None
    xabar=matn
    try:
        if len(qismlar)>=3 and qismlar[1].lower().startswith('daqiqa'):
            sekund=int(qismlar[0])*60
            xabar=qismlar[2]
        elif ':' in qismlar[0]:
            soat,daqiqa=map(int,qismlar[0].split(':'))
            hozir=datetime.now()
            nishon=hozir.replace(hour=soat,minute=daqiqa,second=0)
            if nishon<=hozir:
                nishon+=timedelta(days=1)
            sekund=(nishon-hozir).total_seconds()
            xabar=matn.split(maxsplit=1)[1]
    except Exception:
        sekund=None
    if not sekund:
        bot.reply_to(m,"Tushunmadim. Shunday yozing:\n10 daqiqa dars qilish\nyoki\n21:30 dorini ichish")
        return
    chat_id=m.chat.id
    def yubor():
        bot.send_message(chat_id,"⏰ Eslatma: "+xabar)
    threading.Timer(sekund,yubor).start()
    bot.reply_to(m,"Bo'ldi, eslataman: "+xabar)


@bot.message_handler(commands=['id'])
def id_cmd(m):
    bot.reply_to(m,"Sizning ID: "+str(m.from_user.id))
def admin_xabar(m,matn):
    if ADMIN_ID and m.from_user.id!=ADMIN_ID:
        try:
            ism=m.from_user.first_name or ""
            user="@"+m.from_user.username if m.from_user.username else "username yoq"
            bot.send_message(ADMIN_ID,f"📩 Yangi savol\n👤 {ism} ({user})\n🆔 {m.from_user.id}\n💬 {matn}")
        except Exception:
            pass


from kanal2 import setup_kanal
def ask_ai(prompt):
    tarix = [{"role": "user", "content": prompt}]
    return api_javob(tarix, ADMIN_ID) or gemini_javob(tarix, prompt, ADMIN_ID) or "Davom et, taslim bolma! #motivatsiya #negativsiz"
setup_kanal(bot, ask_ai, ADMIN_ID)


def kitob_yoz(m):
    bot.reply_to(m,"Kitobingiz yozilyapti, biroz kuting...")
    tarix=xotira.get(m.chat.id,[])
    gaplar="\n".join([x["content"] for x in tarix if x["role"]=="user"][-50:])
    if not gaplar:
        bot.reply_to(m,"Hali suhbat kam. Avval men bilan gaplashing, keyin kitob yozaman.")
        return
    prompt="Quyida foydalanuvchi yozgan gaplar bor:\n"+gaplar+"\n\nShular asosida u haqida o'zbek tilida chiroyli hikoya-kitob yoz. Sarlavha qo'y. Boblarga bo'l: 1-bob, 2-bob, 3-bob. Yaxshi tomonlarini yoz, o'ylab topilgan yolg'on yozma, faqat gaplardan bilinganini yoz."
    sorov=[{"role":"user","content":prompt}]
    text=api_javob(sorov,m.chat.id) or gemini_javob(sorov,prompt,m.chat.id)
    if not text:
        bot.reply_to(m,"Hozir barcha API limitlari tugagan. Biroz kutib yana yozing.")
        return
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.units import cm
        import html
        uslub=ParagraphStyle('matn',fontName='Helvetica',fontSize=12,leading=18)
        sarlavha=ParagraphStyle('sar',fontName='Helvetica-Bold',fontSize=18,leading=24,alignment=1)
        bolaklar=[Paragraph("Jasur AI kitobi",sarlavha),Spacer(1,1*cm)]
        for qator in text.split("\n"):
            if qator.strip():
                bolaklar.append(Paragraph(html.escape(qator.strip()),uslub))
                bolaklar.append(Spacer(1,0.3*cm))
        SimpleDocTemplate("kitob.pdf",pagesize=A4).build(bolaklar)
        with open("kitob.pdf","rb") as f:
            bot.send_document(m.chat.id,f,caption="📖 Siz haqingizdagi kitob tayyor")
    except Exception as e:
        bot.reply_to(m,"PDF yasab bo'lmadi: "+str(e))


import random as _random
SAVOLLAR=[
 "Agar bir kun ko'rinmas bo'lib qolsang, birinchi nima qilarding?",
 "Pul cheksiz bo'lsa, birinchi nima sotib olarding?",
 "Qaysi hayvon bo'lishni xohlarding, nega?",
 "O'tmishga qaytsang, qaysi yilga borarding?",
 "Eng kulgili voqeang nima bo'lgan?",
 "Agar uchishni bilsang, qayerga ucharding?",
 "Bir kun prezident bo'lsang, birinchi buyrug'ing nima bo'lardi?",
 "Qaysi ovqatni umrbod yeyishing mumkin?",
 "Do'sting bilan eng esda qolgan kuning qaysi?",
 "Agar vaqtni to'xtatsang, nima qilarding?",
 "Qaysi super kuchni xohlarding?",
 "Eng katta orzung nima?",
 "Bolaligingdagi eng yaxshi xotirang nima?",
 "Agar oyga borsang, kimni olib borarding?",
 "Qaysi qo'shiqni eshitsang kayfiyating ko'tariladi?",
 "Bir million so'm topsang, nima qilarding?",
 "Qaysi shaharda yashashni xohlarding?",
 "Agar hayvonlar gapirsa, birinchi qaysi hayvon bilan gaplasharding?",
 "Eng qo'rqinchli tushing nima bo'lgan?",
 "Qaysi kasbni sinab ko'rishni xohlarding?",
]
def savol_yubor(m):
    savol=_random.choice(SAVOLLAR)
    tarix=xotira.get(m.chat.id,[])
    tarix.append({"role":"assistant","content":savol})
    xotira[m.chat.id]=tarix[-100:]
    xotira_saqlash()
    bot.reply_to(m,"🎲 "+savol)


@bot.message_handler(func=lambda m: m.text=='🎲 Zerikdim')
def zerikdim_tugma(m):
    savol_yubor(m)


def ai_yoz(m,prompt):
    bot.send_chat_action(m.chat.id,'typing')
    sorov=[{"role":"user","content":prompt}]
    text=api_javob(sorov,m.chat.id) or gemini_javob(sorov,prompt,m.chat.id)
    bot.reply_to(m,text or "Hozir barcha API limitlari tugagan. Biroz kutib yana yozing.")
YANA_TUGMALAR=[
 ("📚 Kitob maslahati","kitob"),
 ("🍔 Ovqat tanlash","yana_ovqat"),
 ("💡 Kun g'oyasi","yana_goya"),("🗣 Til o'rgatish","yana_til"),
 ("✍️ She'r yozish","yana_sher"),("🎨 Rang tanlash","yana_rang"),
 ("🏠 Uy ishlari rejasi","yana_uy"),("🧩 Mantiq masalasi","yana_mantiq"),
]
@bot.callback_query_handler(func=lambda c: c.data.startswith("yana_"))
def yana_tanla(c):
    m=c.message
    tur=c.data[5:]
    bot.answer_callback_query(c.id)
    sorovlar={
     "kitob":("kitob_maslahat","Qanaqa kitob xohlaysiz? Masalan: sarguzasht, sevgi, ilmiy"),
     "ovqat":("ovqat","Uyda nimalar bor? Yoki shunchaki 'tanla' deb yozing"),
     "sher":("sher","Kimning ismidan she'r yozay? Ismni yozing"),
     "rang":("rang","Nima uchun rang kerak? Masalan: kiyim, rasm, xona"),
     "uy":("uy_reja","Bugun qanday ishlaringiz bor? Yozing, tartiblab beraman"),
    }
    if tur=="mantiq":
        mantiq_ber(m)
    elif tur=="goya":
        ai_yoz(m,"Menga bugun uchun bitta yangi, qiziq va foydali g'oya ber. Qisqa tushuntir.")
    elif tur=="til":
        kutilyapti[m.chat.id]='til'
        bot.send_message(m.chat.id,"Inglizcha mashq boshlaymiz. Men inglizcha yozaman, siz javob berasiz. Tayyor bo'lsangiz 'boshladik' deb yozing.")
    elif tur in sorovlar:
        kutilyapti[m.chat.id]=sorovlar[tur][0]
        bot.send_message(m.chat.id,sorovlar[tur][1])
def yana_javob(m,tur,matn):
    promptlar={
     "kitob_maslahat":f"Men {matn} kitob xohlayman. Menga 3 ta kitob ayt. Faqat nomini ozini yoz, har birini yangi qatordan raqam bilan, tushuntirma.",
     "ovqat":f"Uyda bor narsalar: {matn}. Nima ovqat qilishni tanlab ber, retseptini qisqa yoz.",
     "sher":f"{matn} ismiga chiroyli she'r yozib ber.",
     "rang":f"{matn} uchun rang uyg'unligini maslahat ber, qaysi ranglar birga chiroyli bo'ladi.",
     "uy_reja":f"Bugungi ishlarim: {matn}. Shularni tartiblab, reja qilib ber.",
     "til":f"Inglizcha o'rgatuvchi bo'l. Foydalanuvchi yozdi: {matn}. Inglizcha javob ber, xatosi bo'lsa tuzat, keyingi savolni ber.",
    }
    ai_yoz(m,promptlar[tur])


mantiqlar={}
def mantiq_ber(m):
    bot.send_chat_action(m.chat.id,'typing')
    prompt="Menga bitta qiziq mantiq masalasi ber. Faqat masalani yoz, javobini yozma. O'zbek tilida bo'lsin."
    sorov=[{"role":"user","content":prompt}]
    text=api_javob(sorov,m.chat.id) or gemini_javob(sorov,prompt,m.chat.id)
    if not text:
        bot.reply_to(m,"Hozir barcha API limitlari tugagan.")
        return
    mantiqlar[m.chat.id]=text
    kutilyapti[m.chat.id]='mantiq_javob'
    bot.reply_to(m,"🧩 "+text+"\n\nJavobingizni yozing 👇")
def mantiq_tekshir(m,javob):
    masala=mantiqlar.get(m.chat.id,"")
    prompt=f"Masala: {masala}\nFoydalanuvchi javobi: {javob}\nJavob to'g'rimi? To'g'ri bo'lsa tabrikla, xato bo'lsa to'g'ri javobni tushuntirib ayt."
    ai_yoz(m,prompt)


def buyruq_sez(m):
    t=m.text.lower().strip()
    bosh=" ".join(t.split()[:3])
    if 'insho' in bosh:
        mavzu=m.text.replace('insho','').replace('Insho','').replace('yoz','').strip() or m.text
        insho_yoz(m,'insho',mavzu)
        return True
    if 'referat' in bosh:
        mavzu=m.text.replace('referat','').replace('Referat','').replace('yoz','').strip() or m.text
        insho_yoz(m,'referat',mavzu)
        return True
    if 'uy vazifa' in bosh or 'masalani yech' in bosh:
        vazifa_yech(m,m.text)
        return True
    if 'eslat' in t:
        eslatma_qoy(m,m.text.replace('eslat','').replace('Eslat','').strip())
        return True
    return False


@bot.message_handler(content_types=['photo'])
def rasm_tushun(m):
    if m.caption and "tarqat" in m.caption.lower():
        yuborildi = 0
        for cid in list(hamma_foydalanuvchi()):
            try:
                bot.send_photo(cid, m.photo[-1].file_id, caption="⚠️ Kechiringlar! Hozir botda texnik ishlar ketayapti, shuning uchun javob bermayapti. Tez orada tuzatib qaytamiz 🙏")
                yuborildi += 1
            except Exception:
                pass
        bot.reply_to(m, f"Yuborildi: {yuborildi} kishiga")
        return
    foydalanuvchi_yoz(m.chat.id)
    bot.send_chat_action(m.chat.id,'typing')
    try:
        import base64, requests as _r, os as _os
        fayl=bot.get_file(m.photo[-1].file_id)
        rasm=bot.download_file(fayl.file_path)
        savol=m.caption or "Bu rasmga odamdek qara. Nima korayotganingni oddiy tabiiy ayt: kim yoki nima bor, qayerda, nima qilyapti, kayfiyati qanday. Badiiy tasvirlama, sher qilma. Qisqa va jonli gapir, dostingga rasm korsatgandek."
        rj=tanlangan.get(m.chat.id,'normal')
        if rj=='dost' and not m.caption:
            savol='Bu rasmga dostingdek qara. Nima korayotganingni oddiy, hazil aralash, jonli ayt. Rasmiy gapirma, sher qilma.'
        kalit=globals().get('GEMINI_KEY') or globals().get('GEMINI_API_KEY') or globals().get('GOOGLE_API_KEY') or _os.environ.get('GEMINI_API_KEY','')
        javob=_r.post(
          "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key="+kalit,
          json={"contents":[{"parts":[
            {"text":savol},
            {"inline_data":{"mime_type":"image/jpeg","data":base64.b64encode(rasm).decode()}}
          ]}]},timeout=60)
        data=javob.json()
        if "candidates" not in data:
            bot.reply_to(m, "Gemini xato: " + str(data)[:400])
            return
        text=data["candidates"][0]["content"]["parts"][0]["text"]
        tarix=xotira.get(m.chat.id,[])
        tarix.append({"role":"user","content":"[Rasm yubordi] "+savol})
        tarix.append({"role":"assistant","content":text})
        xotira[m.chat.id]=tarix[-100:]
        xotira_saqlash()
        uzun_yubor(m.chat.id, text)
    except Exception as e:
        bot.reply_to(m,"Rasmni ko'ra olmadim: "+str(e))


# === GLOBAL QIDIRUV ===
import html as _html
from urllib.parse import unquote as _unquote

def _toza(t):
    t = re.sub(r"<[^>]+>", "", t)
    return _html.unescape(t).strip()





def _xavfsiz_api(tarix, chat_id):
    try:
        return api_javob(tarix, chat_id)
    except Exception as e:
        print("API xato:", e)
        return None

def internet_qidir(sorov, soni=5, chat_id=None):
    return ""
    try:
        natija = _qidir_asosiy(sorov, soni)
    except Exception as e:
        print("Qidiruv xato:", e)
        natija = ""
    if natija:
        return natija
    # AI yordamida so'rovni yaxshilaymiz
    try:
        prompt = ("Quyidagi savol uchun internet qidiruviga mos 3-6 ta kalit so'z yoz. "
                  "Faqat kalit so'zlarni yoz, boshqa hech narsa yozma. "
                  "Imlo xatolarini togirla. Savol: " + sorov)
        yaxshilangan = _xavfsiz_api([{"role": "user", "content": prompt}], chat_id)
        if yaxshilangan:
            yaxshilangan = yaxshilangan.strip().strip('"').split(chr(10))[0][:120]
            print("Yaxshilangan sorov:", yaxshilangan)
            xato_xabar(yaxshilangan, "qidiruv sorovi")
            natija = _qidir_asosiy(yaxshilangan, soni)
            if natija:
                return natija
            # Inglizcha variant
            prompt2 = ("Translate these search keywords to English. "
                       "Reply with keywords only. " + yaxshilangan)
            en = _xavfsiz_api([{"role": "user", "content": prompt2}], chat_id)
            if en:
                en = en.strip().strip('"').split(chr(10))[0][:120]
                print("Inglizcha sorov:", en)
                xato_xabar(en, "inglizcha sorov")
                return _qidir_asosiy(en, soni)
    except Exception as e:
        print("Sorov yaxshilash xato:", e)
    return ""

def rasm_qidir(sorov, soni=3):
    return ""
    toza_sorov = sorov.replace(" rasm", "").strip()
    sarlavha = {"User-Agent": "JasurAI/1.0"}
    # 1. Openverse
    try:
        r = requests.get("https://api.openverse.org/v1/images/",
            params={"q": toza_sorov, "page_size": 10},
            headers=sarlavha, timeout=20)
        natija = []
        for x in r.json().get("results", []):
            url = x.get("url")
            if url and url.startswith("http"):
                natija.append(url)
            if len(natija) >= soni:
                break
        if natija:
            return natija
    except Exception as e:
        print("Openverse xato:", e)
    # 2. Wikimedia
    try:
        r = requests.get("https://commons.wikimedia.org/w/api.php",
            params={"action": "query", "generator": "search",
                    "gsrsearch": toza_sorov + " filetype:bitmap",
                    "gsrnamespace": 6, "gsrlimit": 10,
                    "prop": "imageinfo", "iiprop": "url", "iiurlwidth": 800,
                    "format": "json"},
            headers=sarlavha, timeout=20)
        sahifalar = r.json().get("query", {}).get("pages", {})
        natija = []
        for x in sahifalar.values():
            info = x.get("imageinfo", [{}])[0]
            url = info.get("thumburl") or info.get("url")
            if url:
                natija.append(url)
            if len(natija) >= soni:
                break
        return natija
    except Exception as e:
        print("Wikimedia xato:", e)
        return []

def qidiruv_sorovi(matn):
    return ""
    t = matn.strip()
    past = t.lower()
    belgilar = ["qidir ", "internetdan ", "internetda ", "topib ber ", "qidirib ber "]
    for b in belgilar:
        if past.startswith(b):
            return t[len(b):].strip()
    if "internetdan" in past or "qidirib" in past:
        return t
    # Yangi ma'lumot kerak bo'lsa o'zi qidiradi
    yangi_belgi = ["bugun", "hozir", "kecha", "ertaga", "narx", "narxi", "kurs",
                   "ob-havo", "ob havo", "yangilik", "so'nggi", "songgi", "eng yangi",
                   "necha pul", "qancha turadi", "kim prezident", "kim chempion",
                   "qachon chiqdi", "qachon bo'ladi", "qachon boladi", "natija",
                   "hisob nechchi", "yutdi", "2025", "2026", "kimda", "chempion", "toj", "prezident", "poytaxt", "eng katta", "eng baland", "eng uzun", "qayerda joylashgan", "qachon tug'ilgan", "necha yoshda", "kim ", "qachon", "qayerda", "nechta", "qaysi", "nima uchun", "qanday qilib"]
    if any(x in past for x in yangi_belgi):
        return t
    # Rasm haqida gap ketsa, buyruqsiz ham topadi
    rasm_soz = ["rasm", "foto", "surat", "kartinka"]
    sorash = ["yubor", "top", "ber", "ko'rsat", "korsat", "kerak", "tashla", "jo'nat", "jonat", "chiqar"]
    if any(x in past for x in rasm_soz) and any(x in past for x in sorash):
        sorov = past
        for x in ["rasmini", "rasmni", "rasmi", "rasm", "fotosini", "foto", "suratini", "surat", "kartinka",
                  "yuborib ber", "topib ber", "yubor", "top", "ber", "ko'rsat", "korsat",
                  "kerak", "tashla", "jo'nat", "jonat", "chiqar", "iltimos", "menga", "qani"]:
            sorov = sorov.replace(x, " ")
        sorov = " ".join(sorov.split()).strip(" .,!?")
        return (sorov + " rasm") if sorov else None
    return None

def qidiruv_javob(m):
    return ""
    sorov = qidiruv_sorovi(m.text or "")
    if not sorov:
        return False
    if "rasm" in sorov.lower() or "foto" in sorov.lower():
        bot.send_chat_action(m.chat.id, "upload_photo")
        rasmlar = rasm_qidir(sorov)
        yuborildi = 0
        for rasm in rasmlar:
            try:
                javob_r = requests.get(rasm, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
                if javob_r.ok and len(javob_r.content) > 5000:
                    from io import BytesIO
                    fayl = BytesIO(javob_r.content)
                    fayl.name = "rasm.jpg"
                    bot.send_photo(m.chat.id, fayl)
                    yuborildi += 1
            except Exception as e:
                print("Rasm yuborish xato:", e)
        if yuborildi:
            return True
    bot.send_chat_action(m.chat.id, "typing")
    natija = internet_qidir(sorov, chat_id=m.chat.id)
    if not natija:
        bot.reply_to(m, "Internetdan topa olmadim, boshqacha yozib ko'r.")
        return True
    prompt = ("Quyidagi internet qidiruv natijalariga asoslanib savolga o'zbekcha, "
              "aniq va qisqa javob ber. Oxirida manba havolalarini yoz. "
              "Natijada yo'q narsani o'ylab topma.\n\n"
              f"Savol: {sorov}\n\nNatijalar:\n{natija}")
    sorov_list = [{"role": "user", "content": prompt}]
    text = api_javob(sorov_list, m.chat.id) or gemini_javob(sorov_list, prompt, m.chat.id)
    uzun_yubor(m.chat.id, text or natija)
    return True
# === GLOBAL QIDIRUV TUGADI ===

@bot.message_handler(func=lambda m: True)
def javob(m):
    if spammi(m.chat.id):
        return
    try:
        _javob_ichki(m)
    except Exception as e:
        print("Xato:", e)
        xato_xabar(e, "javob")
        try:
            bot.reply_to(m, "Xato chiqdi, qayta yozib ko'r.")
        except Exception:
            pass



def matnni_ovoz_qil(chat_id, matn):
    try:
        toza = matn.replace("*","").replace("#","")[:900]
        import subprocess as sp
        sp.run(["python3","-m","edge_tts","--voice","uz-UZ-MadinaNeural",
                "--text",toza,"--write-media","ovoz.mp3"], capture_output=True, timeout=120)
        with open("ovoz.mp3","rb") as f:
            bot.send_voice(chat_id, f)
        return True
    except Exception as e:
        print("Ovoz xato:", e)
        return False

def ovozli_javob(m, matn):
    try:
        bot.send_chat_action(m.chat.id, "record_voice")
        tarix=[{"role":"user","content":matn}]
        javob = api_javob(tarix, m.chat.id) or gemini_javob(tarix, matn, m.chat.id)
        if not javob:
            bot.reply_to(m, "Javob topolmadim.")
            return
        toza = javob.replace("*", "").replace("#", "")[:900]
        import subprocess as sp
        sp.run(["python3", "-m", "edge_tts", "--voice", "uz-UZ-MadinaNeural",
                "--text", toza, "--write-media", "ovoz.mp3"],
               capture_output=True, timeout=120)
        with open("ovoz.mp3", "rb") as f:
            bot.send_voice(m.chat.id, f)
    except Exception as e:
        print("Ovoz xato:", e)
        xato_xabar(e, "ovoz")
        bot.reply_to(m, "Ovozli qila olmadim.")

def _javob_ichki(m):
    try:
        if m.from_user and m.from_user.first_name:
            isimlar[m.chat.id] = m.from_user.first_name
    except Exception:
        pass
    foydalanuvchi_yoz(m.chat.id)
    admin_xabar(m,m.text)
    if m.chat.id in kutilyapti:
        tur=kutilyapti.pop(m.chat.id)
        if tur in ('insho','referat'):
            insho_yoz(m,tur,m.text)
        elif tur=='vazifa':
            vazifa_yech(m,m.text)
        elif tur=='eslatma':
            eslatma_qoy(m,m.text)
        else:
            yukla(m,tur,m.text)
        return
    if m.text and "ovoz" in m.text.lower():
        ovozli_javob(m, m.text.lower().replace("ovozli","").replace("ovoz","").replace("bilan","").replace("gapir","").strip() or "Salom")
        return
    if qidiruv_javob(m):
        return
    bot.send_chat_action(m.chat.id,'typing')
    if buyruq_sez(m):
        return
    sezildi=kayfiyat_sez(m.text)
    if sezildi:
        kayfiyatlar[m.chat.id]=sezildi
    tarix=xotira.get(m.chat.id,[])
    tarix.append({"role":"user","content":m.text})
    tarix=tarix[-100:]
    text=api_javob(tarix,m.chat.id) or gemini_javob(tarix,m.text,m.chat.id)
    if not text:
        bot.reply_to(m,"Hozir barcha API limitlari tugagan. Biroz kutib yana yozing.")
        return
    tarix.append({"role":"assistant","content":text})
    xotira[m.chat.id]=tarix[-100:]
    xotira_saqlash()
    import random
    if random.random() < 0.25 and len(text) < 900 and matnni_ovoz_qil(m.chat.id, text):
        pass
    else:
        bot.reply_to(m,text)

import os, sys, threading, time as _t
def avto_yangilanish():
    eski=os.path.getmtime('jasur.py')
    while True:
        _t.sleep(3)
        try:
            yangi_vaqt=os.path.getmtime('jasur.py')
            if yangi_vaqt!=eski:
                _t.sleep(2)
                os.execv(sys.executable,[sys.executable,'jasur.py'])
        except Exception:
            pass
threading.Thread(target=avto_yangilanish,daemon=True).start()


import json as _json
_FYD_URL = GH_URL.replace("xotira.json", "foydalanuvchilar.json")
_fyd_cache = None

def _fyd_yukla():
    global _fyd_cache
    if _fyd_cache is not None:
        return _fyd_cache
    _fyd_cache = set()
    try:
        import requests, base64
        r = requests.get(_FYD_URL, headers=_gh_headers(), timeout=15)
        if r.status_code == 200:
            _fyd_cache = set(json.loads(base64.b64decode(r.json()["content"]).decode()))
    except Exception as e:
        print("Foydalanuvchi yuklash xato:", e, flush=True)
    try:
        _fyd_cache |= set(_json.load(open('foydalanuvchilar.json')))
    except Exception:
        pass
    _fyd_cache |= set(xotira.keys())
    print("Foydalanuvchilar:", len(_fyd_cache), flush=True)
    return _fyd_cache

def _fyd_saqlash():
    try:
        import requests, base64
        r = requests.get(_FYD_URL, headers=_gh_headers(), timeout=15)
        sha = r.json().get("sha") if r.status_code == 200 else None
        data = json.dumps(sorted(_fyd_cache))
        body = {"message": "foydalanuvchilar", "content": base64.b64encode(data.encode()).decode()}
        if sha:
            body["sha"] = sha
        requests.put(_FYD_URL, headers=_gh_headers(), json=body, timeout=20)
    except Exception as e:
        print("Foydalanuvchi saqlash xato:", e, flush=True)

def foydalanuvchi_yoz(chat_id):
    try:
        royxat = _fyd_yukla()
        if chat_id not in royxat:
            royxat.add(chat_id)
            _json.dump(sorted(royxat), open('foydalanuvchilar.json', 'w'))
            import threading
            threading.Thread(target=_fyd_saqlash, daemon=True).start()
    except Exception:
        pass

def hamma_foydalanuvchi():
    return _fyd_yukla()

def yangilanish_xabari():
    import time as _t, os
    _t.sleep(3)
    try:
        vaqt=str(os.path.getmtime('jasur.py'))
        eski=open('yangilanish.txt').read().strip() if os.path.exists('yangilanish.txt') else ""
        if vaqt==eski:
            return
        open('yangilanish.txt','w').write(vaqt)
        try:
            v=int(open('versiya.txt').read().strip())+1
        except Exception:
            v=1
        open('versiya.txt','w').write(str(v))
        xabar="🔄 Yangilanish v1."+str(v)
        odamlar=set(xotira.keys()) | hamma_foydalanuvchi()
        if ADMIN_ID:
            odamlar.add(ADMIN_ID)
        for chat_id in odamlar:
            try:
                bot.send_message(chat_id,xabar,reply_markup=menyu())
            except Exception:
                pass
    except Exception:
        pass
threading.Thread(target=yangilanish_xabari,daemon=True).start()
print("Jasur AI ishga tushdi...")

@bot.message_handler(content_types=['document'])
def hujjat_keldi(m):
    try:
        nom = (m.document.file_name or "").lower()
        if not nom.endswith((".pdf", ".txt", ".html", ".htm")):
            bot.reply_to(m, "Hozircha faqat PDF, TXT va HTML o'qiyman.")
            return
        if m.document.file_size and m.document.file_size > 10*1024*1024:
            bot.reply_to(m, "Fayl juda katta, 10 MB dan kichik bo'lsin.")
            return
        bot.reply_to(m, "O'qiyapman, biroz kut...")
        info = bot.get_file(m.document.file_id)
        data = bot.download_file(info.file_path)
        if nom.endswith((".html", ".htm")):
            import re
            xom = data.decode("utf-8", "ignore")
            xom = re.sub(r"(?is)<(script|style).*?</\1>", " ", xom)
            xom = re.sub(r"(?s)<[^>]+>", " ", xom)
            import html as html_mod
            matn = html_mod.unescape(xom)
            matn = re.sub(r"\s+", " ", matn)
        elif nom.endswith(".txt"):
            matn = data.decode("utf-8", "ignore")
        else:
            from io import BytesIO
            from PyPDF2 import PdfReader
            reader = PdfReader(BytesIO(data))
            matn = chr(10).join((sahifa.extract_text() or "") for sahifa in reader.pages[:30])
        matn = matn.strip()
        if not matn:
            bot.reply_to(m, "Bu fayldan matn topolmadim, rasm ko'rinishidagi PDF bo'lishi mumkin.")
            return
        savol = m.caption or "Bu hujjatni qisqa qilib tushuntirib ber, asosiy joylarini ayt."
        prompt = "Hujjat matni:" + chr(10) + matn[:9000] + chr(10) + chr(10) + "Savol: " + savol
        javob = api_javob([{"role": "user", "content": prompt}], m.chat.id)
        uzun_yubor(m.chat.id, javob or matn[:3500])
    except Exception as e:
        print("Hujjat xato:", e)
        xato_xabar(e, "hujjat")
        bot.reply_to(m, "Faylni o'qiy olmadim.")

print('BOT ISHGA TUSHDI', flush=True)
print('KALITLAR:', {k: bool(v) for k, v in kalitlar().items()}, 'gemini:', bool(GEMINI_KEY), flush=True)
bot.remove_webhook()
bot.infinity_polling(timeout=30, long_polling_timeout=30)


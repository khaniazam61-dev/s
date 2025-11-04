import subprocess, sys, asyncio, json, aiohttp, urllib.parse, random, os, tempfile
from rubka.asynco import Robot, Message, filters
from typing import Dict, Set

bot = Robot("EBIEG0MSTCGMSWDUZBNVECUBHMNYNLANEIMYETDQIGCGVPURHHWBMNQHNFJVKBXM")
DATA_FILE = "group_locks.json"

locks_fa = {
    "لینک": "links",
    "عکس": "photo",
    "ویدیو": "video",
    "صوت": "audio",
    "ویس": "voice",
    "استیکر": "stickers",
    "فایل": "document",
    "آرشیو": "archive",
    "اجرایی": "executable",
    "فونت": "font",
    "نظرسنجی": "polls",
    "کانتکت": "contacts",
    "لوکیشن": "locations",
    "فوروارد": "forwarded"
}
default_locks = {v: False for v in locks_fa.values()}

def load_data() -> Dict:
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_data(data: Dict):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# ذخیره آمار کاربران و گروه‌ها
STATS_FILE = "bot_stats.json"

def load_stats() -> Dict:
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"users": [], "groups": []}

def save_stats(stats: Dict):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=4)

# تابع دانلود و ارسال عکس
async def download_and_send_image(bot: Robot, chat_id: int, image_url: str, caption: str, reply_to_message_id: int = None):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status == 200:
                    # ایجاد فایل موقت
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as temp_file:
                        temp_file.write(await resp.read())
                        temp_path = temp_file.name
                    
                    try:
                        # ارسال عکس
                        await bot.send_file(
                            chat_id=chat_id,
                            path=temp_path,
                            caption=caption,
                            file_name="profile.jpg",
                            reply_to_message_id=reply_to_message_id
                        )
                    finally:
                        # حذف فایل موقت
                        if os.path.exists(temp_path):
                            os.unlink(temp_path)
                else:
                    return False
    except Exception as e:
        print(f"Error downloading/sending image: {e}")
        return False
    return True

data = load_data()
stats = load_stats()

# --- کاربران و گروه‌ها ---
users_set: Set[int] = set(stats.get("users", []))
groups_set: Set[int] = set(stats.get("groups", []))

# ذخیره context هوش مصنوعی برای هر کاربر
ai_context = {}

@bot.on_message(filters=filters.text_equals("/start"))
async def start_pm(_: Robot, message: Message):
    users_set.add(message.sender_id)
    
    # ذخیره آمار به‌روزرسانی شده
    stats["users"] = list(users_set)
    save_stats(stats)
    
    # شمارش صحیح گروه‌های فعال
    active_groups = len(groups_set)
    active_users = len(users_set)
    
    await message.reply(f"""✨ سلام! 👋
📊 گروه‌های فعال: {active_groups}
👥 کاربران: {active_users}
من یه ربات مدیریت و سرگرمی‌ام؛
می‌تونی منو به گروهت اضافه کنی تا هم نظم بده، هم حال‌و‌هوا عوض کنه 🎮💬
یادت نره منو ادمین کنی ! 💙🖐""")


@bot.on_message_group(filters=filters.text_equals("تنظیم ادمین"))
async def set_admin(_: Robot, message: Message):
    chat_id = message.chat_id
    chat_data = data.get(chat_id, {"locks": default_locks.copy(), "talker": False})
    if "admin" not in chat_data:
        chat_data["admin"] = message.sender_id
        data[chat_id] = chat_data
        save_data(data)
        await message.reply("✅ شما به عنوان ادمین گروه انتخاب شدید!")
    else:
        await message.reply("⚠️ ادمین قبلی هنوز فعال است!")

# شمارش کاربران در هر گروه
@bot.on_message_group()
async def track_users_in_groups(bot: Robot, message: Message):
    # اضافه کردن کاربر به لیست کاربران فعال
    users_set.add(message.sender_id)
    # اضافه کردن گروه به لیست گروه‌های فعال
    groups_set.add(message.chat_id)
    
    # ذخیره آمار به‌روزرسانی شده
    stats["users"] = list(users_set)
    stats["groups"] = list(groups_set)
    save_stats(stats)

@bot.on_message_group(filters=filters.text_equals("حذف ادمین"))
async def remove_admin(_: Robot, message: Message):
    chat_id = message.chat_id
    chat_data = data.get(chat_id)
    if not chat_data or "admin" not in chat_data:
        await message.reply("⚠️ هیچ ادمینی برای گروه تنظیم نشده است!")
        return
    if message.sender_id != chat_data["admin"]:
        await message.reply("❌ فقط ادمین فعلی می‌تواند این کار را انجام دهد!")
        return
    del chat_data["admin"]
    data[chat_id] = chat_data
    save_data(data)
    await message.reply("✅ ادمین گروه با موفقیت حذف شد!")

@bot.on_message_group(
    filters=(filters.text_equals("راهنما") |
             filters.is_command.start |
             filters.is_command.help |
             filters.is_command.Start |
             filters.is_command.bot)
)
async def help_command(_: Robot, message: Message):
    help_text = """📌 راهنمای مدیریت گروه بلایرا 📌

✨ وضعیت قفل‌ها: وضعیت
🔒 قفل کردن: قفل <نام>
🔓 باز کردن قفل: باز <نام>
🗣 سخنگو: سخنگو روشن / خاموش
🤖 بلایرا <سؤال> — پرسش از هوش مصنوعی بلایرا
🎨 فونت <text> — تبدیل متن انگلیسی به فونت
🔊 بگو <متن> — تبدیل متن به صدا
📸 پروفایل — پروفایل رندوم
😂 جوک | 🎭 دیالوگ | 💎 فاز | 🚀 انگیزشی | 📝 بیو

🔹 قفل‌ها:
لینک، عکس، ویدیو، صوت، ویس، استیکر، فایل، آرشیو، اجرایی، فونت، نظرسنجی، کانتکت، لوکیشن، فوروارد
⚠️ فقط ادمین می‌تونه قفل‌ها و سخنگو رو تغییر بده.

💙 پشتیبانی: @KooroshXDev
📢 کانال ما: @BlyraNews
💰 حمایت از ما: https://daramet.com/BlueAi"""
    await message.reply(help_text)

@bot.on_message_group()
async def lock_commands(bot: Robot, message: Message):
    chat_id = message.chat_id
    chat_data = data.get(chat_id, {"locks": default_locks.copy(), "talker": False})
    admin_id = chat_data.get("admin")
    if message.sender_id != admin_id:
        return

    text = (message.text or "").strip()

    if text == "وضعیت":
        status_text = "📌 وضعیت قفل‌های گروه 📌\n\n"
        for fa_name, key in locks_fa.items():
            status_text += f"🔹 {fa_name}: {'🔒 بسته' if chat_data['locks'].get(key) else '🔓 باز'}\n"
        status_text += f"🔹 سخنگو: {'✅ روشن' if chat_data.get('talker') else '❌ خاموش'}\n"
        status_text += "\n✨ برای قفل کردن: قفل <نام قفل>\n✨ برای باز کردن: باز <نام قفل>"
        await message.reply(status_text)
        return

    if text == "سخنگو روشن":
        chat_data["talker"] = True
        data[chat_id] = chat_data
        save_data(data)
        await message.reply("✅ سخنگو روشن شد!")
        return
    elif text == "سخنگو خاموش":
        chat_data["talker"] = False
        data[chat_id] = chat_data
        save_data(data)
        await message.reply("❌ سخنگو خاموش شد!")
        return

    for fa_name, key in locks_fa.items():
        if text.startswith(f"قفل {fa_name}"):
            chat_data["locks"][key] = True
            data[chat_id] = chat_data
            save_data(data)
            await message.reply(f"🔒 {fa_name} با موفقیت قفل شد!")
            return
        elif text.startswith(f"باز {fa_name}"):
            chat_data["locks"][key] = False
            data[chat_id] = chat_data
            save_data(data)
            await message.reply(f"🔓 {fa_name} با موفقیت باز شد!")
            return

@bot.on_message_group()
async def font_handler(bot: Robot, message: Message):
    if not message.text:
        return
    text = message.text.strip()
    if text.startswith("فونت "):
        font_text = text[5:].strip()
        if not font_text:
            await message.reply("❌ لطفاً متن انگلیسی خود را بعد از 'فونت' بنویسید!")
            return
        if not all(c.isascii() or c.isspace() for c in font_text):
             await message.reply("❌ لطفاً فقط متن انگلیسی وارد کنید!")
             return
        try:
            async with aiohttp.ClientSession() as session:
                encoded_text = urllib.parse.quote(font_text)
                url = f"https://api.codebazan.ir/font/?text={encoded_text}"
                timeout = aiohttp.ClientTimeout(total=10)
                async with session.get(url, timeout=timeout) as resp:
                    if resp.status == 200:
                        result = await resp.text()
                        await message.reply(result)
                    else:
                        await message.reply(f"❌ خطا در ارتباط با سرویس فونت! (کد: {resp.status})")
        except Exception as e:
            await message.reply(f"❌ خطا در دریافت فونت! ({str(e)})")

@bot.on_message_group()
async def tts_handler(bot: Robot, message: Message):
    if not message.text:
        return
    text = message.text.strip()
    if text.startswith("بگو "):
        tts_text = text[4:].strip()
        if not tts_text:
            await message.reply("❌ لطفاً متن خود را بعد از 'بگو' بنویسید!")
            return
        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    "gender": "woman",
                    "text": tts_text,
                    "token": "vns6d7zuvqnqphp:ETuKaiHewryrKvQvsIh5"
                }
                timeout = aiohttp.ClientTimeout(total=15)
                async with session.get("https://api.majidapi.ir/tts", params=params, timeout=timeout) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        if not result.get("result"):
                            await message.reply(f"❌ API خطا داد: {result}")
                            return
                        audio_url = result.get("result", "")
                        if audio_url and audio_url.startswith("http"):
                            try:
                                await bot.send_file(
                                    chat_id=message.chat_id,
                                    path=audio_url,
                                    caption=f"🔊 {tts_text}",
                                    file_name="audio.mp3",
                                    reply_to_message_id=message.message_id
                                )
                            except:
                                await message.reply(f"🔊 {tts_text}\n\n📎 فایل صوتی: {audio_url}")
                        else:
                            await message.reply("❌ URL فایل صوتی نامعتبر است!")
                    else:
                        await message.reply(f"❌ خطا در ارتباط با سرویس TTS! (کد: {resp.status})")
        except Exception as e:
            await message.reply(f"❌ خطا در دریافت فایل صوتی! ({str(e)})")

@bot.on_message_group()
async def profile_handler(bot: Robot, message: Message):
    if not message.text:
        return
    text = message.text.strip()
    if text == "پروفایل":
        try:
            async with aiohttp.ClientSession() as session:
                # تلاش اول: API اصلی
                params = {
                    "action": "random",
                    "token": "vns6d7zuvqnqphp:ETuKaiHewryrKvQvsIh5"
                }
                timeout = aiohttp.ClientTimeout(total=10)
                
                try:
                    async with session.get("https://api.majidapi.ir/fun/profile", params=params, timeout=timeout) as resp:
                        if resp.status == 200:
                            result = await resp.json()
                            print(f"Profile API Response: {result}")  # برای دیباگ
                            
                            # بررسی ساختارهای مختلف پاسخ API
                            profile_data = None
                            if result.get("status") == 200 and result.get("result"):
                                profile_data = result["result"]
                            elif result.get("result"):  # اگر status نباشد
                                profile_data = result["result"]
                            elif isinstance(result, dict) and any(key in result for key in ["text", "content", "profile"]):
                                profile_data = result
                            
                            if profile_data:
                                profile_text = ""
                                
                                # استخراج متن پروفایل
                                text_content = (profile_data.get('text') or 
                                              profile_data.get('content') or 
                                              profile_data.get('profile') or 
                                              profile_data.get('description', ''))
                                
                                if text_content:
                                    profile_text += f"🌊 {text_content}\n\n"
                                
                                # استخراج تگ‌ها
                                tags = profile_data.get('tags', '')
                                if tags:
                                    profile_text += f"🏷️ {tags}\n\n"
                                
                                # استخراج دسته‌بندی
                                category = profile_data.get('category', '')
                                if category:
                                    profile_text += f"📂 دسته‌بندی: {category}"
                                
                                # اگر هیچ محتوایی پیدا نشد، پیام پیش‌فرض
                                if not profile_text.strip():
                                    profile_text = "🌊 پروفایل زیبا برای شما:\n\n✨ زندگی زیباست، از آن لذت ببر! ✨"
                                
                                # ارسال تصویر اگر وجود داشت
                                image_url = profile_data.get('image', '')
                                if image_url and image_url.startswith("http"):
                                    success = await download_and_send_image(
                                        bot=bot,
                                        chat_id=message.chat_id,
                                        image_url=image_url,
                                        caption=profile_text,
                                        reply_to_message_id=message.message_id
                                    )
                                    if success:
                                        return
                                
                                await message.reply(profile_text)
                                return
                except Exception as api_error:
                    print(f"Main API error: {api_error}")
                
                # تلاش دوم: API جایگزین
                try:
                    async with session.get("https://api.codebazan.ir/profile", timeout=timeout) as resp:
                        if resp.status == 200:
                            result = await resp.text()
                            if result.strip():
                                profile_text = f"🌊 {result.strip()}\n\n✨ پروفایل زیبا برای شما!"
                                await message.reply(profile_text)
                                return
                except Exception as alt_error:
                    print(f"Alternative API error: {alt_error}")
                
                # اگر همه APIها شکست خوردند، از پروفایل پیش‌فرض استفاده کن
                profile_text = "🌊 پروفایل زیبا برای شما:\n\n✨ زندگی زیباست، از آن لذت ببر! ✨"
                await message.reply(profile_text)
                
        except Exception as e:
            # در صورت خطای کلی، از پروفایل پیش‌فرض استفاده کن
            profile_text = "🌊 پروفایل زیبا برای شما:\n\n✨ زندگی زیباست، از آن لذت ببر! ✨"
            await message.reply(profile_text)

@bot.on_message_group()
async def joke_handler(bot: Robot, message: Message):
    if not message.text:
        return
    text = message.text.strip()
    if text == "جوک":
        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    "token": "vns6d7zuvqnqphp:ETuKaiHewryrKvQvsIh5"
                }
                timeout = aiohttp.ClientTimeout(total=10)
                async with session.get("https://api.majidapi.ir/fun/joke", params=params, timeout=timeout) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        if result.get("status") == 200 and result.get("result"):
                            joke_text = result["result"]
                            formatted_joke = f"😂 جوک بامزه:\n\n{joke_text}\n\n😄 امیدوارم خوشت اومده باشه!"
                            await message.reply(formatted_joke)
                        else:
                            await message.reply("❌ خطا در دریافت جوک!")
                    else:
                        await message.reply("❌ خطا در ارتباط با سرویس جوک!")
        except Exception as e:
            await message.reply("❌ خطا در دریافت جوک!")

@bot.on_message_group()
async def dialog_handler(bot: Robot, message: Message):
    if not message.text:
        return
    text = message.text.strip()
    if text == "دیالوگ":
        try:
            async with aiohttp.ClientSession() as session:
                params = {"token": "vns6d7zuvqnqphp:ETuKaiHewryrKvQvsIh5"}
                timeout = aiohttp.ClientTimeout(total=10)
                async with session.get("https://api.majidapi.ir/fun/dialog", params=params, timeout=timeout) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        if result.get("status") == 200 and result.get("result"):
                            dialog_text = result["result"]
                            if len(dialog_text.strip()) > 20:
                                formatted_dialog = f"🎭 دیالوگ :\n\n{dialog_text}\n\n✨ امیدوارم لذت برده باشی!"
                                await message.reply(formatted_dialog)
                            else:
                                await message.reply("🔄 در حال دریافت دیالوگ بهتر...")
                                async with session.get("https://api.majidapi.ir/fun/dialog", params=params, timeout=timeout) as retry_resp:
                                    if retry_resp.status == 200:
                                        retry_result = await retry_resp.json()
                                        if retry_result.get("status") == 200 and retry_result.get("result"):
                                            retry_dialog = retry_result["result"]
                                            if len(retry_dialog.strip()) > 20:
                                                formatted_dialog = f"🎭 دیالوگ :\n\n{retry_dialog}\n\n✨ امیدوارم لذت برده باشی!"
                                                await message.reply(formatted_dialog)
                                            else:
                                                await message.reply("❌ متأسفانه دیالوگ مناسبی یافت نشد!")
                        else:
                            await message.reply("❌ خطا در دریافت دیالوگ!")
                    else:
                        await message.reply("❌ خطا در ارتباط با سرویس دیالوگ!")
        except Exception as e:
            await message.reply("❌ خطا در دریافت دیالوگ!")

@bot.on_message_group()
async def faz_handler(bot: Robot, message: Message):
    if not message.text:
        return
    text = message.text.strip()
    if text == "فاز":
        try:
            async with aiohttp.ClientSession() as session:
                params = {"token": "vns6d7zuvqnqphp:ETuKaiHewryrKvQvsIh5"}
                timeout = aiohttp.ClientTimeout(total=10)
                async with session.get("https://api.majidapi.ir/fun/fazsangin", params=params, timeout=timeout) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        if result.get("status") == 200 and result.get("result"):
                            faz_text = result["result"]
                            formatted_faz = f"💎 فاز :\n\n{faz_text}\n\n🔥 این فاز رو نگه دار!"
                            await message.reply(formatted_faz)
                        else:
                            await message.reply("❌ خطا در دریافت فاز!")
                    else:
                        await message.reply("❌ خطا در ارتباط با سرویس فاز!")
        except Exception as e:
            await message.reply("❌ خطا در دریافت فاز!")

@bot.on_message_group()
async def motivation_handler(bot: Robot, message: Message):
    if not message.text:
        return
    text = message.text.strip()
    if text == "انگیزشی":
        try:
            async with aiohttp.ClientSession() as session:
                params = {"token": "vns6d7zuvqnqphp:ETuKaiHewryrKvQvsIh5"}
                timeout = aiohttp.ClientTimeout(total=10)
                async with session.get("https://api.majidapi.ir/fun/angizeshi", params=params, timeout=timeout) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        if result.get("status") == 200 and result.get("result"):
                            motivation_text = result["result"]
                            formatted_motivation = f"🚀 جمله انگیزشی:\n\n{motivation_text}\n\n💪 تو می‌تونی!"
                            await message.reply(formatted_motivation)
                        else:
                            await message.reply("❌ خطا در دریافت جمله انگیزشی!")
                    else:
                        await message.reply("❌ خطا در ارتباط با سرویس انگیزشی!")
        except Exception as e:
            await message.reply("❌ خطا در دریافت جمله انگیزشی!")

@bot.on_message_group()
async def bio_handler(bot: Robot, message: Message):
    if not message.text:
        return
    text = message.text.strip()
    if text == "بیو":
        import random
        api_choice = random.choice([1, 2])
        try:
            async with aiohttp.ClientSession() as session:
                if api_choice == 1:
                    params = {"token": "vns6d7zuvqnqphp:ETuKaiHewryrKvQvsIh5"}
                    timeout = aiohttp.ClientTimeout(total=10)
                    async with session.get("https://api.majidapi.ir/fun/bio", params=params, timeout=timeout) as resp:
                        if resp.status == 200:
                            result = await resp.json()
                            if result.get("status") == 200 and result.get("result"):
                                bio_text = result["result"]
                                formatted_bio = f"📝 بیو :\n\n{bio_text}\n\n✨ از این بیو استفاده کن!"
                                await message.reply(formatted_bio)
                                return
                else:
                    timeout = aiohttp.ClientTimeout(total=10)
                    async with session.get("https://api.codebazan.ir/bio", timeout=timeout) as resp:
                        if resp.status == 200:
                            bio_text = await resp.text()
                            if bio_text.strip():
                                formatted_bio = f"📝 بیو :\n\n{bio_text.strip()}\n\n✨ از این بیو استفاده کن!"
                                await message.reply(formatted_bio)
                                return
                await message.reply("❌ خطا در دریافت بیو!")
        except Exception as e:
            await message.reply("❌ خطا در دریافت بیو!")

@bot.on_message_group()
async def blyra_handler(bot: Robot, message: Message):
    if not message.text:
        return
    
    text = message.text.strip()
    
    # بررسی دستور بلایرا
    if text.startswith("بلایرا"):
        question = text[6:].strip()  # حذف "بلایرا" از ابتدای متن
        if not question:
            await message.reply("سلام عزیزم! 😊 چطور می‌تونم کمکت کنم؟")
            return
        
        user_id = message.sender_id
        
        # دریافت تاریخچه مکالمه کاربر (آخرین 3 پیام)
        conversation_history = ai_context.get(user_id, [])
        
        # اضافه کردن سوال جدید به تاریخچه
        conversation_history.append(f"کاربر: {question}")
        
        # محدود کردن تاریخچه به آخرین 3 پیام
        if len(conversation_history) > 6:  # 3 سوال + 3 جواب
            conversation_history = conversation_history[-6:]
        
        # ساخت متن برای API
        context_text = "\n".join(conversation_history[-4:]) if len(conversation_history) > 4 else "\n".join(conversation_history)
        
        try:
            # شخصیت بلایرا - باحال و دوستانه
            blyra_personality = """تو بلایرا هستی؛ دستیار حرفه‌ای ساخته‌شده توسط کوروش طاهری برای کمک هوشمندانه در گفتگوها.
سازنده‌ات @KooroshXDev است و با خلاقیت خودش تو را ساخته.
شخصیت تو مهربان ولی کنترل‌شده است،  از ایموجی زیاد در همه پیام‌ها استفاده کن.
اگر کاربر سلام کرد، سلام کن؛ در غیر این صورت الکی سلام نکن!
پاسخ‌ها باید واقعی، دقیق و فنی باشند، نه تعریف یا حرف‌های شاعرانه.
قانون: تخیلی یا اغراق‌آمی"""
            
            # اضافه کردن شخصیت به سوال
            enhanced_question = f"{blyra_personality}\n\nسوال کاربر: {question}"
            
            # فراخوانی API واقعی
            async with aiohttp.ClientSession() as session:
                api_url = "https://api.majidapi.ir/gpt/3"
                params = {
                    "q": enhanced_question,
                    "token": "vns6d7zuvqnqphp:ETuKaiHewryrKvQvsIh5"
                }
                timeout = aiohttp.ClientTimeout(total=15)
                
                async with session.get(api_url, params=params, timeout=timeout) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        if result.get("status") == 200 and result.get("result"):
                            response = result["result"]
                            
                            # بررسی سوالات خاص و جواب کوتاه
                            question_lower = question.lower()
                            if "سازنده" in question_lower and "کی" in question_lower:
                                response = "سازندم @koorosh_nn هست 😊"
                            elif "سازنده" in question_lower:
                                response = "@koorosh_nn 😊"
                            elif "اسم" in question_lower and "تو" in question_lower:
                                response = "من بلایرا هستم! 😊"
                            
                            # اضافه کردن جواب به تاریخچه
                            conversation_history.append(f"بلایرا: {response}")
                            
                            # ذخیره تاریخچه
                            ai_context[user_id] = conversation_history
                            
                            # ارسال پاسخ با استیکر
                            await message.reply(response)
                            
                            # انتخاب استیکر مرتبط با موضوع

                            
                        else:
                            await message.reply("اوه! یه مشکلی پیش اومده 😅")
                    else:
                        await message.reply(f"خطا در ارتباط با سرویس! کد: {resp.status}")
                        
        except Exception as e:
            print(f"Blyra API Error: {e}")
            await message.reply("متأسفانه الان نمی‌تونم جواب بدم 😔")

@bot.on_message_group()
async def challenge_handler(bot: Robot, message: Message):
    # بررسی اینکه پیام متن داشته باشه
    if not message.text:
        return

    text = message.text.strip()

    # بررسی دستور چالش
    if text == "چالش":
        try:
            async with aiohttp.ClientSession() as session:
                params = {"token": "vns6d7zuvqnqphp:ETuKaiHewryrKvQvsIh5"}
                timeout = aiohttp.ClientTimeout(total=15)
                # استفاده از URL جدید: https://api.mehdi-api.ir/api/chales
                async with session.get("https://api.mehdi-api.ir/api/chales", params=params, timeout=timeout) as resp:
                    if resp.status == 200:
                        result = await resp.json()
                        
                        # بر اساس ساختار احتمالی APIهای مشابه، خروجی را بررسی می‌کنیم
                        challenge_content = result.get("challenge") or result.get("text") or result.get("result")
                        image_url = result.get("image") or result.get("img")
                        
                        if challenge_content:
                            formatted_challenge = f"⚔️ چالش :\n\n{challenge_content}\n\n🔥 این چالش رو انجام بده!"
                            
                            if image_url and image_url.startswith("http"):
                                success = await download_and_send_image(
                                    bot=bot,
                                    chat_id=message.chat_id,
                                    image_url=image_url,
                                    caption=formatted_challenge,
                                    reply_to_message_id=message.message_id
                                )
                                if not success:
                                    await message.reply(formatted_challenge)
                            else:
                                await message.reply(formatted_challenge)
                        else:
                            await message.reply("❌ خطا در دریافت محتوای چالش!")
                    else:
                        await message.reply(f"❌ خطا در ارتباط با سرویس چالش! (کد: {resp.status})")
        except Exception as e:
            await message.reply(f"❌ خطا در دریافت چالش! ({str(e)})")

@bot.on_message_group()
async def pin_command_handler(bot: Robot, message: Message):
    text = (message.text or "").strip()
    chat_id = str(message.chat_id)
    chat_data = data.get(chat_id, {})
    admin_id = chat_data.get("admin")

    if text == "سنجاق" and message.sender_id == admin_id:
        if not message.reply_to_message:
            await message.reply("❌ لطفاً روی پیامی ریپلای کنید تا سنجاق شود!")
            return

        target_msg_id = str(message.reply_to_message.message_id)

        try:
            # 🔁 این تاخیر کوچک باعث می‌شه روبکا واقعاً پین رو اعمال کنه
            await asyncio.sleep(0.3)
            result = await bot.pin_chat_message(chat_id, target_msg_id)
            if result:
                await message.reply("📌 پیام با موفقیت سنجاق شد!")
            else:
                await message.reply("⚠️ متأسفانه سنجاق انجام نشد (احتمالاً دسترسی محدود است).")
        except Exception as e:
            await message.reply(f"❌ خطا در اجرای سنجاق: {e}")

@bot.on_message_group()
async def group_message_handler(bot: Robot, message: Message):
    chat_id = message.chat_id
    chat_data = data.get(chat_id)
    if not chat_data:
        return

    admin_id = chat_data.get("admin")
    
    locks = chat_data.get("locks", default_locks)
    
    # اگر ادمین ربات است، فقط سخنگو را چک کن (قفل‌ها را اعمال نکن)
    if message.sender_id == admin_id:
        # فقط سخنگو را برای ادمین فعال کن
        if chat_data.get("talker"):
            text = message.text or ""
            if text:
                async with aiohttp.ClientSession() as session:
                    try:
                        async with session.get(f"https://api.rubka.ir/ans/?text={text}") as resp:
                            if resp.status == 200:
                                result = await resp.json()
                                response = result.get("response")
                                if response:
                                    await message.reply(response)
                    except Exception:
                        pass
        return

    # چک کردن قفل‌های عمومی
    checks = {
        "links": "has_link",
        "forwarded": "is_forwarded"
    }
    for key, attr in checks.items():
        if getattr(message, attr, None) and locks.get(key):
            await message.delete()
            return
            
    # چک کردن فایل‌ها و رسانه‌ها بر اساس قفل‌های تعریف شده
    if hasattr(message, 'photo') and message.photo and locks.get("photo"):
        await message.delete()
        return
    if hasattr(message, 'video') and message.video and locks.get("video"):
        await message.delete()
        return
    if hasattr(message, 'audio') and message.audio and locks.get("audio"):
        await message.delete()
        return
    if hasattr(message, 'voice') and message.voice and locks.get("voice"):
        await message.delete()
        return
    if hasattr(message, 'sticker') and message.sticker and locks.get("stickers"):
        await message.delete()
        return
    if hasattr(message, 'file') and message.file and locks.get("file") and not (hasattr(message, 'photo') and message.photo) and not (hasattr(message, 'video') and message.video): # چک فایل کلی
        await message.delete()
        return
    if hasattr(message, 'poll') and message.poll and locks.get("polls"):
        await message.delete()
        return
    if hasattr(message, 'location') and (message.location or message.live_location) and locks.get("locations"):
        await message.delete()
        return


    if chat_data.get("talker"):
        text = message.text or ""
        if text:
            async with aiohttp.ClientSession() as session:
                try:
                    async with session.get(f"https://api.rubka.ir/ans/?text={text}") as resp:
                        if resp.status == 200:
                            result = await resp.json()
                            response = result.get("response")
                            if response:
                                await message.reply(response)
                except Exception:
                    pass

try:
    asyncio.run(bot.run(sleep_time=0.1))
except ModuleNotFoundError as e:
    print(f"Error: {e}. Please ensure all required modules like 'rubka' are installed.")
except KeyboardInterrupt:
    print("Bot stopped by user.")
except Exception as e:
    print(f"An unexpected error occurred during bot run: {e}")

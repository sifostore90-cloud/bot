import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

# التوكن الخاص بك
TOKEN = "8814683513:AAGvhgFndYcWWQD2pBKml_q_JSTQf32k5LU"

# 🌐 روابط الفويسات المباشرة المرفوعة على Catbox
VOICE_URL_1 = "https://files.catbox.moe/ysdnml.mp3"
VOICE_URL_2 = "https://files.catbox.moe/29zscy.mp3"

# قاموس لتتبع خطوة كل مستخدم
user_steps = {}

# مجموعة مؤقتة لمنع التداخل
active_sessions = set()

# خادم ويب وهمي لإبقاء الخدمة تعمل على ريندر
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"Bot is running smoothly!")

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    print(f"🌍 خادم الويب الوهمي يعمل على المنفذ: {port}")
    server.serve_forever()

async def handle_business_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.business_message:
        business_message = update.business_message
    elif update.edited_business_message:
        business_message = update.edited_business_message
    else:
        return

    chat_id = business_message.chat_id
    business_conn_id = business_message.business_connection_id

    current_step = user_steps.get(chat_id, 1)

    if current_step > 5:
        return

    if chat_id in active_sessions:
        return

    active_sessions.add(chat_id)
    print(f"👤 مستخدم {chat_id} أرسل رسالة ➡️ تشغيل الخطوة رقم [{current_step}]")

    try:
        if current_step == 1:
            await context.bot.send_chat_action(chat_id=chat_id, action="record_voice", business_connection_id=business_conn_id)
            await asyncio.sleep(5)
            await context.bot.send_voice(chat_id=chat_id, voice=VOICE_URL_1, business_connection_id=business_conn_id)
            print(f"✅ تم إرسال: الخطوة 1 (الفويس الأول) 🎙️")
            user_steps[chat_id] = 2

        elif current_step == 2:
            await asyncio.sleep(15)
            await context.bot.send_chat_action(chat_id=chat_id, action="typing", business_connection_id=business_conn_id)
            await asyncio.sleep(2)
            msg1 = "تريد تشوف رماناتي ولخوخه مالتي والجنطه شكلك تسوي واذا عاندتني انطيك بلوك"
            await context.bot.send_message(chat_id=chat_id, text=msg1, business_connection_id=business_conn_id)
            print(f"✅ تم إرسال: الخطوة 2 (الرسالة النصية الأولى) 💬")
            user_steps[chat_id] = 3

        elif current_step == 3:
            await asyncio.sleep(15)
            await context.bot.send_chat_action(chat_id=chat_id, action="record_voice", business_connection_id=business_conn_id)
            await asyncio.sleep(3)
            await context.bot.send_voice(chat_id=chat_id, voice=VOICE_URL_2, business_connection_id=business_conn_id)
            print(f"✅ تم إرسال: الخطوة 3 (الفويس الثاني) 🎙️")
            user_steps[chat_id] = 4

        elif current_step == 4:
            await asyncio.sleep(15)
            await context.bot.send_chat_action(chat_id=chat_id, action="typing", business_connection_id=business_conn_id)
            await asyncio.sleep(2)
            msg2 = "https://linksbird.co/a/21fb2xqm"
            await context.bot.send_message(chat_id=chat_id, text=msg2, business_connection_id=business_conn_id)
            print(f"✅ تم إرسال: الخطوة 4 (رابط الموقع) 🔗")
            user_steps[chat_id] = 5

        elif current_step == 5:
            await asyncio.sleep(15)
            await context.bot.send_chat_action(chat_id=chat_id, action="typing", business_connection_id=business_conn_id)
            await asyncio.sleep(2)
            msg3 = "حمل هذا التطبيق وراسلني يوزري داخل التطبيق 👉👉\n37454612"
            await context.bot.send_message(chat_id=chat_id, text=msg3, business_connection_id=business_conn_id)
            print(f"🔒 تم إرسال: الخطوة 5 النهائية وقفل الرد للأبد!")
            user_steps[chat_id] = 6

    except Exception as e:
        print(f"⚠️ حدث خطأ أثناء تشغيل خطوة البوت: {e}")
    
    finally:
        if chat_id in active_sessions:
            active_sessions.remove(chat_id)

def main():
    # تشغيل خادم الويب في الخلفية لتجنب إغلاق ريندر للخدمة
    threading.Thread(target=run_health_server, daemon=True).start()

    application = Application.builder().token(TOKEN).build()
    application.add_handler(MessageHandler(filters.ALL, handle_business_message))
    print("🚀 البوت شغال بنظام الرد خطوة بخطوة...")
    application.run_polling()

if __name__ == '__main__':
    main()
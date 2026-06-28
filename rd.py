import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters

# التوكن الخاص بك
TOKEN = "8814683513:AAGvhgFndYcWWQD2pBKml_q_JSTQf32k5LU"

# 🌐 روابط الفويسات المباشرة المرفوعة على Catbox
VOICE_URL_1 = "https://files.catbox.moe/ysdnml.mp3"
VOICE_URL_2 = "https://files.catbox.moe/29zscy.mp3"

# قاموس لتتبع خطوة كل مستخدم (تبدأ من الخطوة 1 وتنتهي بقفل الرد بعد الخطوة 5)
user_steps = {}

# مجموعة مؤقتة لمنع التداخل إذا ضغط المستخدم بسرعة أثناء كتابة البوت
active_sessions = set()

async def handle_business_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.business_message:
        business_message = update.business_message
    elif update.edited_business_message:
        business_message = update.edited_business_message
    else:
        return

    chat_id = business_message.chat_id
    business_conn_id = business_message.business_connection_id

    # معرفة الخطوة الحالية للمستخدم (إذا كانت أول رسالة له تبدأ من 1)
    current_step = user_steps.get(chat_id, 1)

    # 🛑 إذا أكمل المستخدم الخطوات الـ 5 كاملة، يتم تجاهله وللأبد
    if current_step > 5:
        return

    # منع التداخل أثناء معالجة الرسالة الحالية
    if chat_id in active_sessions:
        return

    active_sessions.add(chat_id)
    print(f"👤 مستخدم {chat_id} أرسل رسالة ➡️ تشغيل الخطوة رقم [{current_step}]")

    try:
        # ====================================================
        # الخطوة 1: الفويس الأول (رداً على أول رسالة للمستخدم)
        # ====================================================
        if current_step == 1:
            await context.bot.send_chat_action(chat_id=chat_id, action="record_voice", business_connection_id=business_conn_id)
            await asyncio.sleep(5) # الانتظار قبل الرد الأولي
            await context.bot.send_voice(chat_id=chat_id, voice=VOICE_URL_1, business_connection_id=business_conn_id)
            print(f"✅ تم إرسال: الخطوة 1 (الفويس الأول) 🎙️")
            user_steps[chat_id] = 2 # الانتقال للخطوة التالية عند رسالته القادمة

        # ====================================================
        # الخطوة 2: الرسالة النصية الأولى (رداً على رسالته الثانية)
        # ====================================================
        elif current_step == 2:
            await asyncio.sleep(15) # فارق 15 ثانية بين الرسائل
            await context.bot.send_chat_action(chat_id=chat_id, action="typing", business_connection_id=business_conn_id)
            await asyncio.sleep(2)
            msg1 = "تريد تشوف رماناتي ولخوخه مالتي والجنطه شكلك تسوي واذا عاندتني انطيك بلوك"
            await context.bot.send_message(chat_id=chat_id, text=msg1, business_connection_id=business_conn_id)
            print(f"✅ تم إرسال: الخطوة 2 (الرسالة النصية الأولى) 💬")
            user_steps[chat_id] = 3

        # ====================================================
        # الخطوة 3: الفويس الثاني (رداً على رسالته الثالثة)
        # ====================================================
        elif current_step == 3:
            await asyncio.sleep(15)
            await context.bot.send_chat_action(chat_id=chat_id, action="record_voice", business_connection_id=business_conn_id)
            await asyncio.sleep(3)
            await context.bot.send_voice(chat_id=chat_id, voice=VOICE_URL_2, business_connection_id=business_conn_id)
            print(f"✅ تم إرسال: الخطوة 3 (الفويس الثاني) 🎙️")
            user_steps[chat_id] = 4

        # ====================================================
        # الخطوة 4: رابط الموقع المطور (رداً على رسالته الرابعة)
        # ====================================================
        elif current_step == 4:
            await asyncio.sleep(15)
            await context.bot.send_chat_action(chat_id=chat_id, action="typing", business_connection_id=business_conn_id)
            await asyncio.sleep(2)
            msg2 = "https://linksbird.co/a/21fb2xqm"
            await context.bot.send_message(chat_id=chat_id, text=msg2, business_connection_id=business_conn_id)
            print(f"✅ تم إرسال: الخطوة 4 (رابط الموقع) 🔗")
            user_steps[chat_id] = 5

        # ====================================================
        # الخطوة 5: الرسالة النهائية وقفل الرد (رداً على رسالته الخامسة)
        # ====================================================
        elif current_step == 5:
            await asyncio.sleep(15)
            await context.bot.send_chat_action(chat_id=chat_id, action="typing", business_connection_id=business_conn_id)
            await asyncio.sleep(2)
            msg3 = "حمل هذا التطبيق وراسلني يوزري داخل التطبيق 👉👉\n37454612"
            await context.bot.send_message(chat_id=chat_id, text=msg3, business_connection_id=business_conn_id)
            print(f"🔒 تم إرسال: الخطوة 5 النهائية وقفل الرد للأبد!")
            user_steps[chat_id] = 6 # جعل الـ step أكبر من 5 لكي يقفل للأبد

    except Exception as e:
        print(f"⚠️ حدث خطأ أثناء تشغيل خطوة البوت: {e}")
    
    finally:
        if chat_id in active_sessions:
            active_sessions.remove(chat_id)

def main():
    application = Application.builder().token(TOKEN).build()
    application.add_handler(MessageHandler(filters.ALL, handle_business_message))
    print("🚀 البوت شغال بنظام الرد خطوة بخطوة مع كل رسالة جديدة يرسلها المستخدم...")
    application.run_polling()

if __name__ == '__main__':
    main()
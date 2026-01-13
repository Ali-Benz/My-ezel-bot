import telebot
import random
import time
from datetime import datetime, timedelta

# --- الإعدادات الأساسية ---
TOKEN = "8371157724:AAFXdxwBHPvAQBeyMQMl3Fe0fOv9MKEemqw"
MY_ID = 5557563223

bot = telebot.TeleBot(TOKEN)

# قواعد بيانات بسيطة (يفضل مستقبلاً استخدام SQL)
users = {}
admins = []
owners = [MY_ID]
banned_users = []
muted_users = []
last_reset_time = datetime.now()

def check(uid):
    if uid not in users:
        users[uid] = {'pts': 100, 'time_r': 0, 'time_b': 0, 'time_s': 0, 'job': 'عاطل'}

@bot.message_handler(func=lambda m: True)
def handle_msg(m):
    uid = m.from_user.id
    check(uid)
    txt = m.text
    
    # التحقق من الحظر والكتم
    if uid in banned_users: return
    if uid in muted_users:
        if txt in ["كتم", "حظر"]: pass # للسماح للمدراء بالتعامل
        else: return

    # --- 1. نظام التوب (أغنى 10) ---
    if txt == "توب":
        top_users = sorted(users.items(), key=lambda x: x[1]['pts'], reverse=True)[:10]
        msg = "🏆 قائمة الأغنياء:\n"
        for i, (user_id, data) in enumerate(top_users, 1):
            msg += f"{i} - {user_id}: {data['pts']} نقطة\n"
        bot.reply_to(m, msg)

    # --- 2. نظام الزرف (السرقة) ---
    if txt == "زرف" and m.reply_to_message:
        victim_id = m.reply_to_message.from_user.id
        check(victim_id)
        now = time.time()
        
        if now - users[uid]['time_s'] < 300: # كل 5 دقائق
            bot.reply_to(m, "انتظر شوية، ايدك تعبت من السرقة!")
            return
            
        if users[victim_id]['pts'] < 1000:
            bot.reply_to(m, "هذا خطية ما عنده فلوس تفتح النفس!")
            return

        stolen_money = random.randint(500, 5000)
        users[uid]['pts'] += stolen_money
        users[victim_id]['pts'] -= stolen_money
        users[uid]['time_s'] = now
        bot.reply_to(m, f"عاش! زرفت من {victim_id} مبلغ {stolen_money} نقطة 😎")

    # --- 3. نظام الإدارة (الرفع والخفض) ---
    if m.reply_to_message:
        target_id = m.reply_to_message.from_user.id
        if txt == "رفع مالك" and uid == MY_ID:
            owners.append(target_id); bot.reply_to(m, "تم رفعه مالك بالبوت")
        if txt == "رفع ادمن" and uid in owners:
            admins.append(target_id); bot.reply_to(m, "تم رفعه ادمن")
        if txt == "حظر" and uid in admins:
            banned_users.append(target_id); bot.reply_to(m, "تم حظره من البوت")
        if txt == "كتم" and uid in admins:
            muted_users.append(target_id); bot.reply_to(m, "تم كتمه")
        if txt == "الغاء الحظر" and uid in admins:
            banned_users.remove(target_id); bot.reply_to(m, "تم رفع الحظر")

    # --- 4. تصفير النقاط (كل 7 أيام) ---
    global last_reset_time
    if datetime.now() - last_reset_time > timedelta(days=7):
        for u in users: users[u]['pts'] = 100
        last_reset_time = datetime.now()
        bot.send_message(m.chat.id, "📢 تنبيه: تم تصفير جميع النقاط للأسبوع الجديد!")

    # الأوامر الأساسية (راتب، بخشيش، حظ، الخ...) أضفها هنا كما في الكود السابق

bot.polling()

import telebot

# 🔑 ضع التوكن هنا بين علامتي التنصيص
TOKEN = "8283507053:AAFRc76387Y4hgEgRPRhNsY2BfNDW33_cP4"

bot = telebot.TeleBot(TOKEN)

# 📝 الأسئلة جاهزة
questions = [
    {
        'question': 'وفقًا للنص، ما هي السمة الرئيسية التي تميز المخترقين ذوي "القبعات البيضاء"؟',
        'options': [
            'يستهدفون المهاجمين الخبيثين الآخرين',
            'هم مبتدئون يستخدمون أدوات اختراق جاهزة',
            'يكتشفون الثغرات بإذن لأصحاب الأنظمة',
            'يخترقون لتحقيق أهداف سياسية'
        ],
        'correct': 2,
        'explain': 'هم "المخترقون الأخلاقيون" ويعملون قانونيًا'
    },
    {
        'question': 'ما هو الغرض الأساسي من كوكي الجلسة؟',
        'options': [
            'تعريف جلسة مستخدم معين',
            'تتبع نشاط المستخدم عبر مواقع',
            'تشفير الاتصال بين المتصفح والخادم',
            'تخزين تفضيلات المستخدم'
        ],
        'correct': 0,
        'explain': 'يعمل كبطاقة تعريف مؤقتة للجلسة'
    },
    {
        'question': 'في هجوم SQL، لماذا يستخدم المهاجم `\' OR 1=1`؟',
        'options': [
            'لإدخال مستخدم جديد',
            'لجعل الشرط صحيحًا دائمًا',
            'لإظهار رسائل الخطأ',
            'لحذف قاعدة البيانات'
        ],
        'correct': 1,
        'explain': 'يجعل الشرط WHERE صحيحًا لكل الصفوف'
    },
    {
        'question': 'أي منظمة تشتهر بقائمة "Top 10" لأمان الويب؟',
        'options': [
            'ENISA',
            'ISSA', 
            'NIST',
            'OWASP'
        ],
        'correct': 3,
        'explain': 'OWASP هي المنظمة الأشهر في أمان تطبيقات الويب'
    }
]

# 💾 لحفظ بيانات المستخدمين
user_data = {}

# 🏁 بدء الكويز
@bot.message_handler(commands=['start'])
def start_quiz(message):
    chat_id = message.chat.id
    user_data[chat_id] = {
        'score': 0,
        'current': 0,
        'answers': []
    }
    
    # إرسال رسالة ترحيب
    bot.send_message(
        chat_id,
        "🎯 **مرحبًا بك في كويز الأمن السيبراني!**\n\n"
        "❓ سأعرض عليك 4 أسئلة\n"
        "✅ اختر الإجابة الصحيحة\n"
        "📊 في النهاية سأعرض نتيجتك\n\n"
        "حظًا موفقًا! 🍀",
        parse_mode='Markdown'
    )
    
    # إرسال أول سؤال بعد 2 ثانية
    import time
    time.sleep(2)
    send_question(chat_id)

def send_question(chat_id):
    user = user_data[chat_id]
    current = user['current']
    
    # إذا انتهت الأسئلة
    if current >= len(questions):
        show_results(chat_id)
        return
    
    q = questions[current]
    
    # إنشاء الأزرار
    from telebot import types
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = []
    for i, option in enumerate(q['options']):
        buttons.append(
            types.InlineKeyboardButton(
                f"{chr(65+i)}. {option[:25]}{'...' if len(option) > 25 else ''}",
                callback_data=f"ans_{i}"
            )
        )
    
    # ترتيب الأزرار في صفين
    markup.add(buttons[0], buttons[1])
    markup.add(buttons[2], buttons[3])
    
    # إرسال السؤال
    bot.send_message(
        chat_id,
        f"**السؤال {current + 1} من {len(questions)}**\n\n"
        f"❓ {q['question']}",
        reply_markup=markup,
        parse_mode='Markdown'
    )

@bot.callback_query_handler(func=lambda call: True)
def handle_answer(call):
    chat_id = call.message.chat.id
    
    if chat_id not in user_data:
        bot.answer_callback_query(call.id, "❌ ابدأ أولاً بـ /start")
        return
    
    user = user_data[chat_id]
    current_q = user['current']
    q = questions[current_q]
    
    # معرفة الإجابة المختارة
    ans_index = int(call.data.split('_')[1])
    
    # حفظ الإجابة
    user['answers'].append({
        'question': q['question'],
        'chosen': ans_index,
        'correct': q['correct']
    })
    
    # التحقق من الصحة
    if ans_index == q['correct']:
        user['score'] += 1
        emoji = "✅"
        result_text = "**إجابة صحيحة!**"
    else:
        emoji = "❌"
        correct_letter = chr(65 + q['correct'])
        result_text = f"**إجابة خاطئة!** الصحيح: **{correct_letter}**"
    
    # إرسال التغذية الراجعة
    feedback = f"{emoji} {result_text}\n\n💡 {q.get('explain', '')}"
    
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=call.message.message_id,
        text=f"{call.message.text}\n\n{feedback}",
        parse_mode='Markdown'
    )
    
    # الانتقال للسؤال التالي
    user['current'] += 1
    
    # انتظار 2 ثانية ثم السؤال التالي
    import time
    time.sleep(2)
    send_question(chat_id)

def show_results(chat_id):
    user = user_data[chat_id]
    score = user['score']
    total = len(questions)
    percentage = (score / total) * 100
    
    # تحديد المستوى
    if percentage >= 90:
        level = "🎖️ **خبير**"
        gif = "https://media.giphy.com/media/l0MYt5jPR6QX5pnqM/giphy.gif"
    elif percentage >= 70:
        level = "🎯 **ممتاز**"
        gif = "https://media.giphy.com/media/3o7abAHdYvZdBNnGZq/giphy.gif"
    elif percentage >= 50:
        level = "👍 **جيد**"
        gif = "https://media.giphy.com/media/26tknCqiJrBQG6DrC/giphy.gif"
    else:
        level = "📚 **يحتاج مذاكرة**"
        gif = "https://media.giphy.com/media/l3q2K5jinAlChoCLS/giphy.gif"
    
    # إنشاء تقرير بالإجابات
    report = "**📋 تقرير إجاباتك:**\n\n"
    for i, ans in enumerate(user['answers']):
        status = "✅" if ans['chosen'] == ans['correct'] else "❌"
        report += f"{status} السؤال {i+1}: {ans['question'][:30]}...\n"
    
    # إرسال النتيجة
    result_message = f"""
🏁 **انتهى الكويز!** 🏁

{level}
    
📊 **النتيجة:** {score}/{total}
🎯 **النسبة:** {percentage:.1f}%
    
{report}
    
🔄 كرر الكويز: /start
    """
    
    bot.send_message(chat_id, result_message, parse_mode='Markdown')
    
    # محاولة إرسال صورة (اختياري)
    try:
        bot.send_animation(chat_id, gif)
    except:
        pass

# رد على أي رسالة أخرى
@bot.message_handler(func=lambda message: True)
def handle_all(message):
    if message.text != '/start':
        bot.reply_to(
            message,
            "👋 مرحبًا! أنا بوت الكويز التلقائي\n\n"
            "🔹 ابدأ الكويز: /start\n"
            "🔹 الأسئلة مأخوذة من نصك تلقائيًا\n"
            "🔹 سيحول أي نص إلى كويز تلقائيًا"
        )

# 🚀 تشغيل البوت
print("=" * 50)
print("🤖 بوت الكويز التلقائي يعمل...")
print("🔗 ابحث عن البوت في Telegram")
print("📱 أرسل /start لبدء الكويز")
print("=" * 50)

bot.polling()
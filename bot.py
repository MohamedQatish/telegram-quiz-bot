import telebot
import os
import time
import threading
from flask import Flask

# 🔑 التوكن من متغيرات البيئة
TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')

if not TOKEN:
    print("❌ ERROR: TELEGRAM_BOT_TOKEN not found!")
    print("💡 Add it in Render Environment Variables")
    exit(1)

bot = telebot.TeleBot(TOKEN)

# 🌐 خادم ويب لإبقاء البوت نشطًا
app = Flask(__name__)

@app.route('/')
def home():
    return """
    <html>
    <body style="text-align: center; padding: 50px;">
        <h1>🤖 بوت الكويز التلقائي</h1>
        <p>يعمل على Render 24/7</p>
        <p>أرسل /start في Telegram للبدء</p>
    </body>
    </html>
    """

@app.route('/health')
def health():
    return "OK", 200

def run_flask():
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)

# 📝 الأسئلة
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

# 💾 تخزين بيانات المستخدمين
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
    
    bot.send_message(
        chat_id,
        "🎯 **مرحبًا بك في كويز الأمن السيبراني!**\n\n"
        "❓ سأعرض عليك 4 أسئلة\n"
        "✅ اختر الإجابة الصحيحة\n"
        "📊 في النهاية سأعرض نتيجتك\n\n"
        "حظًا موفقًا! 🍀",
        parse_mode='Markdown'
    )
    
    time.sleep(1)
    send_question(chat_id)

def send_question(chat_id):
    user = user_data[chat_id]
    current = user['current']
    
    if current >= len(questions):
        show_results(chat_id)
        return
    
    q = questions[current]
    
    from telebot import types
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    buttons = []
    for i, option in enumerate(q['options']):
        buttons.append(
            types.InlineKeyboardButton(
                f"{chr(65+i)}. {option}",
                callback_data=f"ans_{i}"
            )
        )
    
    markup.add(buttons[0], buttons[1])
    markup.add(buttons[2], buttons[3])
    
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
        bot.answer_callback_query(call.id, "ابدأ بـ /start")
        return
    
    user = user_data[chat_id]
    current_q = user['current']
    q = questions[current_q]
    
    ans_index = int(call.data.split('_')[1])
    
    user['answers'].append({
        'question': q['question'],
        'chosen': ans_index,
        'correct': q['correct']
    })
    
    if ans_index == q['correct']:
        user['score'] += 1
        emoji = "✅"
        result_text = "**إجابة صحيحة!**"
    else:
        emoji = "❌"
        correct_letter = chr(65 + q['correct'])
        result_text = f"**إجابة خاطئة!** الصحيح: **{correct_letter}**"
    
    feedback = f"{emoji} {result_text}\n\n💡 {q.get('explain', '')}"
    
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=call.message.message_id,
        text=f"{call.message.text}\n\n{feedback}",
        parse_mode='Markdown'
    )
    
    user['current'] += 1
    time.sleep(1.5)
    send_question(chat_id)

def show_results(chat_id):
    user = user_data[chat_id]
    score = user['score']
    total = len(questions)
    percentage = (score / total) * 100
    
    if percentage >= 90:
        level = "🎖️ **خبير**"
    elif percentage >= 70:
        level = "🎯 **ممتاز**"
    elif percentage >= 50:
        level = "👍 **جيد**"
    else:
        level = "📚 **يحتاج مذاكرة**"
    
    report = "**📋 تقرير إجاباتك:**\n\n"
    for i, ans in enumerate(user['answers']):
        status = "✅" if ans['chosen'] == ans['correct'] else "❌"
        report += f"{status} السؤال {i+1}: {ans['question'][:30]}...\n"
    
    result_message = f"""
🏁 **انتهى الكويز!** 🏁

{level}
    
📊 **النتيجة:** {score}/{total}
🎯 **النسبة:** {percentage:.1f}%
    
{report}
    
🔄 كرر الكويز: /start
    """
    
    bot.send_message(chat_id, result_message, parse_mode='Markdown')

@bot.message_handler(func=lambda message: True)
def handle_all(message):
    if message.text != '/start':
        bot.reply_to(
            message,
            "👋 أرسل /start لبدء الكويز"
        )

# 🚀 بدء التشغيل
if __name__ == '__main__':
    print("=" * 50)
    print("🤖 بوت الكويز يبدأ التشغيل...")
    print("🌐 خادم ويب يعمل على المنفذ 10000")
    print("=" * 50)
    
    # بدء Flask
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    
    # بدء البوت
    print("✅ البوت يعمل الآن!")
    bot.infinity_polling()
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# إعداد السجل
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# فئات العملات (من الأكبر للأصغر)
NEW_CURRENCY = [500, 200, 100, 50, 20, 10]
OLD_CURRENCY = [500, 200, 100, 50, 25, 10, 5, 1]

def calculate_change(amount):
    """
    حساب الأوراق النقدية المطلوبة
    amount: المبلغ المطلوب
    returns: قاموس بالنتائج
    """
    result = {
        'new': {},
        'old': {},
        'total_new': 0,
        'total_old': 0
    }
    
    remaining = amount
    
    # حساب العملة الجديدة أولاً
    for note in NEW_CURRENCY:
        if remaining >= note:
            count = remaining // note
            result['new'][note] = count
            result['total_new'] += count * note
            remaining = remaining % note
    
    # الباقي يتم حسابه من العملة القديمة
    if remaining > 0:
        for note in OLD_CURRENCY:
            if remaining >= note:
                count = remaining // note
                result['old'][note] = count
                result['total_old'] += count * note
                remaining = remaining % note
    
    return result

def format_result(amount, result):
    """
    تنسيق النتيجة بشكل واضح
    """
    message = f"💰 *المبلغ المطلوب: {amount} ليرة سورية*\n\n"
    
    # العملة الجديدة
    if result['new']:
        message += "🆕 *العملة الجديدة:*\n"
        for note, count in sorted(result['new'].items(), reverse=True):
            message += f"  • {note} ليرة × {count} = {note * count} ليرة\n"
        message += f"_المجموع: {result['total_new']} ليرة_\n\n"
    
    # العملة القديمة (إذا في باقي)
    if result['old']:
        message += "🔄 *العملة القديمة (الباقي):*\n"
        for note, count in sorted(result['old'].items(), reverse=True):
            message += f"  • {note} ليرة × {count} = {note * count} ليرة\n"
        message += f"_المجموع: {result['total_old']} ليرة_\n\n"
    
    # التحقق من صحة الحساب
    total = result['total_new'] + result['total_old']
    if total == amount:
        message += "✅ *تمام! الحساب صحيح*"
    else:
        message += f"⚠️ *تنبيه: فرق في الحساب ({amount - total} ليرة)*"
    
    return message

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """رسالة الترحيب"""
    welcome_text = (
        "مرحباً! 👋\n\n"
        "أنا *أبو الفكّة السورية* 🇸🇾💵\n\n"
        "اكتبلي أي مبلغ وبحسبلك:\n"
        "• كم ورقة من العملة الجديدة\n"
        "• كم ورقة من العملة القديمة (إذا في باقي)\n\n"
        "مثال: اكتب *1350* وشوف النتيجة!"
    )
    await update.message.reply_text(welcome_text, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """رسالة المساعدة"""
    help_text = (
        "📖 *طريقة الاستخدام:*\n\n"
        "1️⃣ اكتب المبلغ بالأرقام (مثال: 1500)\n"
        "2️⃣ البوت بيحسبلك الأوراق المطلوبة\n\n"
        "🆕 *العملة الجديدة:*\n"
        "500، 200، 100، 50، 20، 10 ليرة\n\n"
        "🔄 *العملة القديمة:*\n"
        "500، 200، 100، 50، 25، 10، 5، 1 ليرة\n\n"
        "💡 *ملاحظة:* البوت بيعطي أولوية للعملة الجديدة"
    )
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def handle_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة المبلغ المدخل"""
    try:
        # تنظيف النص واستخراج الرقم
        text = update.message.text.strip()
        amount = int(text)
        
        # التحقق من صحة المبلغ
        if amount <= 0:
            await update.message.reply_text("⚠️ المبلغ لازم يكون أكبر من صفر!")
            return
        
        if amount > 1000000:
            await update.message.reply_text("⚠️ المبلغ كبير كتير! اكتب مبلغ معقول 😄")
            return
        
        # حساب النتيجة
        result = calculate_change(amount)
        message = format_result(amount, result)
        
        await update.message.reply_text(message, parse_mode='Markdown')
        
    except ValueError:
        await update.message.reply_text(
            "❌ خطأ! اكتب المبلغ بالأرقام فقط\n"
            "مثال: 1500"
        )
    except Exception as e:
        logger.error(f"خطأ في معالجة المبلغ: {e}")
        await update.message.reply_text("❌ حدث خطأ! حاول مرة ثانية")

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة الأخطاء"""
    logger.error(f"Exception while handling an update: {context.error}")

def main():
    """تشغيل البوت"""
    # توكن البوت - أبو الفكّة السورية
    TOKEN = "8479272878:AAGNsD0blPVhVZ_FosC8aZQj6EBbyOnBMAQ"
    
    # إنشاء التطبيق
    application = Application.builder().token(TOKEN).build()
    
    # إضافة المعالجات
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_amount))
    
    # معالج الأخطاء
    application.add_error_handler(error_handler)
    
    # تشغيل البوت
    print("🚀 أبو الفكّة السورية شغال! @Abu_Alfakka_Syr_Bot")
    print("اضغط Ctrl+C للإيقاف")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
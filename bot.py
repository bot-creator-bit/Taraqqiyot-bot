import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.request import HTTPXRequest

# Logging sozlamalari
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# ============================================================================
# FILIAL ADMINLARI UCHUN MA'LUMOTLAR - BU QATORLARDA O'ZGARTIRING!
# ============================================================================

ADMIN_CONTACTS = {
    'boburshox': {
        'telegram': '@inamjanoff',  # Bu qatorda Boburshox filiali admini username'ini yozing
        'phone': '+998 90 278 74 14',    # Bu qatorda Boburshox filiali admini telefon raqamini yozing
        'chat_id': '1310152561'  # Bu qatorda Boburshox admini chat_id sini yozing
    },
    'chorsu': {
        'telegram': '@taraqqiyotchorsufiliali',     # Bu qatorda Chorsu filiali admini username'ini yozing
        'phone': '+998999095550',    # Bu qatorda Chorsu filiali admini telefon raqamini yozing
        'chat_id': '8303595011'  # Bu qatorda Chorsu admini chat_id sini yozing
    },
    'davlatobod': {
        'telegram': '@TTCBRANCH2', # Bu qatorda Davlatobod filiali admini username'ini yozing
        'phone': '+998 99 511 55 50',    # Bu qatorda Davlatobod filiali admini telefon raqamini yozing
        'chat_id': '7920585416'  # Bu qatorda Davlatobod admini chat_id sini yozing
    }
}

# ============================================================================

# Kurslar ro'yxati
COURSES = [
    "IT va Kompyuter Savodxonligi",
    "Ingliz tili",
    "Rus tili",
    "Turk tili",
    "Xitoy tili",
    "Arab tili",
    "Koreys tili",
    "Nemis tili",
    "Matematika",
    "Kimyo",
    "Biologiya",
    "Ona tili"
]

# Filiallar ro'yxati
BRANCHES = {
    'boburshox': 'Boburshox filiali',
    'chorsu': 'Chorsu filiali',
    'davlatobod': 'Davlatobod filiali'
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bot boshlanishi - xush kelibsiz xabari"""
    user = update.effective_user
    
    welcome_text = f"""
🎓 *Assalomu aleykum, {user.first_name}!*

*"TARAQQIYOT" O'quv Markazi* botiga xush kelibsiz! 🌟

Biz sizga sifatli ta'lim olishingizda yordam beramiz. Bizning o'quv markazimizda turli xil kurslar mavjud.

Quyidagi tanlovlardan birini tanlang:
"""
    
    keyboard = [
        [InlineKeyboardButton("👨‍💼 Admin bilan bog'lanish", callback_data='contact_admin')],
        [InlineKeyboardButton("📝 Onlayn ro'yxatdan o'tish", callback_data='online_registration')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Tugmalar bosilganda ishlovchi"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    # Admin bilan bog'lanish
    if data == 'contact_admin':
        await show_admin_contacts(query)
    
    # Onlayn ro'yxatdan o'tish
    elif data == 'online_registration':
        await show_branches(query)
    
    # Filial tanlash
    elif data.startswith('branch_'):
        branch = data.split('_')[1]
        context.user_data['selected_branch'] = branch
        await show_courses(query, branch)
    
    # Kurs tanlash
    elif data.startswith('course_'):
        course_index = int(data.split('_')[1])
        course = COURSES[course_index]
        context.user_data['selected_course'] = course
        await confirm_registration(query, course)
    
    # Tasdiqlash
    elif data == 'confirm_yes':
        await send_to_admin(query, context)
    
    elif data == 'confirm_no':
        await query.edit_message_text(
            "❌ Ro'yxatdan o'tish bekor qilindi.\n\n"
            "Biz bilan bo'lganingiz uchun rahmat! Xohlagan vaqtingizda qaytib kelishingiz mumkin. 😊\n\n"
            "Yana ro'yxatdan o'tish uchun /start buyrug'ini yuboring."
        )
    
    elif data == 'confirm_other':
        branch = context.user_data.get('selected_branch')
        await show_courses(query, branch)
    
    # Ortga qaytish
    elif data == 'back_to_start':
        await back_to_start(query)

async def show_admin_contacts(query):
    """Admin kontaktlarini ko'rsatish"""
    text = "📞 *Filial adminlari bilan bog'lanish:*\n\n"
    
    for branch_key, branch_name in BRANCHES.items():
        admin = ADMIN_CONTACTS[branch_key]
        text += f"🏢 *{branch_name}*\n"
        text += f"├ Telegram: {admin['telegram']}\n"
        text += f"└ Telefon: {admin['phone']}\n\n"
    
    keyboard = [[InlineKeyboardButton("◀️ Orqaga", callback_data='back_to_start')]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def show_branches(query):
    """Filiallar ro'yxatini ko'rsatish"""
    text = "🏢 *Qaysi filialda o'qishni xohlaysiz?*\n\nO'zingizga qulay filialni tanlang:"
    
    keyboard = []
    for branch_key, branch_name in BRANCHES.items():
        keyboard.append([InlineKeyboardButton(branch_name, callback_data=f'branch_{branch_key}')])
    
    keyboard.append([InlineKeyboardButton("◀️ Orqaga", callback_data='back_to_start')])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def show_courses(query, branch):
    """Kurslar ro'yxatini ko'rsatish"""
    branch_name = BRANCHES[branch]
    text = f"📚 *{branch_name}*\n\nQaysi kurs uchun ro'yxatdan o'tmoqchisiz?"
    
    keyboard = []
    for i, course in enumerate(COURSES):
        keyboard.append([InlineKeyboardButton(course, callback_data=f'course_{i}')])
    
    keyboard.append([InlineKeyboardButton("◀️ Orqaga", callback_data='online_registration')])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def confirm_registration(query, course):
    """Ro'yxatdan o'tishni tasdiqlash"""
    text = f"✅ Siz *{course}* kursi uchun ro'yxatdan o'tishni tanladingiz.\n\n" \
           f"Rostdan ham ushbu kurs uchun ro'yxatdan o'tishni xohlaysizmi?"
    
    keyboard = [
        [InlineKeyboardButton("✅ Ha", callback_data='confirm_yes')],
        [InlineKeyboardButton("❌ Yo'q, hozir emas", callback_data='confirm_no')],
        [InlineKeyboardButton("🔄 Yo'q, boshqa kurs uchun ro'yxatdan o'taman", callback_data='confirm_other')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def send_to_admin(query, context: ContextTypes.DEFAULT_TYPE):
    """Adminga xabar yuborish"""
    user = query.from_user
    branch = context.user_data.get('selected_branch')
    course = context.user_data.get('selected_course')
    branch_name = BRANCHES[branch]
    
    # Foydalanuvchiga xabar
    await query.edit_message_text(
        f"✅ *Ajoyib!*\n\n"
        f"Siz *{course}* kursi uchun muvaffaqiyatli ro'yxatdan o'tdingiz!\n\n"
        f"📍 Filial: {branch_name}\n"
        f"📚 Kurs: {course}\n\n"
        f"Tez orada *{branch_name}* admini siz bilan bog'lanadi. Iltimos, telefon yoki Telegram orqali aloqada bo'ling! 📞\n\n"
        f"Biz bilan ta'lim olganingiz uchun rahmat! 🎓",
        parse_mode='Markdown'
    )
    
    # Adminga xabar yuborish
    admin_chat_id = ADMIN_CONTACTS[branch]['chat_id']
    
    # O'quvchi bilan bog'lanish uchun havola yaratish
    user_link = f"tg://user?id={user.id}"
    if user.username:
        user_contact = f"@{user.username}"
        user_link_text = f"[@{user.username}](tg://user?id={user.id})"
    else:
        user_contact = f"[{user.first_name}](tg://user?id={user.id})"
        user_link_text = user_contact
    
    admin_message = f"""
🆕 *YANGI RO'YXATDAN O'TISH!*

👤 *O'quvchi ma'lumotlari:*
├ Ism: {user.first_name} {user.last_name or ''}
├ Bog'lanish: {user_link_text}
└ ID: `{user.id}`

🏢 *Filial:* {branch_name}
📚 *Kurs:* {course}

💡 *O'quvchi bilan bog'lanish uchun yuqoridagi havolani bosing!*
"""
    
    try:
        # Adminga xabar yuborish
        await context.bot.send_message(
            chat_id=admin_chat_id,
            text=admin_message,
            parse_mode='Markdown'
        )
        logging.info(f"Xabar yuborildi adminga: {admin_chat_id}, O'quvchi: {user.first_name}")
    except Exception as e:
        logging.error(f"Adminga xabar yuborishda xatolik: {e}")
        # Agar xatolik bo'lsa, foydalanuvchiga xabar berish
        await context.bot.send_message(
            chat_id=user.id,
            text="⚠️ Xabar yuborishda xatolik yuz berdi. Iltimos, to'g'ridan-to'g'ri admin bilan bog'laning:\n\n"
                 f"Telegram: {ADMIN_CONTACTS[branch]['telegram']}\n"
                 f"Telefon: {ADMIN_CONTACTS[branch]['phone']}"
        )

async def back_to_start(query):
    """Bosh menyuga qaytish"""
    user = query.from_user
    
    text = f"""
🎓 *"TARAQQIYOT" O'quv Markazi*

Xush kelibsiz, {user.first_name}! Quyidagi tanlovlardan birini tanlang:
"""
    
    keyboard = [
        [InlineKeyboardButton("👨‍💼 Admin bilan bog'lanish", callback_data='contact_admin')],
        [InlineKeyboardButton("📝 Onlayn ro'yxatdan o'tish", callback_data='online_registration')]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

def main():
    """Botni ishga tushirish"""
    TOKEN = "8520753023:AAEZINoVqaRBcV1R5fCQHCRDqtxQ-edFoAE"  # Bu qatorda botingizning tokenini yozing
    
    # Uzoqroq timeout
    request = HTTPXRequest(
        connect_timeout=60.0,
        read_timeout=60.0
    )
    
    # Application yaratish
    application = Application.builder().token(TOKEN).request(request).build()
    
    # Handlerlarni qo'shish
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Botni ishga tushirish
    print("Bot ishga tushdi! ✅")
    print("Iltimos VPN yoqilganligiga ishonch hosil qiling!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
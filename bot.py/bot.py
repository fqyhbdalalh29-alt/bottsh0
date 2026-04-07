import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

TOKEN = "8552367372:AAFuWi8Eb3HCCPtm0zwhrJNcuzy9XIC0VXA"
ADMIN_ID = 8367890988
CHANNEL = "@T_S_H02"

WELCOME_VIDEO = "BAACAgQAAxkBAANsaUpzVqelPKdnNDXaTUD7kYJCGVwAAuYZAAKGcFlSmzo318e1tDI2BA"
VISA_VIDEO = "BAACAgQAAxkBAANwaUp0Np_w1FvnoT-phVEisaF285UAAugZAAKGcFlSTiZzM5sTrGU2BA"

LTC = "ltc1q79fjqypxzueyj74eljts00wnggxrcwqsff2dzq"
LIKECARD = "lkk_515"

prices = {
    "visa100": 100,
    "visa80": 80,
    "otp200": 200
}

orders_count = 120

users = set()
buyers = set()
discount_codes = {}

user_states = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    users.add(user.id)

    try:
        member = await context.bot.get_chat_member(CHANNEL, user.id)
        if member.status not in ["member", "administrator", "creator"]:
            raise Exception()
    except:
        keyboard = [
            [InlineKeyboardButton("اشترك بالقناة", url="https://t.me/T_S_H02")],
            [InlineKeyboardButton("تحقق", callback_data="checksub")]
        ]
        await update.message.reply_text("لازم تشترك أولاً", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    keyboard = [
        [InlineKeyboardButton("العربية", callback_data="lang_ar")],
        [InlineKeyboardButton("English", callback_data="lang_en")]
    ]

    await update.message.reply_video(
        video=WELCOME_VIDEO,
        caption="اهلاً بك في بوت فيز تشي غيفارا 🇸🇦",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def checksub(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await context.bot.send_message(query.from_user.id, "تم التحقق ✅ ارسل /start")

async def language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    keyboard = [
        [InlineKeyboardButton("🛒 شراء", callback_data="buy")],
        [InlineKeyboardButton("📹 شرح", callback_data="tutorial")],
        [InlineKeyboardButton("💬 الدعم", url="https://t.me/T_S_H0")]
    ]

    await query.message.edit_caption("اختر من القائمة", reply_markup=InlineKeyboardMarkup(keyboard))


async def tutorial(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    await query.message.reply_video(
        video=VISA_VIDEO,
        caption="شرح إضافة الفيزا في Apple Store"
    )

TERMS = """
📜 الشروط والأحكام

تنويه هام ‼️

في حال قيام العميل بشراء فيزا وتعرّض حساب الآيكلاود لحظر (باند) أثناء تنفيذ العملية أو قبلها، لا يتم التعويض.

أما في حال صدور رفض دون وجود حظر على الحساب، يتم التعويض.

يرجى الالتزام بما ورد أعلاه.

👤 @T_S_H0
"""

async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    keyboard = [
        [InlineKeyboardButton("📜 عرض الشروط", callback_data="terms")]
    ]

    await query.message.reply_text("يجب الموافقة على الشروط", reply_markup=InlineKeyboardMarkup(keyboard))


async def show_terms(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    keyboard = [
        [InlineKeyboardButton("✅ أوافق", callback_data="agree")]
    ]

    await query.message.reply_text(TERMS, reply_markup=InlineKeyboardMarkup(keyboard))

async def agree(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    keyboard = [
        [InlineKeyboardButton("🇸🇦 100$ ضمان 30K⭐", callback_data="visa100")],
        [InlineKeyboardButton("🇸🇦 80$ ضمان 15K⭐", callback_data="visa80")],
        [InlineKeyboardButton("OTP 200$", callback_data="otp200")]
    ]

    await query.message.reply_text("اختر نوع الفيزا", reply_markup=InlineKeyboardMarkup(keyboard))


async def visa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    v = query.data

    user_states[query.from_user.id] = {"visa": v, "await_discount": True}
    await query.message.reply_text("إذا لديك كود خصم اكتبه الآن أو اكتب - لتخطي.")
async def handle_discount_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    state = user_states.get(user.id, {})
    if not state.get("await_discount"):
        return
    code = update.message.text.strip()
    v = state.get("visa")
    price = prices.get(v, 0)
    discount = 0
    if code != "-":
        discount = discount_codes.get(code, 0)
    final_price = max(price - discount, 0)
    user_states[user.id]["final_price"] = final_price
    user_states[user.id]["await_discount"] = False
    keyboard = [[InlineKeyboardButton("💳 تأكيد الشراء", callback_data="confirm")]]
    if discount > 0:
        await update.message.reply_text(f"تم تطبيق كود الخصم! السعر بعد الخصم: {final_price}$", reply_markup=InlineKeyboardMarkup(keyboard))
    else:
        await update.message.reply_text(f"السعر: {final_price}$", reply_markup=InlineKeyboardMarkup(keyboard))

async def confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    keyboard = [
        [InlineKeyboardButton("LTC", callback_data="ltc")],
        [InlineKeyboardButton("LikeCard", callback_data="like")]
    ]
    await query.message.reply_text("اختر طريقة الدفع", reply_markup=InlineKeyboardMarkup(keyboard))


async def ltc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = query.from_user.id

    price = user_states[user].get("final_price", prices[user_states[user]["visa"]])
    await query.message.reply_text(f"{price}$\n{LTC}\nارسل الإيصال")


async def like(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = query.from_user.id

    price = user_states[user].get("final_price", prices[user_states[user]["visa"]]) * 4 + 10
    await query.message.reply_text(f"{price} ريال\n{LIKECARD}\nارسل الإيصال")

async def receipt(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not update.message.photo:
        return

    user = update.effective_user
    buyers.add(user.id)

    keyboard = [
        [
            InlineKeyboardButton("✅ قبول", callback_data=f"ok_{user.id}"),
            InlineKeyboardButton("❌ رفض", callback_data=f"no_{user.id}")
        ]
    ]

    await context.bot.send_photo(
        ADMIN_ID,
        update.message.photo[-1].file_id,
        caption=f"طلب جديد\nID: {user.id}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    await update.message.reply_text("تم إرسال طلبك")

async def ok(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid = int(query.data.split("_")[1])

    user_states[ADMIN_ID] = {"send_to": uid}

    await query.message.reply_text("أرسل معلومات الفيزا")


async def sendvisa(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if ADMIN_ID not in user_states:
        return

    uid = user_states[ADMIN_ID]["send_to"]

    await context.bot.send_message(uid, f"تم تنفيذ طلبك:\n{update.message.text}")

    del user_states[ADMIN_ID]


async def no(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    uid = int(query.data.split("_")[1])

    user_states[ADMIN_ID] = {"reject": uid}

    await query.message.reply_text("اكتب سبب الرفض")


async def reject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if ADMIN_ID not in user_states:
        return

    uid = user_states[ADMIN_ID]["reject"]

    await context.bot.send_message(uid, f"تم رفض طلبك ❌\n{update.message.text}")

    del user_states[ADMIN_ID]

async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    keyboard = [
        [InlineKeyboardButton("🎟 كود خصم", callback_data="addcode")],
        [InlineKeyboardButton("📊 الإحصائيات", callback_data="stats")]
    ]

    await update.message.reply_text("لوحة التحكم", reply_markup=InlineKeyboardMarkup(keyboard))


async def addcode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_states[ADMIN_ID] = {"addcode": True}
    await query.message.reply_text("اكتب الكود والخصم\nمثال: VIP 10")


async def savecode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if ADMIN_ID not in user_states:
        return

    if "addcode" not in user_states[ADMIN_ID]:
        return

    code, discount = update.message.text.split()
    discount_codes[code] = int(discount)

    await update.message.reply_text("تم إضافة الكود")
    del user_states[ADMIN_ID]


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    await query.message.reply_text(
        f"👥 المستخدمين: {len(users)}\n🛒 المشترين: {len(buyers)}"
    )

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))


app.add_handler(CallbackQueryHandler(checksub, pattern="checksub"))
app.add_handler(CallbackQueryHandler(language, pattern="lang_"))
app.add_handler(CallbackQueryHandler(tutorial, pattern="tutorial"))
app.add_handler(CallbackQueryHandler(buy, pattern="buy"))
app.add_handler(CallbackQueryHandler(show_terms, pattern="terms"))
app.add_handler(CallbackQueryHandler(agree, pattern="agree"))
app.add_handler(CallbackQueryHandler(visa, pattern="visa"))
app.add_handler(CallbackQueryHandler(confirm, pattern="confirm"))
app.add_handler(CallbackQueryHandler(ltc, pattern="ltc"))
app.add_handler(CallbackQueryHandler(like, pattern="like"))
app.add_handler(CallbackQueryHandler(ok, pattern="ok_"))
app.add_handler(CallbackQueryHandler(no, pattern="no_"))
app.add_handler(CallbackQueryHandler(addcode, pattern="addcode"))
app.add_handler(CallbackQueryHandler(stats, pattern="stats"))

app.add_handler(MessageHandler(filters.PHOTO, receipt))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_discount_code))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, sendvisa))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reject))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, savecode))

print("BOT STARTED")
app.run_polling()



async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.message.reply_text(
        f"""
📊 الإحصائيات

👥 المستخدمين: {len(users)}
🛒 المشترين: {len(buyers)}
📦 الطلبات: {orders_count}
"""
    )

async def change_prices(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    user_states[ADMIN_ID] = {"change_price": True}

    await query.message.reply_text(
        "اكتب:\nvisa100 120\nvisa80 90"
    )


async def save_price(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if ADMIN_ID not in user_states:
        return

    if "change_price" not in user_states[ADMIN_ID]:
        return

    name, value = update.message.text.split()
    prices[name] = int(value)

    await update.message.reply_text("تم تغيير السعر ✅")

    del user_states[ADMIN_ID]

async def create_coupon(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    user_states[ADMIN_ID] = {"coupon": True}

    await query.message.reply_text("اكتب الكود والخصم\nVIP 10")


async def save_coupon(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if ADMIN_ID not in user_states:
        return

    if "coupon" not in user_states[ADMIN_ID]:
        return

    code, discount = update.message.text.split()
    discount_codes[code] = int(discount)

    await update.message.reply_text("تم إنشاء الكود 🎟")

    del user_states[ADMIN_ID]

async def users_list(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    text = "\n".join([str(u) for u in users])

    await query.message.reply_text(f"👥 المستخدمين:\n{text[:4000]}")

async def buyers_list(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    text = "\n".join([str(u) for u in buyers])

    await query.message.reply_text(f"🛒 المشترين:\n{text[:4000]}")

async def orders_edit(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    user_states[ADMIN_ID] = {"orders": True}

    await query.message.reply_text("اكتب العدد الجديد")


async def save_orders(update: Update, context: ContextTypes.DEFAULT_TYPE):

    global orders_count

    if ADMIN_ID not in user_states:
        return

    if "orders" not in user_states[ADMIN_ID]:
        return

    orders_count = int(update.message.text)

    await update.message.reply_text("تم التعديل 📦")

    del user_states[ADMIN_ID]

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    user_states[ADMIN_ID] = {"broadcast": True}

    await query.message.reply_text("أرسل الرسالة الآن")


async def send_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if ADMIN_ID not in user_states:
        return

    if "broadcast" not in user_states[ADMIN_ID]:
        return

    for u in users:
        try:
            await context.bot.send_message(u, update.message.text)
        except:
            pass

    await update.message.reply_text("تم الإرسال 📢")

    del user_states[ADMIN_ID]

app.add_handler(CommandHandler("admin", admin_panel))

app.add_handler(CallbackQueryHandler(stats, pattern="stats"))
app.add_handler(CallbackQueryHandler(change_prices, pattern="change_prices"))
app.add_handler(CallbackQueryHandler(create_coupon, pattern="create_coupon"))
app.add_handler(CallbackQueryHandler(users_list, pattern="users_list"))
app.add_handler(CallbackQueryHandler(buyers_list, pattern="buyers_list"))
app.add_handler(CallbackQueryHandler(orders_edit, pattern="orders_edit"))
app.add_handler(CallbackQueryHandler(broadcast, pattern="broadcast"))

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, save_price))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, save_coupon))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, save_orders))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, send_broadcast))

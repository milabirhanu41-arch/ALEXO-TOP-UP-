from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

# === እዚህ ጋር የራስዎን መረጃ ያስገቡ ===
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"  # ከ @BotFather ያገኙት ቶክን
ADMIN_ID = 123456789  # የእርስዎ የቴሌግራም User ID (ከ @userinfobot ማግኘት ይችላሉ)

# የUC ፓኬጆች እና ዋጋዎች (እንደፈለጉት መቀየር ይችላሉ)
UC_PACKAGES = {
    "60 UC": "150 ETB",
    "325 UC": "750 ETB",
    "660 UC": "1,450 ETB",
    "1800 UC": "3,600 ETB",
}

# የውይይት ደረጃዎች (States)
SELECT_UC, ENTER_ID, SEND_PROOF = range(3)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(f"💎 {uc} - {price}", callback_data=uc)]
        for uc, price in UC_PACKAGES.items()
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "እንኳን ወደ PUBG Mobile UC መሸጫ ቦት በደህና መጡ! 🎮\n\n"
        "እባክዎ መግዛት የሚፈልጉትን የUC መጠን ይምረጡ፡",
        reply_markup=reply_markup,
    )
    return SELECT_UC

async def select_uc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    selected_uc = query.data
    context.user_data["uc"] = selected_uc
    context.user_data["price"] = UC_PACKAGES[selected_uc]

    await query.edit_message_text(
        f"✅ የመረጡት፡ **{selected_uc}** ({UC_PACKAGES[selected_uc]})\n\n"
        "እባክዎ የPUBG Mobile **Player ID (UID)** ያስገቡ፡",
        parse_mode="Markdown",
    )
    return ENTER_ID

async def enter_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    player_id = update.message.text
    context.user_data["player_id"] = player_id
    price = context.user_data["price"]

    await update.message.reply_text(
        f"📌 Player ID: `{player_id}`\n"
        f"💰 የሚከፈለው መጠን፡ **{price}**\n\n"
        "እባክዎ ክፍያውን በሚከተሉት አካውንቶች ይፈጽሙ፡\n"
        "• **Telebirr:** 09XXXXXXXX\n"
        "• **CBE:** 1000XXXXXXXXX\n\n"
        "ክፍያውን ከፈጸሙ በኋላ **የክፍያውን Screenshot (ፎቶ)** እዚህ ይላኩ፡",
        parse_mode="Markdown",
    )
    return SEND_PROOF

async def receive_proof(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    uc = context.user_data.get("uc")
    price = context.user_data.get("price")
    player_id = context.user_data.get("player_id")
    photo = update.message.photo[-1].file_id

    # ትዕዛዙን ለአድሚኑ መላክ
    admin_text = (
        "🔔 **አዲስ የUC ትዕዛዝ ደርሷል!**\n\n"
        f"👤 ደንበኛ: {user.first_name} (@{user.username or 'N/A'})\n"
        f"🆔 User ID: `{user.id}`\n"
        f"🎮 Player ID: `{player_id}`\n"
        f"💎 ፓኬጅ: **{uc}**\n"
        f"💰 ዋጋ: **{price}**"
    )
    await context.bot.send_photo(
        chat_id=ADMIN_ID, photo=photo, caption=admin_text, parse_mode="Markdown"
    )

    await update.message.reply_text(
        "✅ እናመሰግናለን! የክፍያ ማረጋገጫዎ ለአድሚኑ ተልኳል።\n"
        "ክፍያዎ እንደተረጋገጠ UC በፍጥነት ወደ አካውንትዎ ይገባል።\n\n"
        "ሌላ ትዕዛዝ ለመስጠት /start ይበሉ።"
    )
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ትዕዛዙ ተሰርዟል። እንደገና ለመጀመር /start ይበሉ።")
    return ConversationHandler.END

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            SELECT_UC: [CallbackQueryHandler(select_uc)],
            ENTER_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, enter_id)],
            SEND_PROOF: [MessageHandler(filters.PHOTO, receive_proof)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    print("ቦቱ እየሠራ ነው...")
    app.run_polling()

if __name__ == "__main__":
    main()

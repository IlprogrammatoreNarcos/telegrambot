from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CallbackQueryHandler, ContextTypes, MessageHandler, filters

# Dizionario per tenere traccia dei messaggi originali
original_messages = {}

# Funzione che gestisce /exp sia in messaggi normali che in caption
async def exp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message

    # Controllo se il messaggio è testo o caption con /exp
    if (msg.text and msg.text.startswith("/exp")) or (msg.caption and msg.caption.startswith("/exp")):
        # Salva il messaggio originale
        original_messages[msg.message_id] = msg

        # Crea bottone
        keyboard = [[InlineKeyboardButton("Prendi in gestione", callback_data=str(msg.message_id))]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        # Invia solo il messaggio nel gruppo
        await msg.reply_text(
            "Vuoi prenderlo in gestione?",
            reply_markup=reply_markup
        )
    else:
        return  # ignora altri messaggi

# Quando qualcuno clicca il bottone
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user

    # Recupera il messaggio originale
    msg = original_messages.get(int(query.data))
    if not msg:
        await query.message.reply_text("⚠️ Messaggio originale non trovato.")
        return

    # Messaggio nel gruppo come risposta all’utente che ha usato /exp
    await msg.reply_text(f"✅ Preso in gestione da {user.mention_html()}", parse_mode="HTML")

    # Elimina il messaggio con il bottone
    try:
        await query.message.delete()
    except:
        pass

    # Invia in privato all’utente che ha cliccato
    try:
        await context.bot.forward_message(
            chat_id=user.id,
            from_chat_id=msg.chat_id,
            message_id=msg.message_id
        )
    except:
        await msg.reply_text("⚠️ Non posso scrivere in privato a questo utente (deve avviare il bot).")

def main():
    application = Application.builder().token("8498606967:AAFjF_ihlu51DWkQPdM7UG4KZBJ7yID8iwU").build()

    # intercetta messaggi di testo e file con /exp
    application.add_handler(MessageHandler(
        filters.TEXT | filters.Document.ALL | filters.PHOTO | filters.VIDEO, exp))
    
    # gestisce il click sul bottone
    application.add_handler(CallbackQueryHandler(button))

    application.run_polling()

if __name__ == "__main__":
    main()
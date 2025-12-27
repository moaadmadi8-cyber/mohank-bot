import os
import telebot
import sqlite3
from groq import Groq


TOKEN = "8589901954:AAEuSUw__rdjQZoc_cFTHxf-4dkVhfVRjJ0"
GROQ_API_KEY = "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"


bot = telebot.TeleBot(TOKEN)
client = Groq(api_key=GROQ_API_KEY)


def init_db():
    conn = sqlite3.connect('mohank.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS history 
                 (user_id INTEGER, role TEXT, content TEXT)''')
    conn.commit()
    conn.close()

def save_message(user_id, role, content):
    conn = sqlite3.connect('mohank.db')
    c = conn.cursor()
    c.execute("INSERT INTO history VALUES (?, ?, ?)", (user_id, role, content))
    conn.commit()
    conn.close()

def get_history(user_id):
    conn = sqlite3.connect('mohank.db')
    c = conn.cursor()
    c.execute("SELECT role, content FROM history WHERE user_id=? ORDER BY ROWID DESC LIMIT 10", (user_id,))
    rows = c.fetchall()
    conn.close()
    return [{"role": r, "content": c} for r, c in reversed(rows)]


@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.chat.id
    user_text = message.text

   
    save_message(user_id, "user", user_text)
    
    
    history = get_history(user_id)
    
    system_prompt = {"role": "system", "content": "أنت 'المحنك'، مساعد ذكي ليبي شاطر جداً. تجاوب بلهجة ليبية فقط فكاهي، محترم، وخفيف دم. ساعد الطلبة في المنهج وتذكر سياق كلامهم."}
    messages = [system_prompt] + history

    try:
      
        completion = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=messages,
        )
        bot_reply = completion.choices[0].message.content
        
      
        save_message(user_id, "assistant", bot_reply)
        bot.reply_to(message, bot_reply)
    except Exception as e:
        bot.reply_to(message, "شوي و ابعت ي غالي.")

if __name__ == "__main__":
    init_db()
    print("البوت شغال توا...")
    bot.infinity_polling()
import sqlite3
import telebot
from telebot import types

# ==================== CONFIGURATION ====================
BOT_TOKEN = "8813044808:AAFjyst3Bauo2f7w-8JYdmgvxi_Pfsx_MvI"
CHANNEL_USERNAME = "@ZISANEARNINGZONE"
CHANNEL_LINK = "https://t.me/ZISANEARNINGZONE"
ADMIN_USERNAME = "ZISANvv"

GMAIL_SALE_PRICE = 15.0  # জিমেইল বিক্রির দাম
GMAIL_BUY_PRICE = 20.0   # জিমেইল কেনার দাম
MIN_WITHDRAW = 110.0     # সর্বনিম্ন উত্তোলন
WITHDRAW_CHARGE = 10.0   # উত্তোলন চার্জ

bot = telebot.TeleBot(BOT_TOKEN)

# ==================== DATABASE SETUP ====================
def init_db():
    try:
        conn = sqlite3.connect("bot_database.db", timeout=10)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                balance REAL DEFAULT 0.0,
                nagad_number TEXT DEFAULT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gmail_stock (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gmail_info TEXT
            )
        ''')
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"DB Init Error: {e}")

init_db()

# ==================== HELPER FUNCTIONS ====================
def check_join(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        if member.status in ['creator', 'administrator', 'member']:
            return True
        return False
    except Exception:
        return False

def get_user(user_id):
    try:
        conn = sqlite3.connect("bot_database.db", timeout=10)
        cursor = conn.cursor()
        cursor.execute("SELECT balance, nagad_number FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        if not row:
            cursor.execute("INSERT INTO users (user_id, balance) VALUES (?, ?)", (user_id, 0.0))
            conn.commit()
            row = (0.0, None)
        conn.close()
        return row
    except Exception:
        return (0.0, None)

def update_balance(user_id, amount):
    try:
        conn = sqlite3.connect("bot_database.db", timeout=10)
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Update Balance Error: {e}")

def set_nagad(user_id, number):
    try:
        conn = sqlite3.connect("bot_database.db", timeout=10)
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET nagad_number = ? WHERE user_id = ?", (number, user_id))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Set Nagad Error: {e}")

def get_all_users():
    try:
        conn = sqlite3.connect("bot_database.db", timeout=10)
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users")
        users = cursor.fetchall()
        conn.close()
        return [user[0] for user in users]
    except Exception:
        return []

# ==================== MAIN KEYBOARD ====================
def main_menu():
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn1 = types.KeyboardButton("💰 My Balance")
    btn2 = types.KeyboardButton("💳 Withdraw")
    btn3 = types.KeyboardButton("📥 Gmail Sale")
    btn4 = types.KeyboardButton("🛒 Gmail Buy")
    btn5 = types.KeyboardButton("🆘 Help")
    markup.add(btn1, btn2, btn3, btn4, btn5)
    return markup

# ==================== HANDLERS ====================

# 👑 100% SAFE & CRASH-PROOF BROADCAST SYSTEM (/send)
@bot.message_handler(commands=['send'], content_types=['text', 'photo', 'voice', 'video'])
def broadcast_all_types(message):
    try:
        if message.from_user.username and message.from_user.username.lower() == ADMIN_USERNAME.lower():
            all_users = get_all_users()
            if not all_users:
                bot.reply_to(message, "❌ ডাটাবেজে কোনো ইউজার পাওয়া যায়নি।")
                return

            success_count = 0
            failed_count = 0
            status_msg = bot.send_message(message.chat.id, f"⏳ ব্রডকাস্ট শুরু হচ্ছে... মোট ইউজার: {len(all_users)}")

            for u_id in all_users:
                try:
                    if message.content_type == 'text':
                        msg_text = message.text.replace("/send", "").strip()
                        if msg_text:
                            bot.send_message(u_id, f"📢 **অফিশিয়াল নোটিশ:**\n\n{msg_text}", parse_mode="Markdown")
                    
                    elif message.content_type == 'photo':
                        caption = (message.caption or "").replace("/send", "").strip()
                        bot.send_photo(
                            u_id, 
                            message.photo[-1].file_id, 
                            caption=f"📢 **অফিশিয়াল নোটিশ:**\n\n{caption}" if caption else "📢 **অফিশিয়াল নোটিশ**",
                            parse_mode="Markdown"
                        )

                    elif message.content_type == 'video':
                        caption = (message.caption or "").replace("/send", "").strip()
                        bot.send_video(
                            u_id, 
                            message.video.file_id, 
                            caption=f"📢 **অফিশিয়াল নোটিশ:**\n\n{caption}" if caption else "📢 **অফিশিয়াল নোটিশ**",
                            parse_mode="Markdown"
                        )

                    elif message.content_type == 'voice':
                        bot.send_voice(u_id, message.voice.file_id)

                    success_count += 1
                except Exception:
                    # ইউজার বট ব্লক করলে বা চ্যাট ডিলিট করলে কোড ক্রাশ না করে এখানে ধরবে এবং ফেইল কাউন্ট করবে
                    failed_count += 1

            bot.edit_message_text(
                f"✅ **ব্রডকাস্ট সম্পন্ন হয়েছে!**\n\n"
                f"• মোট ইউজার: {len(all_users)}\n"
                f"• সফলভাবে গেছে: {success_count} জন\n"
                f"• ব্যর্থ/ব্লকড: {failed_count} জন",
                chat_id=message.chat.id,
                message_id=status_msg.message_id
            )
        else:
            bot.reply_to(message, "❌ আপনি এই কমান্ড ব্যবহার করার অধিকারী নন।")
    except Exception as e:
        print(f"Broadcast Error: {e}")

# ১. /start এবং চ্যানেল ভেরিফিকেশন
@bot.message_handler(commands=['start'])
def start_cmd(message):
    try:
        user_id = message.from_user.id
        get_user(user_id)

        if check_join(user_id):
            bot.send_message(message.chat.id, "✅ আপনার অ্যাকাউন্ট ভেরিফাইড! নিচের মেনু থেকে অপশন সিলেক্ট করুন:", reply_markup=main_menu())
        else:
            markup = types.InlineKeyboardMarkup()
            join_btn = types.InlineKeyboardButton("📢 Join Channel", url=CHANNEL_LINK)
            verify_btn = types.InlineKeyboardButton("✅ Verify", callback_data="check_verification")
            markup.add(join_btn)
            markup.add(verify_btn)
            
            bot.send_message(
                message.chat.id, 
                "বটটি ব্যবহার করতে আপনাকে অবশ্যই আমাদের অফিশিয়াল চ্যানেলে জয়েন করতে হবে:\n\n১. নিচে 'Join Channel' এ চাপ দিয়ে জয়েন করুন।\n২. এরপর 'Verify' বাটনে চাপ দিন।", 
                reply_markup=markup
            )
    except Exception as e:
        print(f"Start Error: {e}")

@bot.callback_query_handler(func=lambda call: call.data == "check_verification")
def verify_callback(call):
    try:
        user_id = call.from_user.id
        if check_join(user_id):
            bot.answer_callback_query(call.id, "✅ ভেরিফিকেশন সফল হয়েছে!")
            try:
                bot.delete_message(call.message.chat.id, call.message.message_id)
            except Exception:
                pass
            bot.send_message(call.message.chat.id, "স্বাগতম! নিচের মেনু ব্যবহার করুন:", reply_markup=main_menu())
        else:
            bot.answer_callback_query(call.id, "❌ আপনি এখনো চ্যানেলে জয়েন করেননি! আগে জয়েন করুন।", show_alert=True)
    except Exception as e:
        print(f"Verify Error: {e}")

# ২. My Balance Button
@bot.message_handler(func=lambda m: m.text == "💰 My Balance")
def show_balance(message):
    try:
        if not check_join(message.from_user.id):
            start_cmd(message)
            return
        balance, nagad = get_user(message.from_user.id)
        nagad_txt = nagad if nagad else "সেট করা নেই"
        
        msg = f"👤 **আপনার প্রোফাইল**\n\n" \
              f"💵 বর্তমান ব্যালেন্স: **{balance:.2f} টাকা**\n" \
              f"📱 নগদ নম্বর: **{nagad_txt}**"
        bot.send_message(message.chat.id, msg, parse_mode="Markdown")
    except Exception as e:
        print(f"Balance Error: {e}")

# ৩. Withdraw Button & Logic
@bot.message_handler(func=lambda m: m.text == "💳 Withdraw")
def withdraw_menu(message):
    try:
        if not check_join(message.from_user.id):
            start_cmd(message)
            return
        
        markup = types.InlineKeyboardMarkup()
        btn_nagad = types.InlineKeyboardButton("📱 Nagad Number Add/Change", callback_data="set_nagad")
        btn_req = types.InlineKeyboardButton("💸 Request Withdraw", callback_data="req_withdraw")
        markup.add(btn_nagad)
        markup.add(btn_req)
        
        info_text = f"💳 **উইথড্র সিস্টেম**\n\n" \
                    f"• সর্বনিম্ন উত্তোলন: **{MIN_WITHDRAW} টাকা**\n" \
                    f"• উইথড্র চার্জ: **{WITHDRAW_CHARGE} টাকা**\n\n" \
                    f"টাকা তুলতে নিচে আপনার নগদ নম্বর সেট করুন এবং উইথড্র রিকোয়েস্ট পাঠান।"
        bot.send_message(message.chat.id, info_text, reply_markup=markup, parse_mode="Markdown")
    except Exception as e:
        print(f"Withdraw Menu Error: {e}")

@bot.callback_query_handler(func=lambda call: call.data == "set_nagad")
def prompt_nagad(call):
    try:
        msg = bot.send_message(call.message.chat.id, "আপনার ১১ ডিজিটের নগদ নম্বরটি লিখে পাঠান:")
        bot.register_next_step_handler(msg, save_nagad_number)
    except Exception as e:
        print(f"Prompt Nagad Error: {e}")

def save_nagad_number(message):
    try:
        num = message.text.strip()
        if len(num) == 11 and num.isdigit():
            set_nagad(message.from_user.id, num)
            bot.send_message(message.chat.id, f"✅ আপনার নগদ নম্বর ({num}) সফলভাবে সেভ হয়েছে!")
        else:
            bot.send_message(message.chat.id, "❌ ভুল নম্বর! সঠিক ১১ ডিজিটের মোবাইল নম্বর দিন।")
    except Exception as e:
        print(f"Save Nagad Error: {e}")

@bot.callback_query_handler(func=lambda call: call.data == "req_withdraw")
def process_withdraw(call):
    try:
        user_id = call.from_user.id
        balance, nagad = get_user(user_id)
        
        if not nagad:
            bot.answer_callback_query(call.id, "❌ আগে আপনার নগদ নম্বর সেভ করুন!", show_alert=True)
            return
            
        if balance < MIN_WITHDRAW:
            bot.answer_callback_query(call.id, f"❌ আপনার পর্যাপ্ত ব্যালেন্স নেই! সর্বনিম্ন {MIN_WITHDRAW} টাকা লাগবে।", show_alert=True)
            return

        msg = bot.send_message(call.message.chat.id, f"কত টাকা উইথড্র করতে চান লিখুন (সর্বনিম্ন {MIN_WITHDRAW} টাকা):")
        bot.register_next_step_handler(msg, submit_withdraw, balance, nagad)
    except Exception as e:
        print(f"Process Withdraw Error: {e}")

def submit_withdraw(message, balance, nagad):
    try:
        amount = float(message.text.strip())
        if amount < MIN_WITHDRAW:
            bot.send_message(message.chat.id, f"❌ সর্বনিম্ন উইথড্র {MIN_WITHDRAW} টাকা।")
            return
        if amount > balance:
            bot.send_message(message.chat.id, "❌ আপনার অ্যাকাউন্টে এতো টাকা নেই!")
            return
            
        final_amount = amount - WITHDRAW_CHARGE
        update_balance(message.from_user.id, -amount)
        
        bot.send_message(
            message.chat.id, 
            f"✅ **আপনার উইথড্র রিকোয়েস্ট সফল হয়েছে!**\n\n"
            f"• মোট উত্তোলন: {amount} টাকা\n"
            f"• উইথড্র চার্জ: {WITHDRAW_CHARGE} টাকা\n"
            f"• আপনি পাবেন: **{final_amount} টাকা**\n"
            f"• নগদ নম্বর: `{nagad}`\n\n"
            f"খুব শীঘ্রই অ্যাডমিন আপনাকে টাকা পাঠিয়ে দেবে।",
            parse_mode="Markdown"
        )
    except ValueError:
        bot.send_message(message.chat.id, "❌ ভুল ইনপุต! শুধুমাত্র সংখ্যা লিখুন।")
    except Exception as e:
        print(f"Submit Withdraw Error: {e}")

# ৪. Gmail Sale Button & Logic
@bot.message_handler(func=lambda m: m.text == "📥 Gmail Sale")
def gmail_sale(message):
    try:
        if not check_join(message.from_user.id):
            start_cmd(message)
            return
        
        msg_text = f"📥 **জিমেইল বিক্রি করুন**\n\n" \
                   f"• প্রতি জিমেইলের দাম: **{GMAIL_SALE_PRICE} টাকা**\n\n" \
                   f"নিচের ফরম্যাটে আপনার জিমেইলের তথ্য দিন:\n" \
                   f"`Email:Password:RecoveryEmail`"
        
        msg = bot.send_message(message.chat.id, msg_text, parse_mode="Markdown")
        bot.register_next_step_handler(msg, receive_gmail)
    except Exception as e:
        print(f"Gmail Sale Error: {e}")

def receive_gmail(message):
    try:
        data = message.text.strip()
        if ":" in data and len(data.split(":")) >= 2:
            conn = sqlite3.connect("bot_database.db", timeout=10)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO gmail_stock (gmail_info) VALUES (?)", (data,))
            conn.commit()
            conn.close()
            
            update_balance(message.from_user.id, GMAIL_SALE_PRICE)
            
            bot.send_message(message.chat.id, f"✅ জিমেইল জমা হয়েছে! আপনার অ্যাকাউন্টে **{GMAIL_SALE_PRICE} টাকা** যোগ করা হয়েছে।", parse_mode="Markdown")
        else:
            bot.send_message(message.chat.id, "❌ ভুল ফরম্যাট! সঠিকভাবে `Email:Password:RecoveryEmail` এভাবে দিন।")
    except Exception as e:
        print(f"Receive Gmail Error: {e}")

# ৫. Gmail Buy Button
@bot.message_handler(func=lambda m: m.text == "🛒 Gmail Buy")
def gmail_buy(message):
    try:
        if not check_join(message.from_user.id):
            start_cmd(message)
            return
        
        buy_info = (
            "🛒 **জিমেইল ক্রয় সংক্রান্ত তথ্য**\n\n"
            "• ১টি জিমেইলের দাম: **২০.০ টাকা**\n\n"
            "আপনি যদি জিমেইল কিনতে চান, তবে দয়া করে আমাদের **Help** অপশনে গিয়ে সরাসরি অ্যাডমিনের সাথে যোগাযোগ করুন।\n\n"
            "📩 আগামী **২৪ ঘণ্টার মধ্যে** আপনাকে রিপ্লাই দেওয়া হবে।"
        )
        
        markup = types.InlineKeyboardMarkup()
        admin_btn = types.InlineKeyboardButton("💬 Contact Admin (Help)", url=f"https://t.me/{ADMIN_USERNAME}")
        markup.add(admin_btn)
        
        bot.send_message(message.chat.id, buy_info, reply_markup=markup, parse_mode="Markdown")
    except Exception as e:
        print(f"Gmail Buy Error: {e}")

# ৬. Help Button
@bot.message_handler(func=lambda m: m.text == "🆘 Help")
def help_menu(message):
    try:
        if not check_join(message.from_user.id):
            start_cmd(message)
            return
        
        help_text = f"🆘 **সাহায্য ও সাপোর্ট**\n\n" \
                    f"আপনার যেকোনো সমস্যা বা প্রশ্নের জন্য সরাসরি অ্যাডমিনের সাথে যোগাযোগ করুন। আগামী ২৪ ঘণ্টার মধ্যে রিপ্লাই দেওয়া হবে।"
                    
        markup = types.InlineKeyboardMarkup()
        admin_btn = types.InlineKeyboardButton("💬 Contact Admin", url=f"https://t.me/{ADMIN_USERNAME}") 
        markup.add(admin_btn)
        
        bot.send_message(message.chat.id, help_text, reply_markup=markup, parse_mode="Markdown")
    except Exception as e:
        print(f"Help Menu Error: {e}")

# ==================== BOT RUNNING (AUTO RESTART PROTECTION) ====================
if __name__ == "__main__":
    print("Bot is running safely with anti-crash protection...")
    while True:
        try:
            bot.infinity_polling(skip_pending=True, timeout=60, long_polling_timeout=60)
        except Exception as e:
            print(f"Network or Polling Error occurred: {e}")
            import time
            time.sleep(5)  # ইন্টারনেট সমস্যা বা কোনো কারণে ডিসকানেক্ট হলে ৫ সেকেন্ড পর আবার অটো স্টার্ট হবে

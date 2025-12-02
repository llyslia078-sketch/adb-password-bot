import hashlib
from datetime import datetime, timedelta, timezone
import telebot

# Твой токен от @BotFather
TOKEN = '8548950461:AAGweKaxBmYr9bCokXjPbjoGHLUFFMkVWO0'
bot = telebot.TeleBot(TOKEN)

def generate_adb_password(vin, timestamp_ms):
    interval_ms = 600000  # 10 минут в миллисекундах

    # Берем последние 6 символов VIN
    if len(vin) < 6:
        return "error: vin length < 6"
    vin_suffix = vin[-6:]

    # Формируем базовую строку
    time_interval = timestamp_ms // interval_ms
    base_string = f"{vin_suffix}&&{time_interval}#"

    # Хеширование
    sha256_hash = hashlib.sha256(base_string.encode('utf-8')).hexdigest().upper()
    md5_hash = hashlib.md5(sha256_hash.encode('utf-8')).hexdigest()

    return md5_hash[-6:] if len(md5_hash) >= 6 else md5_hash


def get_passwords_for_current_time_utc3(vin):
    # Текущее время в UTC+3
    tz = timezone(timedelta(hours=3))
    now = datetime.now(tz)
    current_time_ms = int(now.timestamp() * 1000)

    interval_ms = 600000  # 10 минут
    passwords = []
    time_info = []

    # Индексы: -1 (предыдущий), 0 (нынешний), +1, +2, +3 (следующие)
    for i in [-1, 0, 1, 2, 3]:
        interval_start_time_ms = current_time_ms + (i * interval_ms)
        password = generate_adb_password(vin, interval_start_time_ms)
        passwords.append(password)

        # Преобразуем обратно в datetime для отображения
        interval_start_dt = datetime.fromtimestamp(interval_start_time_ms / 1000, tz=tz)
        time_info.append(interval_start_dt.strftime("%Y-%m-%d %H:%M:%S"))

    return passwords, time_info


# Команда /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "🔑 Бот для генерации ADB паролей\n\nВведите VIN код:")


# Обработка VIN от пользователя
@bot.message_handler(func=lambda message: True)
def handle_vin(message):
    vin = message.text.strip()
    
    # Получаем 5 паролей: 1 предыдущий, 1 нынешний, 3 следующих
    passwords, time_info = get_passwords_for_current_time_utc3(vin)

    response = "=" * 40 + "\n"
    response += f"VIN: {vin}\n"
    response += f"Текущее время (UTC+3): {time_info[1]}\n\n"
    response += "Пароли (по 10-минутным интервалам):\n"
    
    labels = [
        "1. Предыдущий интервал",
        "2. Нынешний интервал",
        "3. Следующий +1",
        "4. Следующий +2",
        "5. Следующий +3"
    ]
    
    for i, pwd in enumerate(passwords):
        response += f"{labels[i]} [{time_info[i]}]: {pwd}\n"
    
    response += "=" * 40 + "\n"
    
    bot.reply_to(message, response)


# Запуск бота
if __name__ == "__main__":
    print("Бот запущен...")
    bot.infinity_polling()
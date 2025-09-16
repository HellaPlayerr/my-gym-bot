import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from datetime import datetime, date
import json
import os


# --- ВСТАВЬ СВОЙ ТОКЕН ЗДЕСЬ ---
TOKEN = os.environ.get('7877477588:AAHTj8NuVz55Drx19M4sRvsTqhmX7MyEQ1c')
# ------------------------------


# Включаем логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# Цели на день
DAILY_GOALS = {
    'pushups': 50,
    'pullups': 15, 
    'squats': 50,
    'hang': 120  # в секундах
}


# Файл для сохранения статистики
STATS_FILE = 'fitness_stats.json'


# Загрузка статистики
def load_stats():
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}


# Сохранение статистики
def save_stats(stats):
    with open(STATS_FILE, 'w') as f:
        json.dump(stats, f)


# Инициализация статистики
stats = load_stats()
if 'streak' not in stats:
    stats['streak'] = 0
if 'last_date' not in stats:
    stats['last_date'] = str(date.today())
if 'max_pushups' not in stats:
    stats['max_pushups'] = 0
if 'max_pullups' not in stats:
    stats['max_pullups'] = 0
if 'max_squats' not in stats:
    stats['max_squats'] = 0
if 'max_hang' not in stats:
    stats['max_hang'] = 0


# Счетчики за текущий день
counters = {
    'pushups': 0,
    'pullups': 0,
    'squats': 0,
    'hang': 0
}


# Проверка и обновление серии дней
def update_streak():
    global stats
    today = str(date.today())
    last_date = stats.get('last_date', '')
    
    if last_date != today:
        # Если последняя запись не сегодня
        try:
            last_date_obj = datetime.strptime(last_date, '%Y-%m-%d').date() if last_date else None
            today_obj = date.today()
            
            if last_date_obj and (today_obj - last_date_obj).days == 1:
                # Если вчера тренировался - увеличиваем серию
                stats['streak'] += 1
            else:
                # Если пропустил день - сбрасываем серию
                stats['streak'] = 1
        except:
            stats['streak'] = 1
        
        stats['last_date'] = today
        save_stats(stats)


# Функция для создания клавиатуры
def create_keyboard():
    keyboard = [
        [InlineKeyboardButton(f"✅ Отжимания: {counters['pushups']}/{DAILY_GOALS['pushups']}", callback_data='pushups_done')],
        [InlineKeyboardButton(f"✅ Подтягивания: {counters['pullups']}/{DAILY_GOALS['pullups']}", callback_data='pullups_done')],
        [InlineKeyboardButton(f"✅ Приседания: {counters['squats']}/{DAILY_GOALS['squats']}", callback_data='squats_done')],
        [InlineKeyboardButton(f"✅ Вис: {counters['hang']}с/{DAILY_GOALS['hang']}с", callback_data='hang_done')],
        [InlineKeyboardButton("📊 Статистика", callback_data='show_stats')],
        [InlineKeyboardButton("🔄 Сбросить день", callback_data='reset_day')]
    ]
    return InlineKeyboardMarkup(keyboard)


# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    update_streak()
    
    await update.message.reply_text(
        '🔥 Твой план на сегодня:\n\n'
        f'50 отжиманий\n'
        f'15 подтягиваний\n'
        f'50 приседаний\n'
        f'2 мин виса\n\n'
        f'📈 Серия дней: {stats["streak"]}\n'
        'Отмечай подходы:',
        reply_markup=create_keyboard()
    )


# Показать статистику
async def show_stats(query):
    stats_text = (
        f"📊 ТВОЯ СТАТИСТИКА:\n\n"
        f"🔥 Серия дней: {stats['streak']}\n"
        f"🏆 Рекорды за день:\n"
        f"   Отжимания: {stats['max_pushups']}\n"
        f"   Подтягивания: {stats['max_pullups']}\n"
        f"   Приседания: {stats['max_squats']}\n"
        f"   Вис: {stats['max_hang']}сек\n\n"
        f"📅 Последняя тренировка: {stats['last_date']}"
    )
    
    await query.edit_message_text(
        text=stats_text,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("⬅️ Назад", callback_data='back_to_main')]
        ])
    )


# Обработка нажатий кнопок
async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    global counters, stats
    
    if query.data == 'pushups_done':
        counters['pushups'] += 5
        message = f"✅ +5 отжиманий! Всего: {counters['pushups']}/{DAILY_GOALS['pushups']}"
        
    elif query.data == 'pullups_done':
        counters['pullups'] += 1
        message = f"✅ +1 подтягивание! Всего: {counters['pullups']}/{DAILY_GOALS['pullups']}"
        
    elif query.data == 'squats_done':
        counters['squats'] += 10
        message = f"✅ +10 приседаний! Всего: {counters['squats']}/{DAILY_GOALS['squats']}"
        
    elif query.data == 'hang_done':
        counters['hang'] += 30
        message = f"✅ +30 секунд виса! Всего: {counters['hang']}с/{DAILY_GOALS['hang']}с"
        
    elif query.data == 'reset_day':
        counters = {key: 0 for key in counters}
        message = "🔄 Прогресс за день сброшен!"
        
    elif query.data == 'show_stats':
        await show_stats(query)
        return
        
    elif query.data == 'back_to_main':
        message = "Возвращаемся к тренировке!"
        await query.edit_message_text(
            text=message + f"\n\n🔥 Дней подряд: {stats['streak']}\nЧего дальше?",
            reply_markup=create_keyboard()
        )
        return
        
    else:
        message = "Неизвестная команда"
    
    # Обновляем сообщение
    await query.edit_message_text(
        text=message + f"\n\n🔥 Дней подряд: {stats['streak']}\nЧего дальше?",
        reply_markup=create_keyboard()
    )


def main():
    application = Application.builder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_click))
    
    application.run_polling()


if __name__ == '__main__':
    main()

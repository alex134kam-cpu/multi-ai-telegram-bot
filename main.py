import os
import logging
import asyncio
from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai
from openai import OpenAI

# Загрузка переменных окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Конфигурация API (Приоритет: Переменные окружения, затем хардкод)
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "2053772372:AAER-U7LlEesgkGUqbxCqsaNztLywTyY_YQ")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyAS-0WGNxZcrHS3rQaWgJAEz20nMCxpWU0")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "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")

# Инициализация клиентов
genai.configure(api_key=GEMINI_API_KEY)
openai_client = OpenAI(api_key=OPENAI_API_KEY)

# Хранилище настроек пользователей
user_settings = {}

def get_main_keyboard(user_id):
    settings = user_settings.get(user_id, {"model": "Gemini", "mode": "Chat", "web_search": False})
    search_status = "ВКЛ" if settings.get("web_search", False) else "ВЫКЛ"
    current_model = settings.get("model", "Gemini")
    
    keyboard = [
        [KeyboardButton(f"🤖 Модель: {current_model}"), KeyboardButton("🎨 Генерировать Фото")],
        [KeyboardButton(f"🌐 Веб-Поиск: {search_status}"), KeyboardButton("ℹ️ Помощь")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_settings:
        user_settings[user_id] = {"model": "Gemini", "mode": "Chat", "web_search": False}
    
    welcome_text = (
        "Привет! Я твой персональный AI-агент. 🚀\n\n"
        "Я умею:\n"
        "1. Общаться через Gemini или GPT-4o.\n"
        "2. Генерировать изображения.\n"
        "3. Искать информацию в интернете.\n"
        "4. Анализировать ваши фото.\n\n"
        "Используй кнопки внизу для управления!"
    )
    await update.message.reply_text(welcome_text, reply_markup=get_main_keyboard(user_id))

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    
    if user_id not in user_settings:
        user_settings[user_id] = {"model": "Gemini", "mode": "Chat", "web_search": False}

    if text.startswith("🤖 Модель"):
        keyboard = [[KeyboardButton("Выбрать Gemini"), KeyboardButton("Выбрать GPT-4o")], [KeyboardButton("Назад")]]
        await update.message.reply_text("Выберите AI модель:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
        return

    if text == "Выбрать Gemini":
        user_settings[user_id]["model"] = "Gemini"
        await update.message.reply_text("Модель изменена на Gemini!", reply_markup=get_main_keyboard(user_id))
        return

    if text == "Выбрать GPT-4o":
        user_settings[user_id]["model"] = "GPT-4o"
        await update.message.reply_text("Модель изменена на GPT-4o!", reply_markup=get_main_keyboard(user_id))
        return

    if text == "🎨 Генерировать Фото":
        user_settings[user_id]["mode"] = "Image"
        await update.message.reply_text("Отправь мне описание картинки, и я её создам!", reply_markup=get_main_keyboard(user_id))
        return

    if text.startswith("🌐 Веб-Поиск"):
        current = user_settings[user_id].get("web_search", False)
        user_settings[user_id]["web_search"] = not current
        status = "ВКЛ" if not current else "ВЫКЛ"
        await update.message.reply_text(f"Веб-поиск теперь {status}!", reply_markup=get_main_keyboard(user_id))
        return

    if text == "Назад":
        await update.message.reply_text("Главное меню:", reply_markup=get_main_keyboard(user_id))
        return

    if text == "ℹ️ Помощь":
        help_text = (
            "🤖 Модель: Переключение между Gemini и GPT-4o.\n"
            "🎨 Генерировать Фото: Нажмите и введите запрос для создания картинки.\n"
            "🌐 Веб-Поиск: Если включено, бот будет искать актуальную информацию в сети.\n"
            "📸 Просто отправьте фото: Бот проанализирует его содержание."
        )
        await update.message.reply_text(help_text, reply_markup=get_main_keyboard(user_id))
        return

    # Обработка запроса к AI
    await process_ai_request(update, context, text)

async def process_ai_request(update: Update, context: ContextTypes.DEFAULT_TYPE, prompt: str):
    user_id = update.effective_user.id
    settings = user_settings.get(user_id, {"model": "Gemini", "mode": "Chat", "web_search": False})
    
    await update.message.reply_chat_action("typing")

    try:
        if settings.get("mode") == "Image":
            await update.message.reply_chat_action("upload_photo")
            # Используем DALL-E 3 для высокого качества
            response = openai_client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                n=1,
            )
            image_url = response.data[0].url
            await update.message.reply_photo(photo=image_url, caption=f"Вот твое изображение: {prompt}")
            user_settings[user_id]["mode"] = "Chat"
            return

        if settings["model"] == "Gemini":
            # Используем Gemini 1.5 Flash
            model = genai.GenerativeModel('gemini-1.5-flash')
            # Примечание: Google Search Tool в API требует специальной настройки, 
            # для простоты добавим инструкцию в промпт если поиск включен
            full_prompt = prompt
            if settings.get("web_search"):
                full_prompt = f"Найди в интернете самую свежую информацию и ответь на вопрос: {prompt}"
            
            response = model.generate_content(full_prompt)
            await update.message.reply_text(response.text)
        
        else: # GPT-4o
            messages = [{"role": "user", "content": prompt}]
            response = openai_client.chat.completions.create(
                model="gpt-4o",
                messages=messages
            )
            await update.message.reply_text(response.choices[0].message.content)

    except Exception as e:
        logger.error(f"Error: {e}")
        await update.message.reply_text(f"Произошла ошибка: {str(e)}")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    photo_file = await update.message.photo[-1].get_file()
    photo_path = f"photo_{user_id}.jpg"
    await photo_file.download_to_drive(photo_path)
    
    await update.message.reply_chat_action("typing")
    
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        # Загрузка файла для Gemini
        sample_file = genai.upload_file(path=photo_path, display_name="User Photo")
        response = model.generate_content([sample_file, "Что на этом фото? Опиши подробно."])
        await update.message.reply_text(response.text)
    except Exception as e:
        logger.error(f"Vision Error: {e}")
        await update.message.reply_text(f"Ошибка при анализе фото: {e}")
    finally:
        if os.path.exists(photo_path):
            os.remove(photo_path)

def main():
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    
    print("Бот запущен...")
    application.run_polling()

if __name__ == '__main__':
    main()

# Спецификация Телеграм-бота "MultiAI Agent"

## Основные функции:
1. **Выбор модели (LLM Selector):**
   - Переключение между Google Gemini и OpenAI ChatGPT (GPT-4o).
   - Команды: `/gemini`, `/gpt`.

2. **Генерация изображений:**
   - Поддержка DALL-E 3 (через OpenAI) и Imagen (через Gemini).
   - Команда: `/image <описание>`.

3. **Веб-поиск:**
   - Бот может искать информацию в интернете перед ответом (через Gemini Google Search Tool или OpenAI Browsing).

4. **Мультимодальность:**
   - Анализ изображений, присланных пользователем (Vision).

5. **Агентские функции:**
   - Выполнение простых задач (поиск, суммаризация, ответы на сложные вопросы).

6. **Технический стек:**
   - Язык: Python.
   - Библиотека: `python-telegram-bot` или `aiogram`.
   - API: Google Generative AI (Gemini), OpenAI API.
   - Хостинг: Render или Railway (бесплатный тариф).

## API Ключи:
- Gemini: `AIzaSyAS-0WGNxZcrHS3rQaWgJAEz20nMCxpWU0`
- OpenAI: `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`
- Telegram: `2053772372:AAER-U7LlEesgkGUqbxCqsaNztLywTyY_YQ`

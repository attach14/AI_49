import requests
from bs4 import BeautifulSoup

def get_courses_from_url(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')

    courses = []
    # Пример для abit.itmo.ru: ищем по тегу и классу
    # Внимание: класс может измениться, проверьте через браузер к нужным элементам
    for tag in soup.find_all('div', class_='curriculum-block-content'):
        # Внутри ищем названия курсов (например, в <li> или <div>)
        items = tag.find_all(['li', 'div'])
        for i in items:
            text = i.get_text(strip=True)
            if text:
                courses.append(text)
    return courses

url_ai = 'https://abit.itmo.ru/program/master/ai'
url_ai_product = 'https://abit.itmo.ru/program/master/ai_product'

import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
import asyncio

API_TOKEN = '8322756414:AAGIjDyhXv5eyvVqA7MCevGROWFRZH4bMvg'

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# Словарь для хранения состояния пользователя и ссылок
user_state = {}

@dp.message(Command("start"))
async def ask_program_links(message: types.Message):
    user_state[message.from_user.id] = {"step": "awaiting_links", "links": []}
    await message.answer("Здравствуйте! Пожалуйста, пришлите ссылки на две магистерские программы, которые вас интересуют. Можно в двух сообщениях.")

@dp.message()
async def collect_links(message: types.Message):
    state = user_state.get(message.from_user.id)
    if not state:
        await message.answer("Пожалуйста, начните с команды /start.")
        return

    if state["step"] == "awaiting_links":
        text = message.text.strip()
        # Очень простая проверка что это ссылка
        if text.startswith('http'):
            state["links"].append(text)
            if len(state["links"]) < 2:
                await message.answer("Ссылка получена. Пришлите еще одну ссылку.")
            else:
                state["step"] = "links_received"
                await message.answer(f"Спасибо! Вот ваши ссылки:\n1. {state['links'][0]}\n2. {state['links'][1]}\n\nТеперь вы можете задать вопрос о сравнивании программ или изучении их учебных планов.")
        else:
            await message.answer("Пожалуйста, пришлите корректную ссылку, начинающуюся с http или https.")
    else:
        await message.answer("Ссылки уже получены! Теперь задайте свои вопросы о программах.")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

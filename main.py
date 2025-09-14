import asyncio
import os

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, Router
from aiogram.filters import Command
from aiogram.types import Message
from langchain_gigachat.chat_models import GigaChat
from langchain_core.prompts import PromptTemplate

load_dotenv()


bot = Bot(token=os.getenv("TELEGRAM_BOT_TOKEN"))
dp = Dispatcher()
router = Router()

llm = GigaChat(
    credentials=os.getenv("GIGACHAT_CREDENTIALS"),
    verify_ssl_certs=False,
    model="GigaChat",
)

# Промпт для модели
prompt_template = PromptTemplate.from_template("Пользователь спрашивает: {question}\nОтвет:")

# Создание последовательности: промпт → модель
chain = prompt_template | llm

@router.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer("Привет! Я бот на основе GigaChat. Нажми кнопку или просто напиши свой вопрос.")

@router.message()
async def handle_message(message: Message) -> None:
    question = message.text
    answer = chain.invoke({"question": question})
    await message.reply(answer.content)


dp.include_router(router)


if __name__ == "__main__":
    try:
        asyncio.run(dp.start_polling(bot))
    except KeyboardInterrupt:
        print("Shutdown requested")
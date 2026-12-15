import os
import asyncio
from dotenv import load_dotenv
from telegram import Bot

load_dotenv()

async def main():
    bot = Bot(os.getenv("BOT_TOKEN"))
    me = await bot.get_me()
    print("Bot username:", me.username)
    await bot.send_message(chat_id=int(os.getenv("ADMIN_ID")), text="Test message from script")
    print("Sent!")

asyncio.run(main())
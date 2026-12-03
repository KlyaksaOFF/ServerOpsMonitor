import asyncio
import logging
import sys

from telethon.sessions import StringSession
from telethon.sync import TelegramClient

logger = logging.Logger(__name__, level=logging.INFO)
logger.addHandler(logging.StreamHandler(sys.stdout))

API_ID = id  # your id
API_HASH = 'hash'  # your hash


async def generator():
    async with TelegramClient(StringSession(), API_ID, API_HASH) as client:
        logger.info("\nYour string session (Строка сессии):\n")

        session_string = client.session.save()
        logger.info("%s", session_string)
        logger.info("\nCopy the line above and save it in a safe place!")


if __name__ == '__main__':
    asyncio.run(generator())

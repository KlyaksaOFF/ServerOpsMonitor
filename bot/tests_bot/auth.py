import asyncio
import logging
import pathlib
import sys
from os import getenv

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.sessions import StringSession

logger = logging.Logger(__name__, level=logging.INFO)
logger.addHandler(logging.StreamHandler(sys.stdout))

load_dotenv()


async def main():
    api_id = int(getenv("API_ID"))
    api_hash = getenv("API_HASH")
    project_root = pathlib.Path(__file__).resolve().parents[2]
    session_path = project_root / 'test_session'

    client = TelegramClient(str(session_path), api_id=api_id, api_hash=api_hash)
    string = StringSession.save(client.session)
    logger.info("%s", string)
    await client.start()
    logger.info("Successfully authorized! Check if the file appears in the project root.")
    await client.disconnect()


if __name__ == '__main__':
    asyncio.run(main())

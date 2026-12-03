import asyncio
import logging

from repositories.server_repository import get_all_servers_autocheck
from services.server_check import result_check_server

logger = logging.getLogger(__name__)


async def auto_check_servers(bot):
    while True:
        try:
            servers = await get_all_servers_autocheck()
            for server in servers or ():
                try:
                    result = await result_check_server(server)
                    await bot.send_message(chat_id=server.user_id, text=result)
                except Exception:
                    logger.exception("Automatic check failed for server %s", server.id)
        except Exception:
            logger.exception("Could not load servers for automatic checks")

        await asyncio.sleep(21600)

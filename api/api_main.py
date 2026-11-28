import asyncio
from os import getenv

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI

from api.exception_handlers import SSHTerminalError, ssh_terminal_exception_handler
from api.routes import admins, check_ip, check_url, login, servers, terminal
from db.db import init_db

app = FastAPI()
load_dotenv()
host = getenv("HOST")
port = int(getenv("PORT"))
app.include_router(servers.router)
app.include_router(login.router)
app.include_router(admins.router)
app.include_router(check_url.router)
app.include_router(check_ip.router)
app.include_router(terminal.router)


app.add_exception_handler(
    SSHTerminalError,
    ssh_terminal_exception_handler
)


async def main() -> None:
    await init_db()
    uvicorn.run("api.api_main:app",
                      host=host,
                      port=port, reload=True)


if __name__ == "__main__":
    asyncio.run(main())
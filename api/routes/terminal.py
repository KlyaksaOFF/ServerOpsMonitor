import asyncio
import time
from dataclasses import dataclass, field
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from paramiko import Channel, SSHClient

from api.routes.login import CurrentUser
from services.server_api_terminal import (
    clean_terminal_output,
    connect_ssh_to_server,
    read_output,
    send_remote_command_terminal,
)

router = APIRouter()
templates = Jinja2Templates(directory="api/templates/terminal")

SESSION_TIMEOUT = 15 * 60


@dataclass
class TerminalSession:
    client: SSHClient
    channel: Channel
    username: str
    expires_at: int = 0
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    timeout: asyncio.TimerHandle | None = None

    def close(self):
        if self.timeout is not None:
            self.timeout.cancel()
        self.client.close()


active_sessions: dict[int, TerminalSession] = {}


def close_session(user_id: int, session: TerminalSession):
    if active_sessions.get(user_id) is session:
        del active_sessions[user_id]
        session.close()


def close_all_sessions():
    for user_id, session in list(active_sessions.items()):
        close_session(user_id, session)


def run_command(channel: Channel, command: str) -> str:
    send_remote_command_terminal(channel, command)
    return clean_terminal_output(read_output(channel))


def render_terminal(request: Request, session: TerminalSession | None, result: str = ""):
    context = {"auth": session is not None, "result": result}
    if session is not None:
        context.update(
            user=session.username,
            expires_at=session.expires_at,
            server_now=time.time_ns() // 1_000_000,
        )
    return templates.TemplateResponse(name="terminal.html", request=request, context=context)


@router.get('/terminal', response_class=HTMLResponse)
async def index_connect_terminal(request: Request, user_id: CurrentUser):
    return render_terminal(request, active_sessions.get(user_id))


@router.post('/terminal')
async def connect_terminal(
        request: Request,
        user_id: CurrentUser,
        ip: Annotated[str, Form()],
        user: Annotated[str, Form()],
        password: Annotated[str, Form()]):

    client, channel = await connect_ssh_to_server(ip, user, password)
    session = TerminalSession(client, channel, user)
    try:
        result = await asyncio.to_thread(run_command, channel, ':')
    except (Exception, asyncio.CancelledError):
        session.close()
        raise

    previous = active_sessions.get(user_id)
    if previous is not None:
        close_session(user_id, previous)
    loop = asyncio.get_running_loop()
    deadline = loop.time() + SESSION_TIMEOUT
    session.expires_at = time.time_ns() // 1_000_000 + SESSION_TIMEOUT * 1000
    session.timeout = loop.call_at(deadline, close_session, user_id, session)
    active_sessions[user_id] = session

    return render_terminal(request, session, result)


@router.post('/terminal/command')
async def command_terminal(user_id: CurrentUser, command: Annotated[str, Form()]):
    session = active_sessions.get(user_id)
    if session is None:
        return {'auth': False, 'result': 'Not connected'}

    async with session.lock:
        if active_sessions.get(user_id) is not session:
            return {'auth': False, 'result': 'Not connected'}
        try:
            result = await asyncio.to_thread(run_command, session.channel, command)
        except (Exception, asyncio.CancelledError):
            close_session(user_id, session)
            raise

    return {'auth': True, 'user': session.username, 'command': command, 'result': result}

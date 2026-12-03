import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, Response

from api.routes.login import CurrentUser
from db.models import ServerList
from repositories.server_repository import get_server_by_id
from utils.utils_servers_api import ResponseApiServers

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get('/', response_class=HTMLResponse)
async def index(request: Request):
    response = ResponseApiServers()
    return await response.index(request=request)


@router.post('/login')
async def login(user: dict, request: Request, response: Response):
    login_response = ResponseApiServers()
    return await login_response.login(
        user=user, response=response, secure=request.url.scheme == "https"
    )


@router.get('/main_menu', response_class=HTMLResponse)
async def main_menu(request: Request):
    response = ResponseApiServers()
    return await response.main_menu(request=request)


@router.get('/servers', response_class=HTMLResponse)
async def servers(request: Request, user_id: CurrentUser):
    response = ResponseApiServers(user_id=user_id)
    return await response.servers(request=request)


@router.get('/servers/add')
async def get_add_server(request: Request, user_id: CurrentUser):
    response = ResponseApiServers(user_id=user_id)
    return await response.get_add_server(request=request)


@router.post('/servers/add')
async def post_add_server(
        user_id: CurrentUser,
        password: Annotated[str, Form()],
        username: Annotated[str, Form()],
        ip: Annotated[str, Form()],
    ):
    try:
        response = ResponseApiServers(user_id=user_id, username=username, password=password, ip=ip)
        return await response.post_add_server()
    except Exception:
        logger.exception('Ошибка post_add_server')
        raise


async def require_server_owner(user_id: int, server_id: int, current_user_id: CurrentUser):
    if user_id != current_user_id:
        raise HTTPException(status_code=404, detail="Server not found")
    server = await get_server_by_id(server_id)
    if server is None or server.user_id != current_user_id:
        raise HTTPException(status_code=404, detail="Server not found")
    return server


OwnedServer = Annotated[ServerList, Depends(require_server_owner)]


@router.post('/servers/{user_id}/{server_id}')
async def check_server(server: OwnedServer):
    response = ResponseApiServers(user_id=server.user_id, server_id=server.id)
    return await response.check_server(server)


@router.delete('/servers/{user_id}/{server_id}')
async def remove_server(server: OwnedServer):
    response = ResponseApiServers(user_id=server.user_id, server_id=server.id)
    return await response.remove_server()


@router.get('/servers/{user_id}/{server_id}', response_class=HTMLResponse)
async def info_server(request: Request, server: OwnedServer):
    response = ResponseApiServers(
        user_id=server.user_id, server_id=server.id, current_user_id=server.user_id
    )
    return await response.info_server(request, server)

from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse

from api.routes.login import require_admin
from utils.utils_admin_api import (
    ResultResponseAndRepository,
)

router = APIRouter()
AdminUser = Annotated[int, Depends(require_admin)]


@router.get('/admin/', response_class=HTMLResponse)
async def admin_main(request: Request, current_user_id: AdminUser):
    response = ResultResponseAndRepository(user_id=current_user_id)
    return await response.util_response_check_admin(request=request)


@router.delete('/admin/{ip}/delete-all', dependencies=[Depends(require_admin)])
async def admin_delete_ip(ip: str):
    return await ResultResponseAndRepository.util_response_remove_all_ip(ip=ip)


@router.get('/admin/permission-menu/')
async def permission_menu(request: Request, current_user_id: AdminUser):
    response = ResultResponseAndRepository(user_id=current_user_id)
    return await response.util_response_permission_menu(request=request)


@router.post('/admin/permission-menu/')
async def permission_menu_add_new_admin(
        current_user_id: AdminUser,
        new_admin_id: Annotated[str, Form()]):
    response = ResultResponseAndRepository(user_id=current_user_id)
    return await response.util_response_permission_menu_add_new_admin(
        current_user_id=current_user_id,
        new_admin_id=new_admin_id)


@router.delete('/admin/permission-menu/{user_id}', dependencies=[Depends(require_admin)])
async def remove_from_admins(user_id: int):
    response = ResultResponseAndRepository(user_id=user_id)
    return await response.util_response_remove_from_admins()
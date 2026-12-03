import logging

from sqlalchemy import distinct, func, select, update

from db.db import async_session
from db.models import ServerList

logger = logging.getLogger(__name__)


async def list_user_connected_servers(user_id):
    logger.debug('Идёт выполнение функции list_user_connected_servers')
    try:
        async with async_session() as session:
            filter_result = await session.execute(
                select(ServerList).filter_by(user_id=user_id)
            )

            servers = filter_result.scalars().all()

        logger.debug('Функция list_user_connected_servers выполнена')
        return servers
    except Exception:
        logger.exception('При выполнении функции list_user_connected_servers возникла ошибка')


async def get_server_by_id(server_id):
    logger.debug('Идёт выполнение функции get_server_by_id')
    try:
        async with async_session() as session:
            filter_result = await session.execute(
                select(ServerList).filter_by(id=server_id)
            )

            server = filter_result.scalar_one_or_none()

        logger.debug('Функция get_server_by_id выполнена')
        return server
    except Exception:
        logger.exception('При выполнении функции get_server_by_id возникла ошибка')


async def create_server(ip, username, password, user_id):
    logger.debug('Идёт выполнение функции create_server')
    try:
        async with async_session() as session:
            server = ServerList(
                user_id=user_id,
                username=username,
                ip=ip,
                password=password,
            )

            session.add(server)
            await session.commit()

        logger.debug('Функция create_server выполнена')
    except Exception:
        logger.exception('При выполнении функции create_server возникла ошибка')


async def check_user_have_server_ip(server_ip, username, user_id):
    logger.debug('Идёт выполнение функции check_user_have_server_ip')
    try:
        async with async_session() as session:
            filter_result = await session.execute(
                select(ServerList).filter_by(
                    ip=server_ip, username=username, user_id=user_id
                )
            )

            server = filter_result.scalar_one_or_none()

        logger.debug('Функция check_user_have_server_ip выполнена')
        return server
    except Exception:
        logger.exception('При выполнении функции check_user_have_server_ip возникла ошибка')


async def added_check_in_table_server(server, ping, uptime, msg):
    logger.debug('Идёт выполнение функции added_check_in_table_server')
    try:
        async with async_session() as session:
            await session.execute(
                update(ServerList).where(ServerList.ip == server.ip)
                .values(ping=ping, uptime=uptime, msg=msg)
            )

            await session.commit()

        logger.debug('Функция added_check_in_table_server выполнена')
    except Exception:
        logger.exception('При выполнении функции added_check_in_table_server возникла ошибка')


async def remove_server_by_server_id(server_id):
    logger.debug('Идёт выполнение функции remove_server_by_server_id')
    try:
        server = await get_server_by_id(server_id)

        async with async_session() as session:
            await session.delete(server)
            await session.commit()

        logger.debug('Функция remove_server_by_server_id выполнена')
    except Exception:
        logger.exception('При выполнении функции remove_server_by_server_id возникла ошибка')


async def get_all_servers_autocheck():
    logger.debug('Идёт выполнение функции get_all_servers_autocheck')
    try:
        async with async_session() as session:
            result = await session.execute(
                select(ServerList).filter_by(autocheck=True)
            )

            servers = result.scalars().all()

        logger.debug('Функция get_all_servers_autocheck выполнена')
        return servers
    except Exception:
        logger.exception('При выполнении функции get_all_servers_autocheck возникла ошибка')


async def process_function_autocheck(server_id):
    logger.debug('Идёт выполнение функции process_function_autocheck')
    try:
        async with async_session() as session:
            filter_process = await session.execute(
                select(ServerList).filter_by(id=server_id)
            )

            server = filter_process.scalar_one_or_none()

            match server.autocheck:
                case True:
                    server.autocheck = False
                    await session.commit()
                case False:
                    server.autocheck = True
                    await session.commit()

        logger.debug('Функция process_function_autocheck выполнена')
    except Exception:
        logger.exception('При выполнении функции process_function_autocheck возникла ошибка')


async def state_autocheck_server(server_id):
    logger.debug('Идёт выполнение функции state_autocheck_server')
    try:
        async with async_session() as session:
            filter_process = await session.execute(
                select(ServerList).filter_by(
                    id=server_id, autocheck=False
                )
            )

            server = filter_process.scalar_one_or_none()

        logger.debug('Функция state_autocheck_server выполнена')
        return '❌Now AutoCheck off❌' if server else '✅Now AutoCheck on✅'
    except Exception:
        logger.exception('При выполнении функции state_autocheck_server возникла ошибка')


async def count_unique_users():
    logger.debug('Идёт выполнение функции count_unique_users')
    try:
        async with async_session() as session:
            filter_process = await session.execute(
                select(func.count(distinct(ServerList.user_id)))
            )

            unique_users = filter_process.scalar()

        logger.debug('Функция count_unique_users выполнена')
        return unique_users
    except Exception:
        logger.exception('При выполнении функции count_unique_users возникла ошибка')


async def count_unique_servers():
    logger.debug('Идёт выполнение функции count_unique_servers')
    try:
        async with async_session() as session:
            filter_process = await session.execute(
                select(func.count(distinct(ServerList.ip)))
            )

            unique_servers = filter_process.scalar()

        logger.debug('Функция count_unique_servers выполнена')
        return unique_servers
    except Exception:
        logger.exception('При выполнении функции count_unique_servers возникла ошибка')


async def all_users_id():
    logger.debug('Идёт выполнение функции all_users_id')
    try:
        async with async_session() as session:
            filter_process = await session.execute(
                select(ServerList.user_id).distinct()
            )

            users_ids = filter_process.scalars().all()

        logger.debug('Функция all_users_id выполнена')
        return users_ids
    except Exception:
        logger.exception('При выполнении функции all_users_id возникла ошибка')


async def all_servers_ip():
    logger.debug('Идёт выполнение функции all_servers_ip')
    try:
        async with async_session() as session:
            filter_process = await session.execute(
                select(ServerList.ip).distinct()
            )

            servers_ip = filter_process.scalars().all()

        logger.debug('Функция all_servers_ip выполнена')
        return servers_ip
    except Exception:
        logger.exception('При выполнении функции all_servers_ip возникла ошибка')


async def remove_all_where_ip(server_ip):
    logger.debug('Идёт выполнение функции remove_all_where_ip')
    try:
        async with async_session() as session:
            result = await session.execute(
                select(ServerList).filter_by(ip=server_ip)
            )

            servers = result.scalars().all()

            if servers:
                for server in servers:
                    await session.delete(server)

                await session.commit()

        logger.debug('Функция remove_all_where_ip выполнена')
    except Exception:
        logger.exception('При выполнении функции remove_all_where_ip возникла ошибка')
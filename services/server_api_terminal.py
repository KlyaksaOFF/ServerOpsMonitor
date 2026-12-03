import asyncio
import logging
import re
import time

import paramiko

from exceptions.ssh import (
    SSHAuthenticationError,
    SSHChannelClosedError,
    SSHCommandTimeoutError,
    SSHConnectionError,
    SSHDecodeError,
    SSHNetworkError,
    SSHProtocolError,
    SSHTimeoutError,
    SSHUnknownError,
)

logger = logging.getLogger(__name__)


marker = '__COMMAND_END_aHR0cHM6Ly9naXRodWIuY29tL0tseWFrc2FPRkYvU2VydmVyT3BzTW9uaXRvcg=='
byte_marker = b'__COMMAND_END_aHR0cHM6Ly9naXRodWIuY29tL0tseWFrc2FPRkYvU2VydmVyT3BzTW9uaXRvcg=='


def connect_terminal(ip, user, password):
    ssh = paramiko.SSHClient()
    connected = False
    try:
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(
            hostname=ip, username=user, password=password,
            timeout=10, banner_timeout=10, auth_timeout=10, channel_timeout=10,
        )
        channel = ssh.invoke_shell()
        channel.settimeout(10)
        connected = True
        return ssh, channel
    except paramiko.AuthenticationException as error:
        raise SSHAuthenticationError(
            'Ошибка авторизации: Неверный логин или пароль'
        ) from error

    except paramiko.ssh_exception.NoValidConnectionsError as error:
        raise SSHConnectionError(
            'Ошибка соединения: Не удалось подключиться к серверу'
        ) from error

    except paramiko.SSHException as error:
        raise SSHProtocolError(
            'Ошибка протокола SSH'
        ) from error

    except TimeoutError as error:
        raise SSHTimeoutError(
            'Превышено время ожидания подключения'
        ) from error

    except OSError as error:
        raise SSHNetworkError(
            'Сетевая или системная ошибка'
        ) from error

    except Exception as error:
        raise SSHUnknownError(
            f'Неизвестная ошибка: {error}'
        ) from error
    finally:
        if not connected:
            ssh.close()


async def connect_ssh_to_server(ip, user, password):
    connection = asyncio.create_task(asyncio.to_thread(connect_terminal, ip, user, password))
    try:
        return await asyncio.shield(connection)
    except asyncio.CancelledError:
        connection.add_done_callback(close_cancelled_connection)
        raise


def close_cancelled_connection(connection):
    if not connection.cancelled() and connection.exception() is None:
        client, _ = connection.result()
        client.close()


def send_remote_command_terminal(channel, command):
    try:
        channel.sendall(f"{command}; "
                     f"printf '\\n%s\\n' '{marker}'"
                     f"\n")
        logger.debug('функция send_remote_command_terminal выполнен.')

    except TimeoutError as error:
        raise SSHCommandTimeoutError(
            'Превышено время ожидания подключения'
        ) from error

    except OSError as error:
        raise SSHNetworkError(
            'Сетевая или системная ошибка'
        ) from error

    except paramiko.SSHException as error:
        raise SSHProtocolError(
            'Ошибка протокола SSH'
        ) from error


def read_output(channel, total_timeout=60.0):
    deadline = time.monotonic() + total_timeout
    logger.debug('устанавливаем deadline для read_output')
    original_timeout = channel.gettimeout()
    logger.debug('запоминаем timeout для read_output')
    try:
        buffer = b""
        logger.debug("Буфер готов: %s", channel.recv_ready())
        while byte_marker not in buffer.splitlines():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise SSHCommandTimeoutError("Превышено время выполнения команды")
            channel.settimeout(remaining)
            chunk = channel.recv(4096)
            if not chunk:
                raise SSHChannelClosedError("SSH-канал был закрыт до завершения команды")
            buffer += chunk
            logger.debug("Buffer накапливает данные в цикле, цикл функции read_output активен")
        logger.debug('Метка найдена, цикл функции read_output возвращает данные...')
        return buffer.decode()

    except paramiko.SSHException as error:
        raise SSHProtocolError(
            'Ошибка протокола SSH'
        ) from error

    except TimeoutError as error:
        raise SSHTimeoutError(
            'Превышено время ожидания подключения'
        ) from error

    except OSError as error:
        raise SSHNetworkError(
            'Сетевая или системная ошибка'
        ) from error

    except UnicodeDecodeError as error:
        raise SSHDecodeError(
            'Сетевая или системная ошибка'
        ) from error

    except Exception as error:
        raise SSHUnknownError(
            f'Неизвестная ошибка: {error}'
        ) from error

    finally:
        channel.settimeout(original_timeout)
        logger.debug('восстанавливаем первоначальный timeout')


async def output(ip, user, password):
    client, channel = await connect_ssh_to_server(ip, user, password)
    try:
        return await asyncio.to_thread(read_output, channel)
    finally:
        client.close()


def clean_terminal_output(text: str) -> str:
    osc_escape = re.compile(
        r'\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)'
    )

    ansi_escape = re.compile(
        r'\x1b(?:\[[0-?]*[ -/]*[@-~]|[@-Z\\-_])'
    )

    text = osc_escape.sub('', text)
    text = ansi_escape.sub('', text)

    return text

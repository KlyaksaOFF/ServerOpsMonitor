import asyncio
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

finished_command = ''
marker = '__COMMAND_END_aHR0cHM6Ly9naXRodWIuY29tL0tseWFrc2FPRkYvU2VydmVyT3BzTW9uaXRvcg=='
byte_marker = b'__COMMAND_END_aHR0cHM6Ly9naXRodWIuY29tL0tseWFrc2FPRkYvU2VydmVyT3BzTW9uaXRvcg=='


def connect_terminal(ip, user, password):
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname=ip, username=user, password=password)
        channel = ssh.invoke_shell()
        return channel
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


async def connect_ssh_to_server(ip, user, password):
    channel = await asyncio.to_thread(
        connect_terminal,
        ip,
        user,
        password)
    return channel


def send_remote_command_terminal(channel, command):
    try:
        channel.send(f"{command}; "
                     f"printf '\\n%s\\n' '{marker}'"
                     f"\n")
        print('функция send_remote_command_terminal выполнен.')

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
    print('устанавливаем deadline для read_output')
    original_timeout = channel.gettimeout()
    print('запоминаем timeout для read_output')
    try:
        buffer = b""
        print("Buffer готов:", channel.recv_ready())
        while byte_marker not in buffer.splitlines():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise SSHCommandTimeoutError("Превышено время выполнения команды")
            channel.settimeout(remaining)
            chunk = channel.recv(4096)
            if not chunk:
                raise SSHChannelClosedError("SSH-канал был закрыт до завершения команды")
            buffer += chunk
            print(repr(chunk))
            print(buffer.splitlines())
            print("Buffer накапливает данные в цикле, цикл функции read_output активен")
        print('Метка найдена, цикл функции read_output возвращает данные...')
        print(buffer.splitlines())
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
        print('восстанавливаем первоначальный timeout')


async def output(ip, user, password):
    channel = await connect_ssh_to_server(ip, user, password)
    output = await asyncio.to_thread(read_output, channel)
    print("функция output завершён")
    return output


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
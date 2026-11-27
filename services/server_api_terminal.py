import asyncio
import re

import paramiko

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
    except paramiko.AuthenticationException:
        raise ValueError('Ошибка авторизации: Неверный логин или пароль')
    except paramiko.ssh_exception.NoValidConnectionsError:
        raise ValueError('Ошибка соединения: Не удалось подключиться к серверу')
    except paramiko.SSHException:
        raise ValueError('Протокол: Ошибка протокола SSH')
    except TimeoutError:
        raise ValueError('Превышено время ожидания подключения')
    except OSError:
        raise ValueError('Сетевая или системная ошибка')
    except Exception as error:
        raise ValueError(f'Неизвестная ошибка: {error}')


async def connect_ssh_to_server(ip, user, password):
    channel = await asyncio.to_thread(
        connect_terminal,
        ip,
        user,
        password)
    return channel


def send_remote_command_terminal(channel, command):
    channel.send(f"{command}; "
                 f"echo {marker}"
                 f"\n")
    print('метод send_remote_command_terminal выполнен.')


def read_output(channel):
    buffer = b""
    print("Buffer готов:", channel.recv_ready())
    while byte_marker not in buffer.splitlines():
        buffer += channel.recv(4096)
        print("Buffer накапливает данные в цикле, цикл метода read_output активен")
    print('Метка найдена, цикл метода read_output возвращает данные...')
    print(buffer.splitlines())
    return buffer.decode()


async def output(ip, user, password):
    channel = await connect_ssh_to_server(ip, user, password)
    output = await asyncio.to_thread(read_output, channel)
    print("метод output завершён")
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
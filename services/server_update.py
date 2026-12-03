import asyncio
import logging

import paramiko
from ansible_runner import run

from utils.utils_password__encryption import EncryptionPassword


logger = logging.getLogger(__name__)


async def detect_sudo_path(server, decrypted_password):
    def detect():
        with paramiko.SSHClient() as ssh:
            ssh.load_system_host_keys()
            ssh.connect(
                hostname=server.ip,
                username=server.username,
                password=decrypted_password,
                look_for_keys=False,
                allow_agent=False,
                timeout=10
            )

            _, stdout, _ = ssh.exec_command('command -v sudo')
            sudo_path = stdout.read().decode().strip()

            if not sudo_path:
                raise RuntimeError('Sudo не найден на сервере')

            _, stdout, _ = ssh.exec_command('sudo --version')
            sudo_version = stdout.read().decode().strip()

            if 'sudo-rs' in sudo_version:
                _, stdout, _ = ssh.exec_command(
                    'test -x /usr/bin/sudo.ws'
                )

                if stdout.channel.recv_exit_status() == 0:
                    sudo_path = '/usr/bin/sudo.ws'

            return sudo_path

    return await asyncio.to_thread(detect)


async def update_server(server):
    logger.debug("Выполняется функция update_server для %s", server.ip)
    decrypted_password = EncryptionPassword().decode(server.password)
    is_root = server.username == 'root'

    extravars = {
        'ansible_user': server.username,
        'ansible_ssh_pass': decrypted_password,
        'ansible_ssh_extra_args':
            '-o PubkeyAuthentication=no '
            '-o PreferredAuthentications=password'
    }

    if not is_root:
        sudo_path = await detect_sudo_path(server, decrypted_password)

        extravars.update({
            'ansible_become_password': decrypted_password,
            'ansible_become_method': 'sudo',
            'ansible_become_user': 'root',
            'ansible_become_exe': sudo_path
        })

    runner_args = {
        'inventory': server.ip,
        'passwords': {'password': decrypted_password},
        'extravars': extravars,
        'playbook': [{
            'hosts': 'all',
            'gather_facts': False,
            'become': not is_root,
            'tasks': [
                {'name': 'apt update', 'command': 'apt update'},
            ]
        }]
    }

    runner = await asyncio.to_thread(run, **runner_args)

    return runner


async def result_update_server(server):
    logger.debug('Выполняется функция result_update_server')
    runner = await update_server(server)

    code = runner.rc
    status = runner.status
    return (
        f"UPDATE: \n\n"
        f"✅ {server.ip} \n\n"
        f"Code: {code}\n"
        f"Status: {status}"
        if code == 0 else
        f"UPDATE: \n\n"
        f"❌ {server.ip} \n\n"
        f"Code error: {code} \n"
        f"Status: {status}"
    )
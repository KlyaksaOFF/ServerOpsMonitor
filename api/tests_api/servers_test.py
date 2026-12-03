import hashlib
import hmac
import re
import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi.testclient import TestClient

from api.api_main import app
from api.routes import login, servers, terminal


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def sign_in(client, monkeypatch, user_id, age=0):
    token = "test-token"
    monkeypatch.setattr(login, "BOT_TOKEN", token)
    payload = {"id": user_id, "auth_date": int(time.time()) - age}
    message = f"auth_date={payload['auth_date']}\nid={user_id}"
    secret = hashlib.sha256(token.encode()).digest()
    payload["hash"] = hmac.new(secret, message.encode(), hashlib.sha256).hexdigest()
    return client.post("/login", json=payload)


@pytest.mark.parametrize("path", ["/", "/main_menu"])
def test_public_page(client, path):
    assert client.get(path).status_code == 200


def test_server_pages_require_signed_login(client, monkeypatch):
    client.cookies.set("user_id", "1")
    assert client.get("/servers").status_code == 401
    assert client.get("/servers/add").status_code == 401
    assert sign_in(client, monkeypatch, 1, age=3601).status_code == 401
    assert sign_in(client, monkeypatch, 1).status_code == 200
    assert client.get("/servers/add").status_code == 200

    token = client.cookies[login.SESSION_COOKIE]
    client.cookies.clear()
    client.cookies.set(login.SESSION_COOKIE, token.replace("1.", "2.", 1))
    assert client.get("/servers/add").status_code == 401


@pytest.mark.parametrize("method", ["GET", "POST", "DELETE"])
def test_server_routes_reject_another_owner(client, monkeypatch, method):
    monkeypatch.setattr(servers, "get_server_by_id", AsyncMock(
        return_value=SimpleNamespace(user_id=2, id=7)
    ))
    sign_in(client, monkeypatch, 1)
    assert client.request(method, "/servers/2/7").status_code == 404
    assert client.request(method, "/servers/1/7").status_code == 404


def test_owner_can_delete_server(client, monkeypatch):
    monkeypatch.setattr(servers, "get_server_by_id", AsyncMock(
        return_value=SimpleNamespace(user_id=1, id=7)
    ))
    remove = AsyncMock()
    monkeypatch.setattr(servers.ResponseApiServers, "remove_server_by_server_id", remove)
    sign_in(client, monkeypatch, 1)
    assert client.delete("/servers/1/7", follow_redirects=False).status_code == 303
    remove.assert_awaited_once_with(7)


@pytest.mark.parametrize("path", ["/admin/127.0.0.1/delete-all", "/admin/permission-menu/2"])
def test_admin_delete_requires_admin(client, monkeypatch, path):
    monkeypatch.setattr(login, "check_admin_user_id", AsyncMock(return_value=None))
    assert client.delete(path).status_code == 401
    sign_in(client, monkeypatch, 1)
    assert client.delete(path).status_code == 403


def test_terminal_sessions_are_isolated_and_closed(client, monkeypatch):
    ssh_client = Mock()
    channel = object()
    connect = AsyncMock(return_value=(ssh_client, channel))
    run = Mock(return_value="output")
    monkeypatch.setattr(terminal, "connect_ssh_to_server", connect)
    monkeypatch.setattr(terminal, "run_command", run)
    credentials = {"ip": "192.0.2.1", "user": "test", "password": "test"}
    assert client.post("/terminal", data=credentials).status_code == 401
    connect.assert_not_awaited()

    sign_in(client, monkeypatch, 1)
    response = client.post("/terminal", data=credentials)
    assert response.status_code == 200
    expires_at = int(re.search(r'data-expires-at="(\d+)"', response.text)[1])
    server_now = int(re.search(r'data-server-now="(\d+)"', response.text)[1])
    assert 0 < expires_at - server_now <= 15 * 60 * 1000
    assert f'data-expires-at="{expires_at}"' in client.get("/terminal").text

    sign_in(client, monkeypatch, 2)
    assert 'data-expires-at=' not in client.get("/terminal").text
    assert client.post("/terminal/command", data={"command": "uptime"}).json()["auth"] is False
    run.assert_called_once_with(channel, ":")

    sign_in(client, monkeypatch, 1)
    reply = client.post("/terminal/command", data={"command": "uptime"}).json()
    assert reply["result"] == "output"
    run.assert_called_with(channel, "uptime")
    client.portal.call(terminal.close_all_sessions)
    ssh_client.close.assert_called_once()

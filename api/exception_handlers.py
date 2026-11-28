from fastapi import Request, status
from fastapi.responses import JSONResponse

from exceptions.ssh import (
    SSHAuthenticationError,
    SSHConnectionError,
    SSHNetworkError,
    SSHProtocolError,
    SSHTerminalError,
    SSHTimeoutError,
    SSHUnknownError,
    SSHCommandTimeoutError,
    SSHDecodeError,
)

SSH_ERROR_MAPPING = {
    SSHAuthenticationError: (status.HTTP_401_UNAUTHORIZED, "ssh_auth_failed"),
    SSHConnectionError: (status.HTTP_502_BAD_GATEWAY, "ssh_connection_failed"),
    SSHProtocolError: (status.HTTP_502_BAD_GATEWAY, "ssh_protocol_error"),
    SSHTimeoutError: (status.HTTP_504_GATEWAY_TIMEOUT, "ssh_timeout"),
    SSHNetworkError: (status.HTTP_503_SERVICE_UNAVAILABLE, "ssh_network_unreachable"),
    SSHUnknownError: (status.HTTP_500_INTERNAL_SERVER_ERROR, "ssh_unknown_error"),
    SSHCommandTimeoutError: (status.HTTP_504_GATEWAY_TIMEOUT, "ssh_command_timeout"),
    SSHDecodeError: (status.HTTP_502_BAD_GATEWAY, "ssh_decode_error"),
}


async def ssh_terminal_exception_handler(request: Request, exc: SSHTerminalError):
    status_code, error_code = SSH_ERROR_MAPPING.get(type(exc),
    (status.HTTP_500_INTERNAL_SERVER_ERROR, "ssh_terminal_error"))

    return JSONResponse(
        status_code=status_code,
        content={
            "error": error_code,
            "detail": str(exc)
        }
    )
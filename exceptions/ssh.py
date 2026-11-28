class SSHTerminalError(Exception):
    pass


class SSHAuthenticationError(SSHTerminalError):
    pass


class SSHConnectionError(SSHTerminalError):
    pass


class SSHProtocolError(SSHTerminalError):
    pass


class SSHTimeoutError(SSHTerminalError):
    pass


class SSHNetworkError(SSHTerminalError):
    pass


class SSHUnknownError(SSHTerminalError):
    pass


class SSHChannelClosedError(SSHTerminalError):
    pass


class SSHDecodeError(SSHTerminalError):
    pass


class SSHCommandTimeoutError(SSHTerminalError):
    pass


class SSHBufferOverflowError(SSHTerminalError):
    pass
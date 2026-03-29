class OddsCliError(Exception):
    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.message = message
        self.exit_code = exit_code


class ConfigError(OddsCliError):
    def __init__(self, message: str) -> None:
        super().__init__(message, exit_code=2)


class UsageError(OddsCliError):
    def __init__(self, message: str) -> None:
        super().__init__(message, exit_code=2)


class TransportError(OddsCliError):
    def __init__(self, message: str) -> None:
        super().__init__(message, exit_code=4)


class ApiError(OddsCliError):
    def __init__(self, message: str, status_code: int) -> None:
        exit_code = 2 if 400 <= status_code < 500 else 3
        super().__init__(message, exit_code=exit_code)
        self.status_code = status_code

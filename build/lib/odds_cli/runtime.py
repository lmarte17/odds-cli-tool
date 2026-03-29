from __future__ import annotations

from dataclasses import dataclass
from typing import Literal
from urllib.parse import urlparse, urlunparse

from .errors import ConfigError

OutputFormat = Literal["json", "table"]
_VALID_OUTPUTS = {"json", "table"}


@dataclass(frozen=True)
class RuntimeOptions:
    base_url: str
    timeout: float
    output: OutputFormat
    envelope: bool


def build_runtime(
    *,
    base_url: str | None,
    timeout: float,
    output: str,
    envelope: bool,
) -> RuntimeOptions:
    if not base_url:
        raise ConfigError(
            "Missing Odds Service URL. Set ODDS_API_BASE_URL or pass --base-url."
        )
    if timeout <= 0:
        raise ConfigError("--timeout must be greater than zero.")

    normalized_output = output.strip().lower()
    if normalized_output not in _VALID_OUTPUTS:
        raise ConfigError("--output must be one of: json, table.")

    return RuntimeOptions(
        base_url=normalize_service_base_url(base_url),
        timeout=timeout,
        output=normalized_output,
        envelope=envelope,
    )


def normalize_service_base_url(value: str) -> str:
    raw = value.strip()
    if not raw:
        raise ConfigError("Base URL cannot be empty.")

    parsed = urlparse(raw)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ConfigError(
            "Base URL must be a valid http or https URL, for example "
            "http://localhost:8000 or https://example.com/api."
        )

    path = parsed.path.rstrip("/")
    if not path:
        normalized_path = "/api"
    elif path.endswith("/api"):
        normalized_path = path
    else:
        normalized_path = f"{path}/api"

    normalized = parsed._replace(path=normalized_path, query="", fragment="")
    return urlunparse(normalized)

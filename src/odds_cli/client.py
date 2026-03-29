from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from .errors import ApiError, TransportError

QUOTA_HEADERS = (
    "x-requests-used",
    "x-requests-remaining",
    "x-requests-last",
)


@dataclass(frozen=True)
class ApiResult:
    body: Any
    status_code: int
    request_url: str
    quota: dict[str, str]


class OddsApiClient:
    def __init__(
        self,
        *,
        base_url: str,
        timeout: float,
        client: httpx.Client | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._client = client

    def get(self, path: str, *, params: dict[str, Any] | None = None) -> ApiResult:
        request_params = prepare_query_params(params or {})
        url = self._build_url(path)

        client = self._client or httpx.Client(
            timeout=self.timeout,
            headers={
                "Accept": "application/json",
                "User-Agent": "odds-cli/0.1.0",
            },
        )
        should_close = self._client is None

        try:
            response = client.get(url, params=request_params)
        except httpx.HTTPError as exc:
            raise TransportError(f"Request failed for {url}: {exc}") from exc
        finally:
            if should_close:
                client.close()

        body = _decode_body(response)
        if response.status_code >= 400:
            detail = extract_error_detail(body)
            raise ApiError(
                f"API request failed with HTTP {response.status_code}: {detail}",
                status_code=response.status_code,
            )

        quota = {
            header: value
            for header, value in response.headers.items()
            if header.lower() in QUOTA_HEADERS
        }
        return ApiResult(
            body=body,
            status_code=response.status_code,
            request_url=str(response.request.url),
            quota=dict(sorted(quota.items())),
        )

    def _build_url(self, path: str) -> str:
        normalized_path = path.lstrip("/")
        return f"{self.base_url}/{normalized_path}"


def prepare_query_params(params: dict[str, Any]) -> dict[str, str]:
    serialized: dict[str, str] = {}

    for key, value in params.items():
        if value is None:
            continue
        if isinstance(value, bool):
            serialized[key] = "true" if value else "false"
            continue
        if isinstance(value, (list, tuple, set)):
            items = [str(item).strip() for item in value if str(item).strip()]
            if items:
                serialized[key] = ",".join(items)
            continue
        text = str(value).strip()
        if text:
            serialized[key] = text

    return serialized


def extract_error_detail(body: Any) -> str:
    if isinstance(body, dict):
        detail = body.get("detail")
        if isinstance(detail, list):
            messages: list[str] = []
            for item in detail:
                if isinstance(item, dict):
                    location = ".".join(str(part) for part in item.get("loc", []))
                    message = str(item.get("msg", "Unknown validation error"))
                    if location:
                        messages.append(f"{location}: {message}")
                    else:
                        messages.append(message)
            if messages:
                return "; ".join(messages)
        if isinstance(detail, str):
            return detail
        if "message" in body:
            return str(body["message"])

    if isinstance(body, str) and body:
        return body

    return "Unknown API error"


def _decode_body(response: httpx.Response) -> Any:
    try:
        return response.json()
    except ValueError as exc:
        text = response.text.strip()
        if response.status_code >= 400:
            return text or "Non-JSON error response"
        raise ApiError(
            f"API response was not valid JSON: {text[:200]}",
            status_code=response.status_code,
        ) from exc

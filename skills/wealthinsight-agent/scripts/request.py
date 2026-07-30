#!/usr/bin/env python3
"""Call the WealthInsight Agent API without exposing the saved Agent Token."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_CREDENTIALS = (
    Path.home() / ".config" / "wealthinsight" / "credentials.json"
)
OFFICIAL_API = "https://getwealthinsight.com/api/v1"
ALLOWED_METHODS = {
    "/agent/me": {"GET"},
    "/agent/context": {"GET"},
    "/agent/assets": {"POST"},
    "/agent/transactions": {"POST"},
    "/agent/expenses": {"POST"},
    "/agent/security-trades": {"POST"},
    "/agent/security-prices/refresh": {"POST"},
    "/agent/stories": {"GET", "POST"},
}


class RequestError(RuntimeError):
    """A safe, user-facing request error."""


def load_credentials(path: Path) -> dict[str, Any]:
    try:
        credentials = json.loads(path.expanduser().read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise RequestError(f"Credentials file not found: {path.expanduser()}") from None
    except (OSError, json.JSONDecodeError) as exc:
        raise RequestError(f"Could not read credentials: {exc}") from None
    token = credentials.get("agent_token")
    api_base = credentials.get("api_base")
    if not isinstance(token, str) or not token.startswith("wiag_"):
        raise RequestError("Credentials do not contain a valid Agent Token")
    if api_base != OFFICIAL_API:
        raise RequestError("Credentials do not use the official WealthInsight API base")
    return credentials


def call_api(
    method: str,
    path: str,
    credentials: dict[str, Any],
    payload: dict[str, Any] | None = None,
    timeout: int = 30,
) -> dict[str, Any] | list[Any]:
    if path not in ALLOWED_METHODS:
        raise RequestError(f"Agent API path is not allowed: {path}")
    method = method.upper()
    if method not in ALLOWED_METHODS[path]:
        raise RequestError(f"{method} is not allowed for {path}")
    if method == "GET" and payload is not None:
        raise RequestError("GET requests cannot include JSON")

    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {credentials['agent_token']}",
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    request = Request(
        f"{credentials['api_base'].rstrip('/')}{path}",
        data=data,
        headers=headers,
        method=method,
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            content_type = response.headers.get_content_type()
            body = response.read().decode("utf-8")
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            detail = json.loads(body).get("detail", body)
        except json.JSONDecodeError:
            detail = body
        raise RequestError(f"WealthInsight returned {exc.code}: {detail}") from None
    except URLError as exc:
        raise RequestError(f"Could not reach WealthInsight: {exc.reason}") from None
    if content_type != "application/json":
        raise RequestError(f"Expected JSON, received {content_type}")
    try:
        result = json.loads(body)
    except json.JSONDecodeError:
        raise RequestError("WealthInsight returned invalid JSON") from None
    if not isinstance(result, (dict, list)):
        raise RequestError("WealthInsight returned an unexpected response")
    return result


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Call WealthInsight with a locally saved Agent Token."
    )
    parser.add_argument("method", choices=("GET", "POST"))
    parser.add_argument("path", choices=sorted(ALLOWED_METHODS))
    parser.add_argument("--json", dest="json_payload", help="JSON object for POST")
    parser.add_argument(
        "--credentials-file", type=Path, default=DEFAULT_CREDENTIALS
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        payload = None
        if args.json_payload is not None:
            payload = json.loads(args.json_payload)
            if not isinstance(payload, dict):
                raise RequestError("--json must be a JSON object")
        result = call_api(
            args.method,
            args.path,
            load_credentials(args.credentials_file),
            payload,
        )
    except (RequestError, json.JSONDecodeError) as exc:
        print(f"Request failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Enroll a WealthInsight account and create a scoped Agent Token."""

from __future__ import annotations

import argparse
import getpass
import json
import os
import secrets
import string
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_API = "https://getwealthinsight.com/api/v1"
DEFAULT_SCOPES = (
    "read:assets",
    "write:assets",
    "read:transactions",
    "write:transactions",
    "read:expenses",
    "write:expenses",
    "read:securities",
    "write:securities",
    "read:runway",
)


class EnrollmentError(RuntimeError):
    """A safe, user-facing enrollment error."""


class ApiClient:
    def __init__(self, base_url: str = DEFAULT_API, timeout: int = 30):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
        bearer: str | None = None,
    ) -> dict[str, Any]:
        headers = {"Accept": "application/json"}
        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(payload).encode("utf-8")
        if bearer:
            headers["Authorization"] = f"Bearer {bearer}"
        request = Request(
            f"{self.base_url}{path}", data=data, headers=headers, method=method
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                content_type = response.headers.get_content_type()
                body = response.read().decode("utf-8")
        except HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            try:
                detail = json.loads(body).get("detail", body)
            except json.JSONDecodeError:
                detail = body
            raise EnrollmentError(f"WealthInsight returned {exc.code}: {detail}") from None
        except URLError as exc:
            raise EnrollmentError(f"Could not reach WealthInsight: {exc.reason}") from None
        if content_type != "application/json":
            raise EnrollmentError(
                f"Expected JSON from WealthInsight, received {content_type}"
            )
        try:
            result = json.loads(body)
        except json.JSONDecodeError:
            raise EnrollmentError("WealthInsight returned invalid JSON") from None
        if not isinstance(result, dict):
            raise EnrollmentError("WealthInsight returned an unexpected response")
        return result


def generate_password(length: int = 28) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    required = [
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.digits),
        secrets.choice("!@#$%^&*"),
    ]
    required.extend(secrets.choice(alphabet) for _ in range(length - len(required)))
    secrets.SystemRandom().shuffle(required)
    return "".join(required)


def expiry_days(value: str) -> int:
    days = int(value)
    if not 1 <= days <= 365:
        raise argparse.ArgumentTypeError("must be between 1 and 365")
    return days


def write_credentials(path: Path, credentials: dict[str, Any]) -> None:
    path = path.expanduser()
    if path.exists() or path.is_symlink():
        raise EnrollmentError(
            f"Credentials file already exists: {path}. Refusing to overwrite it."
        )
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        os.chmod(path.parent, 0o700)
    except OSError:
        pass
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=".wealthinsight-", dir=path.parent
    )
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(credentials, handle, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_name, path)
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass
    except Exception:
        try:
            os.close(descriptor)
        except OSError:
            pass
        try:
            os.unlink(temporary_name)
        except OSError:
            pass
        raise


def enroll(
    *,
    email: str,
    credentials_file: Path,
    token_name: str,
    scopes: list[str],
    expires_in_days: int,
    client: ApiClient,
    confirm_fn=input,
    secret_fn=getpass.getpass,
) -> dict[str, Any]:
    normalized_email = email.strip().lower()
    if "@" not in normalized_email:
        raise EnrollmentError("Enter a valid user-controlled email address")
    if credentials_file.expanduser().exists():
        raise EnrollmentError(
            f"Credentials file already exists: {credentials_file.expanduser()}"
        )

    confirmation = confirm_fn(
        f"Type ENROLL to send a verification code to {normalized_email}: "
    )
    if confirmation != "ENROLL":
        raise EnrollmentError("Enrollment cancelled")

    client.request(
        "POST", "/auth/register/send-code", {"email": normalized_email}
    )
    verification_code = secret_fn("Email verification code: ").strip()
    if not verification_code:
        raise EnrollmentError("Verification code is required")

    password = generate_password()
    registration = client.request(
        "POST",
        "/auth/register/verify",
        {
            "email": normalized_email,
            "password": password,
            "verification_code": verification_code,
        },
    )
    bootstrap_token = registration.get("access_token")
    if not isinstance(bootstrap_token, str) or not bootstrap_token:
        raise EnrollmentError("Registration response did not include an access token")

    token_response = client.request(
        "POST",
        "/agent/tokens",
        {
            "name": token_name,
            "scopes": scopes,
            "expires_in_days": expires_in_days,
        },
        bearer=bootstrap_token,
    )
    agent_token = token_response.get("token")
    if not isinstance(agent_token, str) or not agent_token.startswith("wiag_"):
        raise EnrollmentError("Agent Token response was invalid")

    credentials = {
        "email": normalized_email,
        "account_password": password,
        "agent_token": agent_token,
        "agent_token_name": token_name,
        "scopes": scopes,
        "expires_in_days": expires_in_days,
        "api_base": client.base_url,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    write_credentials(credentials_file, credentials)
    try:
        identity = client.request("GET", "/agent/me", bearer=agent_token)
    except EnrollmentError as exc:
        raise EnrollmentError(
            "The account and Agent Token were created and credentials were saved to "
            f"{credentials_file.expanduser()}, but final validation failed: {exc}"
        ) from None
    return {
        "email": normalized_email,
        "credentials_file": str(credentials_file.expanduser()),
        "scopes": scopes,
        "identity": identity,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    default_credentials = Path.home() / ".config" / "wealthinsight" / "credentials.json"
    parser = argparse.ArgumentParser(
        description="Create a WealthInsight account and scoped Agent Token."
    )
    parser.add_argument("--email", required=True, help="User-controlled email")
    parser.add_argument(
        "--credentials-file",
        type=Path,
        default=default_credentials,
        help=f"Secure output file (default: {default_credentials})",
    )
    parser.add_argument("--token-name", default="Bookkeeping agent")
    parser.add_argument("--expires-in-days", type=expiry_days, default=30)
    parser.add_argument(
        "--scopes",
        default=",".join(DEFAULT_SCOPES),
        help="Comma-separated Agent Token scopes",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    scopes = [scope.strip() for scope in args.scopes.split(",") if scope.strip()]
    try:
        result = enroll(
            email=args.email,
            credentials_file=args.credentials_file,
            token_name=args.token_name,
            scopes=scopes,
            expires_in_days=args.expires_in_days,
            client=ApiClient(),
        )
    except (EnrollmentError, KeyboardInterrupt) as exc:
        print(f"Enrollment failed: {exc}", file=sys.stderr)
        return 1

    print(f"Account ready: {result['email']}")
    print(f"Credentials saved securely to: {result['credentials_file']}")
    print("Agent Token validated successfully; secrets were not printed.")
    print("Log in: https://getwealthinsight.com/pages/login.html")
    print("Manage data: https://getwealthinsight.com/")
    print("Manage Agent access: https://getwealthinsight.com/pages/agent-access.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

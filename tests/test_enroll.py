import importlib.util
import json
import stat
import tempfile
import unittest
from pathlib import Path


SCRIPT = (
    Path(__file__).parents[1]
    / "skills"
    / "wealthinsight-agent"
    / "scripts"
    / "enroll.py"
)
SPEC = importlib.util.spec_from_file_location("wealthinsight_enroll", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class FakeClient:
    base_url = "https://example.test/api/v1"

    def __init__(self, fail_validation=False):
        self.calls = []
        self.fail_validation = fail_validation

    def request(self, method, path, payload=None, bearer=None):
        self.calls.append((method, path, payload, bearer))
        if path == "/auth/register/send-code":
            return {"message": "sent"}
        if path == "/auth/register/verify":
            return {"access_token": "bootstrap-secret", "user": {"id": 7}}
        if path == "/agent/tokens":
            return {"token": "wiag_test-secret", "token_record": {"id": 9}}
        if path == "/agent/me":
            if self.fail_validation:
                raise MODULE.EnrollmentError("temporary network failure")
            return {"user": {"id": 7}, "token": {"id": 9}, "scopes": []}
        raise AssertionError(path)


class EnrollmentTests(unittest.TestCase):
    def test_full_flow_saves_secrets_without_returning_them(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "credentials.json"
            client = FakeClient()
            result = MODULE.enroll(
                email=" User@Example.com ",
                credentials_file=path,
                token_name="My agent",
                scopes=["read:assets", "write:expenses"],
                expires_in_days=30,
                client=client,
                confirm_fn=lambda _: "ENROLL",
                secret_fn=lambda _: "123456",
            )

            self.assertEqual(result["email"], "user@example.com")
            self.assertNotIn("agent_token", result)
            saved = json.loads(path.read_text())
            self.assertEqual(saved["agent_token"], "wiag_test-secret")
            self.assertEqual(saved["email"], "user@example.com")
            self.assertGreaterEqual(len(saved["account_password"]), 8)
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            self.assertEqual(
                [call[1] for call in client.calls],
                [
                    "/auth/register/send-code",
                    "/auth/register/verify",
                    "/agent/tokens",
                    "/agent/me",
                ],
            )
            self.assertEqual(client.calls[-1][3], "wiag_test-secret")

    def test_refuses_to_overwrite_credentials(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "credentials.json"
            path.write_text("{}")
            with self.assertRaises(MODULE.EnrollmentError):
                MODULE.enroll(
                    email="user@example.com",
                    credentials_file=path,
                    token_name="Agent",
                    scopes=["read:assets"],
                    expires_in_days=30,
                    client=FakeClient(),
                    confirm_fn=lambda _: "ENROLL",
                    secret_fn=lambda _: "123456",
                )

    def test_preserves_credentials_when_final_validation_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "credentials.json"
            with self.assertRaisesRegex(
                MODULE.EnrollmentError, "credentials were saved"
            ):
                MODULE.enroll(
                    email="user@example.com",
                    credentials_file=path,
                    token_name="Agent",
                    scopes=["read:assets"],
                    expires_in_days=30,
                    client=FakeClient(fail_validation=True),
                    confirm_fn=lambda _: "ENROLL",
                    secret_fn=lambda _: "123456",
                )
            saved = json.loads(path.read_text())
            self.assertEqual(saved["agent_token"], "wiag_test-secret")

    def test_requires_explicit_confirmation(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(MODULE.EnrollmentError):
                MODULE.enroll(
                    email="user@example.com",
                    credentials_file=Path(directory) / "credentials.json",
                    token_name="Agent",
                    scopes=["read:assets"],
                    expires_in_days=30,
                    client=FakeClient(),
                    confirm_fn=lambda _: "no",
                    secret_fn=lambda _: "123456",
                )


if __name__ == "__main__":
    unittest.main()

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = (
    Path(__file__).parents[1]
    / "skills"
    / "wealthinsight-agent"
    / "scripts"
    / "request.py"
)
SPEC = importlib.util.spec_from_file_location("wealthinsight_request", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class FakeHeaders:
    @staticmethod
    def get_content_type():
        return "application/json"


class FakeResponse:
    headers = FakeHeaders()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    @staticmethod
    def read():
        return b'{"ok": true}'


class RequestTests(unittest.TestCase):
    def test_loads_token_and_calls_allowed_endpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "credentials.json"
            path.write_text(
                json.dumps(
                    {
                        "agent_token": "wiag_test-secret",
                        "api_base": "https://getwealthinsight.com/api/v1",
                    }
                )
            )
            credentials = MODULE.load_credentials(path)
            with patch.object(MODULE, "urlopen", return_value=FakeResponse()) as call:
                result = MODULE.call_api("GET", "/agent/me", credentials)
            self.assertEqual(result, {"ok": True})
            request = call.call_args.args[0]
            self.assertEqual(
                request.get_header("Authorization"), "Bearer wiag_test-secret"
            )

    def test_rejects_unlisted_path_before_network(self):
        credentials = {
            "agent_token": "wiag_test-secret",
            "api_base": "https://getwealthinsight.com/api/v1",
        }
        with self.assertRaises(MODULE.RequestError):
            MODULE.call_api("GET", "/auth/login", credentials)

    def test_allows_security_price_refresh(self):
        credentials = {
            "agent_token": "wiag_test-secret",
            "api_base": "https://getwealthinsight.com/api/v1",
        }
        with patch.object(MODULE, "urlopen", return_value=FakeResponse()) as call:
            MODULE.call_api(
                "POST", "/agent/security-prices/refresh", credentials
            )
        self.assertEqual(call.call_args.args[0].method, "POST")

    def test_rejects_insecure_api_base(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "credentials.json"
            path.write_text(
                json.dumps(
                    {
                        "agent_token": "wiag_test-secret",
                        "api_base": "http://example.test/api/v1",
                    }
                )
            )
            with self.assertRaises(MODULE.RequestError):
                MODULE.load_credentials(path)


if __name__ == "__main__":
    unittest.main()

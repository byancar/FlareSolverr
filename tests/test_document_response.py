import unittest
from unittest.mock import Mock

from document_response import read_document


class DocumentTest(unittest.TestCase):
    def test_status_and_json(self):
        for status in (200, 403, 429, 500, 0, None):
            driver = Mock()
            driver.execute_script.return_value = [status, "application/problem+json", '{"a":"&"}']
            self.assertEqual(read_document(driver, False),
                             (status or 0, {"Content-Type": "application/problem+json"}, '{"a":"&"}'))

    def test_html_and_cookies(self):
        driver = Mock(page_source="<pre>[]</pre>")
        driver.execute_script.return_value = [403, "text/html", None]
        self.assertEqual(read_document(driver, False), (403, {"Content-Type": "text/html"}, driver.page_source))
        self.assertEqual(read_document(driver, True), (403, None, None))

    def test_invalid_json(self):
        for text in ("NaN", "Forbidden", "", "<html>"):
            driver = Mock()
            driver.execute_script.return_value = [200, "application/json", text]
            self.assertEqual(read_document(driver, False), (200, {"Content-Type": "text/plain"}, text))

    def test_diagnostics_are_optional_and_redacted(self):
        import os
        from unittest.mock import patch
        driver = Mock()
        driver.execute_script.return_value = [403, "application/json", '{"message":"Forbidden secret"}']
        for enabled in ("false", "true"):
            with patch.dict(os.environ, LOG_ERROR_CATEGORY=enabled), self.assertLogs(level="INFO") as logs:
                read_document(driver, False)
            line = logs.output[-1]
            self.assertNotIn("secret", line)
            self.assertEqual("category=denied" in line, enabled == "true")

    def test_error_categories(self):
        from document_response import error_category
        cases = [
            ({"message": "Invalid token"}, "invalid_token"),
            ({"message": "TOKEN_INVALID"}, "invalid_token"),
            ({"detail": "invalid-token"}, "invalid_token"),
            ({"message": "Token is invalid."}, "invalid_token"),
            ({"message": "Token invalidation succeeded"}, "unknown"),
            ({"message": "Invalid token format"}, "unknown"),
            ({"code": "FORBIDDEN", "message": "Invalid token"}, "invalid_token"),
            ({"message": "Forbidden secret"}, "denied"),
            ({"detail": "invalid signature"}, "invalid_signature"),
            ({"token": "secret"}, "unknown"),
            ({"message": "Not an invalid token"}, "unknown"),
            ({"status": "403"}, "unknown"),
            ({"error": "Too many requests"}, "rate_limit"),
            ({"code": "FORBIDDEN", "detail": "Invalid signature"}, "invalid_signature"),
        ]
        for data, expected in cases:
            with self.subTest(data=data):
                self.assertEqual(error_category(data), expected)

import unittest
from unittest.mock import MagicMock
from urllib.parse import urlparse, parse_qs
import json
from src.app import CalculatorHandler


class TestHTTPLogic(unittest.TestCase):
    def test_health(self):
        handler = CalculatorHandler(MagicMock(), MagicMock(), MagicMock())
        handler.path = "/health"
        handler._send_json = MagicMock()

        handler.do_GET()
        handler._send_json.assert_called_with(200, {"status": "ok"})

    def test_add_ok(self):
        handler = CalculatorHandler(MagicMock(), MagicMock(), MagicMock())
        handler.path = "/add?a=2&b=3"
        handler._send_json = MagicMock()

        handler.do_GET()
        handler._send_json.assert_called_with(200, {"result": 5.0})

    def test_add_bad(self):
        handler = CalculatorHandler(MagicMock(), MagicMock(), MagicMock())
        handler.path = "/add?a=abc&b=3"
        handler._send_json = MagicMock()

        handler.do_GET()
        args = handler._send_json.call_args[0]
        self.assertEqual(args[0], 400)

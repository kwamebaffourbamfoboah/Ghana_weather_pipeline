import threading
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import MagicMock

import pytest

from extract import ExtractError, date_range, fetch_city, make_session

CITY = {"name": "Testville", "latitude": 1.0, "longitude": 2.0}
START = END = date(2026, 12, 11)


class FlakyHandler(BaseHTTPRequestHandler):
    """A fake API that answers 503 for its first `fail_first` calls, then succeeds."""
    calls = 0
    fail_first = 2

    def do_GET(self):
        type(self).calls += 1
        if type(self).calls <= type(self).fail_first:
            self.send_response(503)
            self.end_headers()
            return
        body = b'{"daily": {"time": ["2026-12-11"]}}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass    # keep the test output quiet


@pytest.fixture
def server_url():
    FlakyHandler.calls = 0
    FlakyHandler.fail_first = 2
    httpd = HTTPServer(("127.0.0.1", 0), FlakyHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_port}"
    httpd.shutdown()
    httpd.server_close()


def config_for(url):
    return {"api_url": url, "timezone": "Africa/Accra",
            "daily_variables": ["temperature_2m_max"]}


def test_retries_a_failing_server_until_it_succeeds(server_url):
    session = make_session(backoff_factor=0)
    result = fetch_city(session, config_for(server_url), CITY, START, END)
    assert result["city"] == "Testville"
    assert FlakyHandler.calls == 3          # two failures, then success


def test_gives_up_after_the_retries_run_out(server_url):
    FlakyHandler.fail_first = 100
    session = make_session(backoff_factor=0)
    with pytest.raises(ExtractError, match="Testville"):
        fetch_city(session, config_for(server_url), CITY, START, END)
    assert FlakyHandler.calls == 5          # the first try plus 4 retries


def test_response_without_daily_section_is_an_error():
    response = MagicMock()
    response.json.return_value = {"error": True, "reason": "bad request"}
    session = MagicMock()
    session.get.return_value = response
    with pytest.raises(ExtractError, match="no 'daily' section"):
        fetch_city(session, config_for("http://unused"), CITY, START, END)


def test_date_range_is_the_last_n_complete_days():
    start, end = date_range(7, today=date(2026, 12, 18))
    assert start == date(2026, 12, 11)
    assert end == date(2026, 12, 17)
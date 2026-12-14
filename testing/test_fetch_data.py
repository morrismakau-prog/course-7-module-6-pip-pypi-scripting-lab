import pytest

requests = pytest.importorskip("requests")  # skip, don't crash, if not installed

from lib import fetch_data as fd  # noqa: E402


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


def test_fetch_data_returns_json_on_200(monkeypatch):
    monkeypatch.setattr(fd.requests, "get", lambda *a, **k: FakeResponse(200, {"title": "hi"}))
    assert fd.fetch_data() == {"title": "hi"}


def test_fetch_data_returns_empty_dict_on_error_status(monkeypatch):
    monkeypatch.setattr(fd.requests, "get", lambda *a, **k: FakeResponse(404, {}))
    assert fd.fetch_data() == {}


def test_fetch_data_returns_empty_dict_when_request_fails(monkeypatch):
    def boom(*a, **k):
        raise requests.ConnectionError("offline")
    monkeypatch.setattr(fd.requests, "get", boom)
    assert fd.fetch_data() == {}

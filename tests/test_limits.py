import json
import os

import pytest
import requests

from pephubclient.connection import resolve_connection
from pephubclient.constants import DEFAULT_BASE_URL, CachedToken
from pephubclient.exceptions import RateLimitError
from pephubclient.files_manager import FilesManager
from pephubclient.helpers import RequestManager
from pephubclient.pacing import Pacer
from pephubclient.pephub_oauth.pephub_oauth import SignIn
from pephubclient.pephubclient import PEPHubClient

BASE = "https://pephub.test/"
RATE_LIMITED = {"detail": {"error": "rate_limited", "message": "Too many requests."}}


def make_response(status: int, body=None, headers: dict | None = None):
    response = requests.Response()
    response.status_code = status
    if isinstance(body, str):
        response._content = body.encode()
    else:
        response._content = json.dumps(body).encode() if body is not None else b""
    response.headers.update(headers or {})
    return response


class FakeTransport:
    """Stands in for requests.request: answers from a queue, records each call."""

    def __init__(self):
        self.answers = []
        self.calls = []

    def __call__(self, method, url, headers=None, json=None, **kwargs):
        self.calls.append(
            {"method": method, "url": url, "headers": headers, "json": json}
        )
        return self.answers.pop(0)


@pytest.fixture(autouse=True)
def no_base_url_env(monkeypatch):
    monkeypatch.delenv("PEPHUB_BASE_URL", raising=False)


@pytest.fixture
def transport(monkeypatch):
    fake = FakeTransport()
    monkeypatch.setattr("pephubclient.helpers.requests.request", fake)
    return fake


@pytest.fixture
def sleeps(monkeypatch):
    waits = []
    monkeypatch.setattr("pephubclient.helpers.time.sleep", waits.append)
    return waits


@pytest.mark.parametrize(
    "stored, auth",
    [
        (CachedToken(token="abc", base_url=BASE), "Bearer abc"),
        (CachedToken(base_url=BASE), None),
        (None, None),
    ],
)
def test_resolve_connection(stored, auth, monkeypatch):
    connection = resolve_connection(stored)
    assert connection.headers.get("Authorization") == auth
    assert connection.base_url == (BASE if stored else DEFAULT_BASE_URL)

    monkeypatch.setenv("PEPHUB_BASE_URL", "https://other.test")
    assert resolve_connection(stored).base_url == "https://other.test/"


@pytest.mark.parametrize(
    "answer, wait",
    [
        (make_response(429, RATE_LIMITED, {"Retry-After": "5"}), 5),
        # nginx's own 429: an HTML page and no Retry-After.
        (make_response(429, "<html>429 Too Many Requests</html>"), 1),
    ],
)
def test_short_rate_limit_is_retried(answer, wait, transport, sleeps):
    transport.answers = [answer, make_response(200, {})]

    response = RequestManager().send_request("GET", f"{BASE}api/v1/projects/a/b")

    assert response.status_code == 200
    assert sleeps == [wait]
    assert len(transport.calls) == 2


@pytest.mark.parametrize(
    "retry_after, calls",
    [
        ("3600", 1),  # too long to wait
        ("5", 4),  # short, but every retry is refused too
    ],
)
def test_rate_limit_raises(retry_after, calls, transport, sleeps):
    transport.answers = [
        make_response(429, RATE_LIMITED, {"Retry-After": retry_after})
        for _ in range(calls)
    ]

    with pytest.raises(RateLimitError) as err:
        RequestManager().send_request("GET", f"{BASE}api/v1/projects/a/b")

    assert err.value.retry_after == int(retry_after)
    assert len(transport.calls) == calls
    assert len(sleeps) == calls - 1


def test_refused_token_is_refreshed_once(token_file, transport, sleeps):
    FilesManager.save_token_data(
        token_file, CachedToken(token="old", refresh_token="r1", base_url=BASE)
    )
    client = PEPHubClient()
    transport.answers = [
        make_response(401, {"detail": {"error": "invalid_token", "message": "x"}}),
        make_response(200, {"jwt_token": "new", "refresh_token": "r2"}),
        make_response(200, {"sample_name": "s1"}),
    ]

    assert client.sample.get("ns", "prj", "default", "s1") == {"sample_name": "s1"}

    first, refresh, retry = transport.calls
    assert first["headers"]["Authorization"] == "Bearer old"
    assert refresh["url"] == f"{BASE}auth/token/refresh"
    assert refresh["json"] == {"refresh_token": "r1"}
    assert "Authorization" not in refresh["headers"]
    assert retry["headers"]["Authorization"] == "Bearer new"
    # The other sub-clients send the new token too.
    assert client.view.connection.headers["Authorization"] == "Bearer new"


def test_refresh_stores_new_pair_atomically(token_file, transport, monkeypatch):
    FilesManager.save_token_data(
        token_file, CachedToken(token="old", refresh_token="r1", base_url=BASE)
    )
    sign_in = SignIn(token_file)
    transport.answers = [
        make_response(200, {"jwt_token": "new", "refresh_token": "r2"})
    ]

    assert sign_in.refresh()

    stored = FilesManager.load_token_data(token_file)
    assert (stored.token, stored.refresh_token, stored.base_url) == ("new", "r2", BASE)
    assert os.listdir(os.path.dirname(token_file)) == ["jwt.toml"]

    # A crash while writing leaves the stored pair whole.
    def crash(*args, **kwargs):
        raise RuntimeError("disk full")

    monkeypatch.setattr("pephubclient.files_manager.toml.dump", crash)
    with pytest.raises(RuntimeError):
        FilesManager.save_token_data(token_file, CachedToken(token="other"))

    stored = FilesManager.load_token_data(token_file)
    assert (stored.token, stored.refresh_token) == ("new", "r2")
    assert os.listdir(os.path.dirname(token_file)) == ["jwt.toml"]


def test_pacer_never_exceeds_the_limit_in_any_minute(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr("pephubclient.pacing.time.monotonic", lambda: now[0])
    monkeypatch.setattr(
        "pephubclient.pacing.time.sleep", lambda s: now.__setitem__(0, now[0] + s)
    )
    pacer = Pacer()
    sent = []
    for _ in range(23):
        pacer.wait(5)
        sent.append(now[0])
        now[0] += 1

    assert sent[:5] == [1000, 1001, 1002, 1003, 1004]  # no wait at first
    assert all(b - a >= 60 for a, b in zip(sent, sent[5:]))


def test_every_client_shares_one_pace(transport, sleeps, monkeypatch):
    monkeypatch.setattr("pephubclient.helpers.ANONYMOUS_PER_MINUTE", 3)
    transport.answers = [make_response(200, {}) for _ in range(4)]
    for _ in range(4):
        PEPHubClient().send_request("GET", f"{BASE}api/v1/projects/a/b")
    assert len(sleeps) == 1

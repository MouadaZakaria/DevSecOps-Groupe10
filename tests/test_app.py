import os
import tempfile

# Use a throw-away database before importing the app
os.environ["USERS_DB"] = os.path.join(tempfile.mkdtemp(), "test_users.db")

import pytest  # noqa: E402

from app import app  # noqa: E402


@pytest.fixture()
def client():
    return app.test_client()


def test_home_has_links_for_scanners(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b'href="/calc' in r.data


def test_user_known_and_unknown(client):
    assert client.get("/user?username=demo").get_json() == [[1, "demo"]]
    assert client.get("/user?username=nobody").get_json() == []


def test_user_sql_injection_returns_nothing(client):
    r = client.get("/user", query_string={"username": "a' OR 1=1--"})
    assert r.status_code == 200
    assert r.get_json() == []


def test_calc_ok_and_rejects_code(client):
    assert client.get("/calc?expr=1%2B1").get_json()["result"] == 2
    assert client.get("/calc?expr=__import__('os')").status_code == 400
    assert client.get("/calc?expr=9**9**9").status_code == 400
    assert client.get("/calc?expr=1/0").status_code == 400


def test_ping_rejects_injection(client):
    assert client.get("/ping?ip=127.0.0.1;id").status_code == 400


def test_security_headers_present(client):
    r = client.get("/hello")
    assert "Content-Security-Policy" in r.headers
    assert r.headers["X-Content-Type-Options"] == "nosniff"

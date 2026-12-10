import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from yoinkit.jobs import JobManager
from yoinkit.web import make_handler


@pytest.fixture()
def server(tmp_path):
    manager = JobManager(output_dir=tmp_path)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), None)
    port = srv.server_address[1]
    srv.RequestHandlerClass = make_handler(manager, port)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield port
    srv.shutdown()


def request(port, path, body=None, headers=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method="POST" if body is not None else "GET",
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def test_page_and_jobs(server):
    status, body = request(server, "/")
    assert status == 200 and b"yoinkit" in body
    status, body = request(server, "/api/jobs")
    assert status == 200 and json.loads(body)["jobs"] == []


def test_rejects_unsupported_link(server):
    status, body = request(server, "/api/download", {"url": "https://example.com/v", "quality": "best"})
    assert status == 400


def test_blocks_other_sites(server):
    status, _ = request(server, "/api/jobs", headers={"Host": "evil.example"})
    assert status == 403
    status, _ = request(server, "/api/open", {}, headers={"Origin": "https://evil.example"})
    assert status == 403


def test_extension_can_download_but_not_quit(server):
    ext = {"Origin": "chrome-extension://abcdefghijklmnop"}
    status, _ = request(server, "/api/jobs", headers=ext)
    assert status == 200
    status, body = request(server, "/api/info", {"url": "not a link"}, headers=ext)
    assert status == 400 and b"Paste" in body  # reached the handler
    for path in ("/api/quit", "/api/open", "/api/clear", "/api/skip"):
        status, _ = request(server, path, {}, headers=ext)
        assert status == 403, path
    status, _ = request(server, "/api/download", {"url": "x"}, headers={"Origin": "https://www.youtube.com"})
    assert status == 403


def test_extension_cors_preflight(server):
    req = urllib.request.Request(f"http://127.0.0.1:{server}/api/download", method="OPTIONS",
                                 headers={"Origin": "moz-extension://1234", "Access-Control-Request-Method": "POST"})
    with urllib.request.urlopen(req) as r:
        assert r.status == 204
        assert r.headers["Access-Control-Allow-Origin"] == "moz-extension://1234"

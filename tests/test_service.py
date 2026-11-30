import json
import unittest
from http import HTTPStatus
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from unittest.mock import patch

from server import MemoHandler

ROOT = Path(__file__).resolve().parents[1]


class MemoServiceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), MemoHandler)
        cls.addClassCleanup(httpd.server_close)
        worker = Thread(target=httpd.serve_forever)
        worker.start()
        cls.addClassCleanup(worker.join)
        cls.addClassCleanup(httpd.shutdown)
        cls.address = httpd.server_address

    def request(self, method, path):
        connection = HTTPConnection(*self.address, timeout=3)
        try:
            connection.request(method, path)
            response = connection.getresponse()
            return response.status, response.headers, response.read()
        finally:
            connection.close()

    def test_static_files(self):
        for path, name, media_type in [
            ("/", "index.html", "text/html; charset=utf-8"),
            ("/style.css", "style.css", "text/css; charset=utf-8"),
        ]:
            with self.subTest(path=path):
                status, headers, body = self.request("GET", path)
                self.assertEqual(status, HTTPStatus.OK)
                self.assertEqual(headers["Content-Type"], media_type)
                self.assertEqual(body, (ROOT / name).read_bytes())

    def test_health_and_commit(self):
        status, headers, body = self.request("GET", "/healthz")
        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(headers["Content-Type"], "application/json")
        self.assertEqual(json.loads(body), {"ok": True})

        commit = "ad24ab62ef14c37089760999b033e17d22cd6f78"
        with patch.dict("os.environ", {"K12_COMMIT": commit}):
            status, headers, body = self.request("GET", "/version")
        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(headers["Content-Type"], "application/json")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(json.loads(body), {"version": commit})

    def test_head_and_unknown_route(self):
        status, headers, body = self.request("HEAD", "/")
        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(int(headers["Content-Length"]), (ROOT / "index.html").stat().st_size)
        self.assertEqual(body, b"")
        status, _, _ = self.request("GET", "/server.py")
        self.assertEqual(status, HTTPStatus.NOT_FOUND)

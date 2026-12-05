import hashlib
import json
import mimetypes
import os
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quality_check import analyse  # noqa: E402

FRONTEND = (HERE.parent / "frontend").resolve()
MAX_BYTES = 10 * 1024 * 1024
ALLOWED = {".csv", ".json"}


def report_bytes(report):
    return json.dumps(report, sort_keys=True, separators=(",", ":")).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json", extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _error(self, code, message):
        self._send(code, json.dumps({"error": message}).encode("utf-8"))

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path == "/":
            path = "/index.html"
        target = (FRONTEND / path.lstrip("/")).resolve()
        if FRONTEND not in target.parents or not target.is_file():
            return self._error(404, "Not found")
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        self._send(200, target.read_bytes(), ctype)

    def do_POST(self):
        if urlparse(self.path).path != "/analyze":
            return self._error(404, "Not found")
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self._error(400, "Bad Content-Length")
        if length <= 0:
            return self._error(400, "Empty file")
        if length > MAX_BYTES:
            return self._error(413, "File too large (limit 10 MB)")
        name = unquote(self.headers.get("X-File-Name", ""))
        suffix = Path(name).suffix.lower()
        if suffix not in ALLOWED:
            return self._error(400, "Only .csv and .json files are supported")
        data = self.rfile.read(length)

        fd, tmp = tempfile.mkstemp(suffix=suffix)
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(data)
            report = analyse(tmp)
        except Exception as e:  # unreadable or malformed file
            return self._error(400, "Could not read the file: " + str(e)[:200])
        finally:
            try:
                os.remove(tmp)
            except OSError:
                pass

        body = report_bytes(report)
        self._send(200, body, "application/json",
                   {"X-Report-SHA256": hashlib.sha256(body).hexdigest()})


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("ME DataTrust running at http://localhost:8000  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()

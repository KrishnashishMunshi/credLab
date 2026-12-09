#!/usr/bin/env python3
"""
Plain-HTTP login lab server. Python 3.8+, standard library only.

PURPOSE: classroom lab for practising passive credential sniffing (tcpdump).
It deliberately serves unencrypted HTTP so form fields travel in cleartext.
Use only on machines/networks you own or are authorised to test, and only
with the fake demo credentials below. Never type a real password into it.

Run:    sudo python3 app.py            # listens on port 80 (what `port http` matches)
        PORT=8080 python3 app.py       # no root needed; then sniff `port 8080`
Login:  student / lab-pass-123
"""
import hmac
import html
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

PORT = int(os.environ.get("PORT", "80"))
DEMO_USER = "student"
DEMO_PASS = "lab-pass-123"
MAX_BODY = 4096

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sniffing Lab Login</title>
<style>
  body{{font-family:system-ui,sans-serif;background:#f4f4f6;margin:0;display:grid;place-items:center;min-height:100vh}}
  main{{background:#fff;padding:2rem;border-radius:8px;box-shadow:0 2px 8px #0002;width:min(92vw,320px)}}
  h1{{font-size:1.25rem;margin:0 0 .25rem}}
  .note{{font-size:.8rem;color:#a40;margin:0 0 1rem}}
  label{{display:block;font-size:.85rem;margin-top:.75rem}}
  input{{width:100%;box-sizing:border-box;padding:.5rem;margin-top:.25rem;font:inherit}}
  button{{margin-top:1rem;width:100%;padding:.6rem;font:inherit;cursor:pointer}}
  .err{{color:#b00;font-size:.85rem;margin-top:.75rem}}
</style>
</head>
<body>
<main>{body}</main>
</body>
</html>
"""

LOGIN_FORM = """
<h1>Sniffing Lab Login</h1>
<p class="note">Lab demo over plain HTTP. Fake credentials only.</p>
<form method="POST" action="/login" autocomplete="off">
  <label>Username <input name="username" required></label>
  <label>Password <input name="password" type="password" required></label>
  <button type="submit">Log in</button>
</form>
{error}
"""

WELCOME = """
<h1>Welcome, {user}!</h1>
<p>Login succeeded. Did your capture see the credentials?</p>
<p><a href="/">Log out</a></p>
"""


def render(body):
    return PAGE.format(body=body).encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    server_version = "LabServer/1.0"

    def _send(self, status, payload):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path.split("?")[0] in ("/", "/login"):
            self._send(200, render(LOGIN_FORM.format(error="")))
        else:
            self._send(404, render("<h1>404</h1><p><a href='/'>Back</a></p>"))

    def do_POST(self):
        if self.path != "/login":
            return self._send(404, render("<h1>404</h1>"))
        try:
            length = min(int(self.headers.get("Content-Length", 0)), MAX_BODY)
        except ValueError:
            length = 0
        form = parse_qs(self.rfile.read(length).decode("utf-8", "replace"))
        user = form.get("username", [""])[0]
        pw = form.get("password", [""])[0]
        ok = hmac.compare_digest(user.encode(), DEMO_USER.encode()) & \
             hmac.compare_digest(pw.encode(), DEMO_PASS.encode())
        if ok:
            self._send(200, render(WELCOME.format(user=html.escape(user))))
        else:
            err = '<p class="err">Invalid username or password.</p>'
            self._send(401, render(LOGIN_FORM.format(error=err)))

    def log_message(self, fmt, *args):
        # request line + status only; bodies (credentials) are never logged
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    try:
        srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    except PermissionError:
        sys.exit(f"Cannot bind port {PORT} without root. Use sudo, or PORT=8080 python3 app.py")
    print(f"Serving plain HTTP on :{PORT}  (demo login: {DEMO_USER} / {DEMO_PASS})")
    srv.serve_forever()
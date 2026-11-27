#!/usr/bin/env python3
"""Mini-game portal. Stdlib-only. Serves static portal + per-game pages."""
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
GAMES = ROOT / "games"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def list_games():
    games = []
    if not GAMES.is_dir():
        return games
    for f in sorted(GAMES.glob("*.html")):
        slug = f.stem
        if not SLUG_RE.match(slug):
            continue
        meta = {"slug": slug, "title": slug.replace("-", " ").title(), "description": ""}
        try:
            text = f.read_text(encoding="utf-8")
            m = re.search(r'<meta[^>]+name="game:title"[^>]+content="([^"]+)"', text)
            if m:
                meta["title"] = m.group(1)
            m = re.search(r'<meta[^>]+name="game:description"[^>]+content="([^"]+)"', text)
            if m:
                meta["description"] = m.group(1)
        except OSError:
            pass
        games.append(meta)
    return games


def portal_page():
    games = list_games()
    cards = []
    for g in games:
        desc = g["description"] or "A tiny game"
        cards.append(f'''
        <a class="card" href="/game/{g["slug"]}">
          <div class="card-title">{esc(g["title"])}</div>
          <div class="card-desc">{esc(desc)}</div>
        </a>''')
    count = len(games)
    body = "".join(cards) if cards else '<p class="empty">No games yet.</p>'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mini-Game Portal</title>
<link rel="stylesheet" href="/static/common.css">
</head>
<body>
<header class="site-header">
  <h1>Mini-Game Portal</h1>
  <p class="tagline">{count} game{'s' if count != 1 else ''} and counting…</p>
</header>
<main class="grid">{body}</main>
<footer class="site-footer"><a href="/api/games">JSON manifest</a></footer>
</body>
</html>'''


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


class Handler(BaseHTTPRequestHandler):
    server_version = "GamePortal/1.0"
    protocol_version = "HTTP/1.1"

    def _send(self, status, body, content_type="text/html; charset=utf-8"):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path, content_type):
        try:
            data = path.read_bytes()
        except OSError:
            self._send(404, "Not found", "text/plain; charset=utf-8")
            return
        self._send(200, data, content_type)

    def do_GET(self):
        url = urlparse(self.path).path
        if url == "/" or url == "/index.html":
            return self._send(200, portal_page())
        if url == "/api/games":
            return self._send(200, json.dumps(list_games(), indent=2), "application/json")
        if url.startswith("/game/"):
            slug = url[len("/game/"):].strip("/")
            if not SLUG_RE.match(slug):
                return self._send(400, "Bad slug", "text/plain; charset=utf-8")
            path = GAMES / (slug + ".html")
            if not path.is_file():
                return self._send(404, "Game not found", "text/plain; charset=utf-8")
            return self._send_file(path, "text/html; charset=utf-8")
        if url.startswith("/static/"):
            rel = url[len("/static/"):]
            path = (STATIC / rel).resolve()
            if not str(path).startswith(str(STATIC.resolve())) or not path.is_file():
                return self._send(404, "Not found", "text/plain; charset=utf-8")
            ctype = {".css": "text/css; charset=utf-8",
                     ".js": "text/javascript; charset=utf-8",
                     ".png": "image/png", ".svg": "image/svg+xml",
                     ".ico": "image/x-icon"}.get(path.suffix, "application/octet-stream")
            return self._send_file(path, ctype)
        return self._send(404, "Not found", "text/plain; charset=utf-8")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    httpd = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Mini-Game Portal running at http://127.0.0.1:{PORT}/", flush=True)
    httpd.serve_forever()

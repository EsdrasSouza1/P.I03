"""Servidor estático em Python equivalente ao server.js para rodar o frontend localmente."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse
import os

ROOT = (Path(__file__).resolve().parent / "public").resolve()
PORT = int(os.environ.get("PORT", 3000))
API_PORT = int(os.environ.get("API_PORT", 5000))

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".ico": "image/x-icon",
}

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Content-Security-Policy": (
        "default-src 'self'; "
        "img-src 'self' data: blob:; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "script-src 'self' 'unsafe-inline'; "
        f"connect-src 'self' http://localhost:{API_PORT} http://127.0.0.1:{API_PORT}"
    ),
}


class PortalHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        pathname = unquote(urlparse(self.path).path)
        requested = "index.html" if pathname == "/" else pathname.lstrip("/")
        target = (ROOT / requested).resolve()

        if target != ROOT and ROOT not in target.parents:
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"Forbidden")
            return

        if not target.is_file():
            self.send_response(404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write("Página não encontrada".encode("utf-8"))
            return

        content = target.read_bytes()
        if target.suffix.lower() == ".html" and API_PORT != 5000:
            snippet = (
                f'<script>window.BARTARIN_API_URL=`${{window.location.protocol}}//${{window.location.hostname||"localhost"}}:{API_PORT}`;</script>'
            ).encode("utf-8")
            content = content.replace(b"</head>", snippet + b"</head>", 1)
        self.send_response(200)
        self.send_header("Content-Type", CONTENT_TYPES.get(target.suffix.lower(), "application/octet-stream"))
        self.send_header("Content-Length", str(len(content)))
        for header, value in SECURITY_HEADERS.items():
            self.send_header(header, value)
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format: str, *args) -> None:
        print(f"[frontend] {self.address_string()} - {format % args}")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), PortalHandler)
    print(f"Pré-visualização do frontend: http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()

"""Behind nginx, record and return the total number of views for a blog post."""

import argparse
import json
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def serve(database, manifest, origin, port):
    with closing(sqlite3.connect(database)) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS post_views (
                post TEXT PRIMARY KEY,
                views INTEGER NOT NULL
            )
        """)

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, data):
            payload = json.dumps(data).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_POST(self):
            if self.path != "/api/post-views":
                self.reply(404, {"error": "Not found"})
                return
            if self.headers.get("Origin") != origin:
                self.reply(403, {"error": "Invalid origin"})
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 4096 or self.headers.get_content_type() != "application/json":
                    raise ValueError
                data = json.loads(self.rfile.read(size))
                post = data.get("post") if isinstance(data, dict) else None
                if not isinstance(post, str):
                    raise ValueError
            except (ValueError, RecursionError):
                self.reply(400, {"error": "Invalid request"})
                return

            try:
                published = json.loads(manifest.read_text(encoding="utf-8"))
                if post not in published:
                    self.reply(404, {"error": "Post not found"})
                    return
                with closing(sqlite3.connect(database)) as connection, connection:
                    views, = connection.execute("""
                        INSERT INTO post_views (post, views) VALUES (?, 1)
                        ON CONFLICT (post) DO UPDATE SET views = views + 1
                        RETURNING views
                    """, (post,)).fetchone()
            except (OSError, ValueError, sqlite3.Error):
                self.reply(503, {"error": "View counter unavailable"})
                return

            self.reply(200, {"views": views})

        def log_request(self, code="-", size="-"):
            pass

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--origin", required=True)
    parser.add_argument("--port", type=int, default=8765)
    serve(**vars(parser.parse_args()))

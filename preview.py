#!/usr/bin/env python3
"""Local preview at http://localhost:4173 (serves /about from about.html, as web hosts do)."""
import http.server, functools, pathlib
DOCS = pathlib.Path(__file__).resolve().parent / 'docs'
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = pathlib.Path(super().translate_path(path))
        return str(p if p.exists() else p.with_name(p.name + '.html'))
    def log_message(self, *a): pass
print('http://localhost:4173')
http.server.ThreadingHTTPServer(('127.0.0.1', 4173), functools.partial(H, directory=str(DOCS))).serve_forever()

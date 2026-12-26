#!/usr/bin/env python3
"""Local preview at http://localhost:4174 (serves /about from about.html, as web hosts do)."""
import http.server, functools, json, pathlib
DOCS = pathlib.Path(__file__).resolve().parent / 'docs'
BASE = json.loads((DOCS.parent / 'content/site.json').read_text())['base_path']
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if BASE and path.startswith(BASE):
            path = path[len(BASE):] or '/'
        p = pathlib.Path(super().translate_path(path))
        return str(p if p.exists() else p.with_name(p.name + '.html'))
    def log_message(self, *a): pass
print('http://localhost:4174' + BASE + '/')
http.server.ThreadingHTTPServer(('127.0.0.1', 4174), functools.partial(H, directory=str(DOCS))).serve_forever()

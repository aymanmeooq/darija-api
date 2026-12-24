import os, sys
from urllib.parse import urlparse, parse_qs, urlencode
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import H

class handler(H):
    def _fix_path(self):
        u = urlparse(self.path)
        q = parse_qs(u.query)
        p = (q.pop('__path', [''])[0] or '').strip('/')
        if p:
            qs = urlencode({k: v[0] for k, v in q.items()})
            self.path = '/' + p + (('?' + qs) if qs else '')
    def do_GET(self):
        self._fix_path(); super().do_GET()
    def do_POST(self):
        self._fix_path(); super().do_POST()
    def do_OPTIONS(self):
        self._fix_path(); super().do_OPTIONS()

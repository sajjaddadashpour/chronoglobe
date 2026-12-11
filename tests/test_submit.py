"""Tests for POST /api/submit. Run: python3 -m unittest -v tests/test_submit.py (stdlib only, no network)."""
import http.client, json, os, sys, tempfile, threading, unittest, uuid
from http.server import ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp()
os.environ['QUEUE_DIR'] = TMP
os.environ['SUBMIT_DAILY_MAX'] = '3'
sys.path.insert(0, ROOT)
import server  # noqa: E402

PNG = b'\x89PNG\r\n\x1a\n' + b'\x00' * 64
HTML = b'<html><script>alert(1)</script></html>'


def form(fields, image=None, filename='map.png'):
    b = uuid.uuid4().hex
    out = b''
    for k, v in fields.items():
        out += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    if image is not None:
        out += (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{filename}"\r\n'
                'Content-Type: application/octet-stream\r\n\r\n').encode() + image + b'\r\n'
    return out + f'--{b}--\r\n'.encode(), f'multipart/form-data; boundary={b}'


class Submit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(('127.0.0.1', 0), server.H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        server.RL.clear()
        server.SUB.update(day='', n=0)

    def post(self, body, ctype, headers=None):
        c = http.client.HTTPConnection('127.0.0.1', self.srv.server_address[1])
        h = {'Content-Type': ctype}
        h.update(headers or {})
        c.request('POST', '/api/submit', body, h)
        r = c.getresponse()
        return r.status, json.loads(r.read())

    FIELDS = {'year': '1500', 'region': 'Persia', 'source': 'An atlas plate, p. 12'}

    def test_accepts_real_image_and_names_it_by_content(self):
        s, d = self.post(*form(self.FIELDS, PNG, filename='evil.html'), headers={'X-Real-IP': '10.0.0.1'})
        self.assertEqual(s, 200)
        rec = [json.loads(l) for l in open(os.path.join(TMP, 'submissions.jsonl'))][-1]
        self.assertTrue(rec['image'].endswith('.png'))

    def test_rejects_non_image(self):
        s, d = self.post(*form(self.FIELDS, HTML, filename='map.png'), headers={'X-Real-IP': '10.0.0.2'})
        self.assertEqual(s, 415)

    def test_forged_forwarded_for_does_not_reset_limit(self):
        for i in range(5):
            self.post(*form(self.FIELDS, HTML), headers={'X-Real-IP': '10.0.0.3', 'X-Forwarded-For': f'1.2.3.{i}'})
        s, d = self.post(*form(self.FIELDS, PNG), headers={'X-Real-IP': '10.0.0.3', 'X-Forwarded-For': '9.9.9.9'})
        self.assertEqual(s, 429)

    def test_global_daily_cap(self):
        for i in range(3):
            self.assertEqual(self.post(*form(self.FIELDS, PNG), headers={'X-Real-IP': f'10.1.0.{i}'})[0], 200)
        self.assertEqual(self.post(*form(self.FIELDS, PNG), headers={'X-Real-IP': '10.1.0.9'})[0], 503)

    def test_kill_switch(self):
        os.environ['SUBMIT_DISABLED'] = '1'
        try:
            self.assertEqual(self.post(*form(self.FIELDS, PNG), headers={'X-Real-IP': '10.2.0.1'})[0], 503)
        finally:
            del os.environ['SUBMIT_DISABLED']


if __name__ == '__main__':
    unittest.main()

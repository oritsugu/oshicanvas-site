"""Exercise actual HTTP routing and LAN-mode startup restrictions."""
import http.client
import http.server
import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('site_preview', ROOT / 'tools/preview.py')
preview = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preview)


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), preview.make_handler())
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def request(self, path, method='GET'):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=5)
        connection.request(method, path)
        response = connection.getresponse()
        result = response.status, dict(response.getheaders()), response.read()
        connection.close()
        return result

    def test_only_public_pages_styles_and_images_are_served(self):
        for prefix in ('', 'en/'):
            for page in ('', 'guide/', 'support/', 'privacy/'):
                status, headers, body = self.request(preview.PREFIX + '/' + prefix + page)
                self.assertEqual(status, 200)
                self.assertIn(b'<html', body)
                self.assertEqual(headers['Cache-Control'], 'no-store')
        for asset in ('styles.css', 'assets/screens/ja/06_calendar.png', 'assets/screens/en/06_calendar.webp', 'assets/badges/app-store-ja.svg'):
            self.assertEqual(self.request(preview.PREFIX + '/' + asset)[0], 200)
        self.assertEqual(self.request('/')[0], 302 if preview.PREFIX else 200)
        for public in ('robots.txt', 'sitemap.xml', 'assets/brand/oritsugu-horizontal-white.svg'):
            self.assertEqual(self.request(preview.PREFIX + '/' + public)[0], 200, public)
        status, _, body = self.request(preview.PREFIX + '/no-such-page/')
        self.assertEqual(status, 404)
        self.assertIn(b'noindex', body)

    def test_repository_qa_and_traversal_are_not_served(self):
        for path in ('.git/config', '.env', 'README.md', 'docs/v1.1-local-review.md',
                     'tools/preview.py', 'tests/check_site.py', 'assets/', 'assets/badges/README.md',
                     '%2e%2e/README.md', 'en/%2e%2e/index.html',
                     'assets/screens/../../../README.md', 'assets/screens/%5c..%5cREADME.md',
                     'assets/screens/ja/06_calendar.png%00'):
            self.assertEqual(self.request(preview.PREFIX + '/' + path)[0], 404, path)
        self.assertEqual(self.request('/__qa/')[0], 404)
        self.assertEqual(self.request('/__qa/report', 'POST')[0], 404)

    def test_lan_mode_rejects_all_interfaces_public_hosts_and_qa(self):
        for args in (['--host', '0.0.0.0'], ['--host', '8.8.8.8'],
                     ['--host', '192.168.0.124'],
                     ['--host', '192.168.0.124', '--allow-subnet', '192.168.1.0/24'],
                     ['--host', '192.168.0.124', '--allow-subnet', '192.168.0.0/24', '--qa-dir', str(ROOT)],
                     ['--allow-subnet', '192.168.0.0/24']):
            run = subprocess.run([sys.executable, str(ROOT / 'tools/preview.py'), *args], capture_output=True, timeout=5)
            self.assertNotEqual(run.returncode, 0, args)

    def test_lan_handler_denies_clients_outside_the_chosen_subnet(self):
        handler = preview.make_handler(allowed_subnet=preview.ipaddress.ip_network('192.168.0.0/24'))
        instance = object.__new__(handler)
        for address, allowed in [('192.168.0.20', True), ('127.0.0.1', True), ('192.168.1.20', False), ('203.0.113.20', False)]:
            instance.client_address = (address, 50000)
            self.assertEqual(instance.client_allowed(), allowed)
        with tempfile.TemporaryDirectory() as temp:
            instance = object.__new__(preview.make_handler(pathlib.Path(temp), preview.ipaddress.ip_network('192.168.0.0/24')))
            instance.client_address = ('192.168.0.20', 50000)
            self.assertNotEqual(instance.translate_path('/__qa/'), temp)


if __name__ == '__main__':
    unittest.main(verbosity=2)

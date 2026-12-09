"""Local/LAN preview of public site files; never serves repository tooling."""
import argparse
import http.server
import ipaddress
import os
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
# Production is served at the subdomain root (https://oshicanvas.oritsugu.com/). Set
# OSHICANVAS_PREFIX=/oshicanvas-site to reproduce the legacy project-site path.
PREFIX = os.environ.get('OSHICANVAS_PREFIX', '').rstrip('/')
PAGE_DIRS = {'', 'en', 'guide', 'en/guide', 'support', 'en/support', 'privacy', 'en/privacy'}
ASSET_TYPES = {'.png', '.webp', '.jpg', '.jpeg', '.svg', '.ico'}
PRIVATE_NETWORKS = tuple(ipaddress.ip_network(n) for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16'))


def make_handler(qa_dir=None, allowed_subnet=None):
    class Handler(http.server.SimpleHTTPRequestHandler):
        def client_allowed(self):
            address = ipaddress.ip_address(self.client_address[0])
            return address.is_loopback or (allowed_subnet is not None and address in allowed_subnet)

        def translate_path(self, path):
            if not self.client_allowed():
                return str(ROOT / '__not_served__')
            path = unquote(urlsplit(path).path)
            if '\\' in path or '\0' in path or any(p in ('.', '..') or p.startswith('.') for p in path.split('/') if p):
                return str(ROOT / '__not_served__')
            if path.startswith('/__qa/') and qa_dir and allowed_subnet is None:
                base, relative = qa_dir.resolve(), path[len('/__qa/'):]
            elif path.startswith(PREFIX + '/'):
                base, relative = ROOT, path[len(PREFIX) + 1:]
                page = relative.rstrip('/')
                is_page = page in PAGE_DIRS or (relative.endswith('index.html') and relative[:-len('index.html')].rstrip('/') in PAGE_DIRS)
                is_asset = relative.startswith(('assets/screens/', 'assets/badges/', 'assets/brand/')) and Path(relative).suffix.lower() in ASSET_TYPES
                if not (is_page or is_asset or relative in ('styles.css', 'robots.txt', 'sitemap.xml', '404.html')):
                    return str(ROOT / '__not_served__')
            else:
                return str(ROOT / '__not_served__')
            target = (base / relative).resolve()
            if not target.is_relative_to(base):
                return str(ROOT / '__not_served__')
            return str(target)

        def do_GET(self):
            if not self.client_allowed():
                self.send_error(403)
                return
            if PREFIX and urlsplit(self.path).path == '/':
                self.send_response(302)
                self.send_header('Location', PREFIX + '/')
                self.end_headers()
                return
            super().do_GET()

        def end_headers(self):
            self.send_header('Cache-Control', 'no-store')
            super().end_headers()

        def list_directory(self, path):
            self.send_error(404)

        def send_error(self, code, message=None, explain=None):
            page = ROOT / '404.html'
            if code == 404 and page.is_file() and self.command == 'GET' and self.client_allowed():
                body = page.read_bytes()
                self.send_response(404)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            super().send_error(code, message, explain)

        def do_POST(self):
            if not self.client_allowed() or self.path != '/__qa/report' or not qa_dir or allowed_subnet is not None:
                self.send_error(404)
                return
            size = int(self.headers.get('Content-Length', 0))
            if not 0 < size < 1000000:
                self.send_error(400)
                return
            import json
            body = self.rfile.read(size)
            json.loads(body)
            (qa_dir / 'browser-report.json').write_bytes(body)
            self.send_response(204)
            self.end_headers()

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default='127.0.0.1', help='Loopback or one explicit private IPv4 address; never 0.0.0.0')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--allow-subnet', help='LAN clients in CIDR notation; required with a LAN host')
    parser.add_argument('--qa-dir', type=Path, help='Optional local QA artifacts; loopback mode only')
    args = parser.parse_args()
    try:
        host = ipaddress.IPv4Address(args.host)
        subnet = ipaddress.IPv4Network(args.allow_subnet) if args.allow_subnet else None
    except ValueError as error:
        parser.error(str(error))
    if not host.is_loopback:
        if not any(host in n for n in PRIVATE_NETWORKS):
            parser.error('Use one private LAN IPv4 address, not a public/all-interface address')
        if subnet is None or host not in subnet or not any(subnet.subnet_of(n) for n in PRIVATE_NETWORKS):
            parser.error('--allow-subnet must be a private LAN subnet containing --host')
        if args.qa_dir:
            parser.error('--qa-dir is available only with the loopback host')
    elif subnet is not None:
        parser.error('--allow-subnet is only for LAN mode')
    server = http.server.ThreadingHTTPServer((str(host), args.port), make_handler(args.qa_dir, subnet))
    print(f'Preview: http://{host}:{args.port}{PREFIX}/', flush=True)
    print(f'Allowed clients: {subnet or "loopback only"}; stop with Ctrl+C', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == '__main__':
    main()

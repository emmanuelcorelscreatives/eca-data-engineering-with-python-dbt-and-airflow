"""Lesson 8 local alternative; synthetic offset pages, never the public API."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import parse_qs, urlsplit

import requests
from ingestion.extract_sources import read_file_batch

ROOT = Path(__file__).resolve().parent


def main():
    products = json.loads((ROOT / 'fixtures/synthetic_products.json').read_text(encoding='utf-8'))
    assert [p['id'] for p in products] == list(range(1, 7))
    calls = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlsplit(self.path)
            query = parse_qs(url.query)
            if url.path != '/products' or query.get('limit') != ['3'] or query.get('skip') not in (['0'], ['3']):
                self.send_error(400)
                return
            skip = int(query['skip'][0])
            calls.append(skip)
            raw = json.dumps({'products': products[skip:skip + 3], 'limit': 3,
                              'skip': skip, 'total': len(products)}, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    # Bind only ephemeral loopback; ignore ambient proxy/netrc settings and redirects.
    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server, requests.Session() as session:
        session.trust_env = False
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            orders = read_file_batch(ROOT / 'data/incoming/orders_2026-11-03.csv', 'utf-8', 3)
            assert [r['order_id'] for r in orders] == ['R-1001', 'R-1002', 'R-1003']
            assert orders[0]['product_name'] == 'Café Mug'
            result = []
            for skip in (0, 3):
                response = session.get(f'http://127.0.0.1:{server.server_port}/products',
                                       params={'limit': 3, 'skip': skip}, timeout=(2, 3),
                                       allow_redirects=False)
                if response.status_code != 200:
                    raise ValueError(f'Fixture request failed: {response.status_code}')
                response.encoding = 'utf-8'
                page = response.json()
                assert page['skip'] == skip and page['limit'] == 3 and page['total'] == 6
                assert len(page['products']) == 3
                result.extend(page['products'])
                print(f'synthetic API skip={skip} limit=3 rows={len(page["products"])}')
            assert calls == [0, 3] and [p['id'] for p in result] == list(range(1, 7))
            print('expected exercise checks satisfied: file_rows=3 api_rows=6 requests=2')
        finally:
            server.shutdown()
            worker.join(timeout=5)


if __name__ == '__main__':
    main()

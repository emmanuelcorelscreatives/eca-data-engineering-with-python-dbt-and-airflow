import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

PAGES = {
    1: {"items": [{"product_id": "P-10", "name": "Notebook", "price": "4.50"}], "next_page": 2},
    2: {"items": [{"product_id": "P-11", "name": "Pencil", "price": "7.25"},
                  {"product_id": "P-12", "name": "Pen", "price": "oops"}], "next_page": None},
}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        query = parse_qs(url.query)
        if url.path != "/products" or set(query) != {"page"} or len(query["page"]) != 1:
            self.send_error(404)
            return
        try:
            page = int(query["page"][0])
        except ValueError:
            self.send_error(400)
            return
        if page not in PAGES:
            self.send_error(404)
            return
        body = json.dumps(PAGES[page], separators=(",", ":")).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Serve the local synthetic catalog")
    parser.add_argument("--port", default=8765, type=int)
    with ThreadingHTTPServer(("127.0.0.1", parser.parse_args().port), Handler) as server:
        print(f"Loopback catalog port: {server.server_port}", flush=True)
        server.serve_forever()

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "agzu_full_dataset.json")

try:
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        AGZU_DATA = json.load(f)
except Exception as e:
    AGZU_DATA = None
    DATA_LOAD_ERROR = str(e)
else:
    DATA_LOAD_ERROR = None


class AGZUHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()

            with open(os.path.join(BASE_DIR, "templates", "index.html"), "rb") as f:
                self.wfile.write(f.read())

        elif self.path == "/static/style.css":
            self.send_response(200)
            self.send_header("Content-type", "text/css; charset=utf-8")
            self.end_headers()

            with open(os.path.join(BASE_DIR, "static", "style.css"), "rb") as f:
                self.wfile.write(f.read())

        elif self.path == "/api/agzu":
            self.send_response(200)
            self.send_header("Content-type", "application/json; charset=utf-8")
            self.end_headers()

            if DATA_LOAD_ERROR:
                error = {"error": f"Не удалось загрузить agzu_full_dataset.json: {DATA_LOAD_ERROR}"}
                self.wfile.write(json.dumps(error, ensure_ascii=False).encode("utf-8"))
            else:
                self.wfile.write(json.dumps(AGZU_DATA, ensure_ascii=False).encode("utf-8"))

        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 Not Found")

    def log_message(self, format, *args):
        print(f"[ЗАПРОС] {self.address_string()} - {format % args}")


def run_server(port=8000):
    server_address = ("", port)
    httpd = HTTPServer(server_address, AGZUHandler)
    print(
        f"""

  http://localhost:{port}

    """
    )
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print(".")


if __name__ == "__main__":
    run_server()


#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.request

API_IP = "{{ api_ip }}"

class WebClient(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()

        # Anropa API-servern
        try:
            api_url = f"http://{API_IP}:8080"
            with urllib.request.urlopen(api_url, timeout=5) as response:
                api_data = response.read().decode('utf-8')
            html = f"<h1>Webbserver (Node 1)</h1><p>Svar från API (Node 2): {api_data}</p>"
        except Exception as e:
            html = f"<h1>Webbserver (Node 1)</h1><p style='color:red'>Kunde inte nå API på {API_IP}. Fel: {e}</p>"

        self.wfile.write(html.encode('utf-8'))

if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 8081), WebClient)
    print("Web Client körs på port 8081...")
    server.serve_forever()

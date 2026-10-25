# Labb 10: Driftsättning av Flerskiktsapplikation

## Mål

Automatisera utrullning av en hel applikationsstack (Frontend + Backend) och konfigurera dem att kommunicera med varandra.

## Arkitektur

- `node2` (Backend/API): Kör ett Python-skript (`api_server.py`) som lyssnar på port 8080 och returnerar ett JSON-svar.
- `node1` (Frontend/Webbserver): Kör ett Python-skript (`web_client.py`) på port 8081 som agerar mellanhand. När en användare anropar `node1`, gör `node1` et HTTP-anrop till `node2` och visar resultatet.

Syftet är att visa hur Ansible kan automatisera konfigurationen av beroenden mellan servrar. Ansible `hostvars` används för att dynamiskt hämta IP-addressen och införa den i skriptet.

## Källkod

### 1. Backend: `api_server.py` (körs på Node 2)

```python
#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

class SimpleAPI(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = {"message": "Hello from node2!"}
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 8080), SimpleAPI)
    print("API Server körs på port 8080...")
    server.serve_forever()

```

### 2. Frontend: `web_client.py` (körs på Node 1)

```python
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

```

### 3. Playbook: `deploy_app.yml`

```yaml
---
- name: Konfigurera API-server (Node 2)
  hosts: node2.local
  become: true
  tasks:
    - name: Kopiera API-skriptet
      ansible.builtin.copy:
        src: api_server.py
        dest: /tmp/api_server.py
        mode: '0755'

    - name: Starta API-servern i bakgrunden
      ansible.builtin.shell: "nohup python3 /tmp/api_server.py > /tmp/api.log 2>&1 &"

- name: Konfigurera Web Client (Node 1)
  hosts: node1.local
  become: true
  tasks:
    - name: Kopiera Web Client-skriptet och skicka med API:ets IP
      ansible.builtin.template:
        src: web_client.py
        dest: /tmp/web_client.py
        mode: '0755'
      vars:
        # Vi hämtar node2:s primära IPv4-adress
        api_ip: "{{ hostvars['node2.local']['ansible_facts']['default_ipv4']['address'] }}"

    - name: Starta Web Client i bakgrunden
      ansible.builtin.shell: "nohup python3 /tmp/web_client.py > /tmp/web.log 2>&1 &"

```

## Verifiering

**Resultat:** Node 1 svarade med HTML som innehöll JSON-datan från Node 2.

### Skärmdump på lyckad kommunikation mellan noderna:

![Flerskiktsapplikation](screenshots/verifiering.png)

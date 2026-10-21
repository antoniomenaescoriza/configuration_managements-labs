# Lab 6: Dynamiska Konfigurationsfiler med Jinja2 Templates

## Mål

Använda Jinja2-mallar för att skapa en dymanisk HTML-sida baserat på Ansible Facts.

## Källkod: `roles/webserver/templates/index.html.j2`

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Server Info - {{ ansible_facts['hostname'] }}</title>
    <style>
        body { font-family: sans-serif; text-align: center; margin-top: 50px; background-color: #f4f4f9; }
        .card { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); display: inline-block; text-align: left; }
        h1 { color: #0066cc; text-align: center; }
        p { font-size: 1.1em; }
    </style>
</head>
<body>
    <div class="card">
        <h1>Välkommen till {{ ansible_facts['hostname'] }}!</h1>
        <p><strong>Hostname:</strong> {{ ansible_facts['hostname'] }}</p>
        <p><strong>IP-Adress:</strong> {{ ansible_facts['default_ipv4']['address'] }}</p>
        <p><strong>Operativsystem:</strong> {{ ansible_facts['distribution'] }} {{ ansible_facts['distribution_version'] }}</p>
    </div>
</body>
</html>

```

## Uppgift i rollen (`tasks/main.yml`)

```yaml
- name: Installera Nginx
  ansible.builtin.package:
    name: nginx
    state: present

- name: Rendera dynamisk index.html från mall
  ansible.builtin.template:
    src: index.html.j2
    dest: /var/www/html/index.html
    owner: www-data
    group: www-data
    mode: "0644"
  notify: Starta om Nginx

- name: Se till att Nginx är startad och körs vid systemstart
  ansible.builtin.service:
    name: nginx
    state: started
    enabled: true
```

## Verifiering

Sidan renderades korrekt och visar hostname, IP och OS:

![Renderad webbsida](screenshots/website.png)

# Lab 3: Min första Playbook & Idempotens

## Mål

Skriva en Playbook (web.yml) som installerar webbservern Nginx på .node1.

## Inventory

```ini
[webservers]
node1.local
```

## Källkod: web.yml

```yaml
- name: Installera och konfigurera Nginx
  hosts: webservers
  become: true

  tasks:
    - name: Installera Nginx-paketet
      ansible.builtin.apt:
        name: nginx
        state: present

    - name: Se till att Nginx är startad och körs vid systemstart
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true
```

## Körning 1

**Kommando:**

```bash
ansible-playbook -i inventory.ini web.yml -K
```

**Utskrift:**

```text
BECOME password: 

PLAY [Installera och konfigurera Nginx] *****************************************************************************************************************************************

TASK [Gathering Facts] **********************************************************************************************************************************************************
ok: [node1.local]

TASK [Installera Nginx-paketet] *************************************************************************************************************************************************
changed: [node1.local]

TASK [Se till att Nginx är startad och körs vid systemstart] ********************************************************************************************************************
ok: [node1.local]

PLAY RECAP **********************************************************************************************************************************************************************
node1.local                : ok=3    changed=1    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
```

## Körning 2

```bash
 ansible-playbook -i inventory.ini web.yml -K
 ```

 **Utskrift:**

 ```text
BECOME password: 

PLAY [Installera och konfigurera Nginx] *****************************************************************************************************************************************

TASK [Gathering Facts] **********************************************************************************************************************************************************
ok: [node1.local]

TASK [Installera Nginx-paketet] *************************************************************************************************************************************************
ok: [node1.local]

TASK [Se till att Nginx är startad och körs vid systemstart] ********************************************************************************************************************
ok: [node1.local]

PLAY RECAP **********************************************************************************************************************************************************************
node1.local                : ok=3    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
```

## Förklaring av körning 2

Körning 2 gav som resultat "changed=0" eftersom Playbooken är en idempotent. Den innebär att en operation ger samma resultat oavsett hur många gånger den körs.

Nginx var redan installerat och var aktiverad, så inget ändrades eller ingen intallation behövdes.

## Verifiering av Nginx körs

- Från node1 via ssh:

```text
sudo systemctl status nginx
[sudo] password for administrator: 
● nginx.service - A high performance web server and a reverse proxy server
     Loaded: loaded (/usr/lib/systemd/system/nginx.service; enabled; preset: enabled)
     Active: active (running) since Thu 2026-10-15 17:05:31 UTC; 25min ago
       Docs: man:nginx(8)
    Process: 7766 ExecStartPre=/usr/sbin/nginx -t -q -g daemon on; master_process on; (code=exited, status=0/SUCCESS)
    Process: 7767 ExecStart=/usr/sbin/nginx -g daemon on; master_process on; (code=exited, status=0/SUCCESS)
   Main PID: 7797 (nginx)
      Tasks: 3 (limit: 4587)
     Memory: 2.4M (peak: 5.8M swap: 516.0K swap peak: 516.0K)
        CPU: 29ms
     CGroup: /system.slice/nginx.service
             ├─7797 "nginx: master process /usr/sbin/nginx -g daemon on; master_process on;"
             ├─7799 "nginx: worker process"
             └─7800 "nginx: worker process"

Oct 15 17:05:31 node1 systemd[1]: Starting nginx.service - A high performance web server and a reverse proxy server...
Oct 15 17:05:31 node1 systemd[1]: Started nginx.service - A high performance web server and a reverse proxy server.
```

## Bevis

**Körning 1:**
![Första körningen](screenshots/first-run.png)

**Körning 2:**
![Andra körningen](screenshots/second-run.png)

**Verifiering-Nginx körs**
![Nginx status](screenshots/nginx-status.png)
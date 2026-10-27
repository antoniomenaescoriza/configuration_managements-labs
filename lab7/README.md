# Lab 7: Secrets Management med Ansible Vault

## Mål

Hantera känsliga data och lösenord på ett säkert sätt i kod genom att använda Ansible Vault (G)
För VG ingår även att automatisera installationen av en databas (MariaDB) och skapa en databasanvändare samt att köra playbook (`demo_node.yml`) med lösenordfil.

## Steg 1: Skapa en variabel-fil

- Här visas innehållet i råformat:

```text
66323166393762366537613162656137356335303133313236373035383339636333353038323666
6130653434396230353237346533613933313466616534630a626137353837663136363032623835
66306563316162313537363439626631373630333131623836653963316536306362666162383565
3236363638313239340a626166353864633539353439653363653132643434643863323761343564
35303062373830633662303137643436356433353062376365316239326266343563323930653165
6631633164336439353838363866343066633036303133383537
```

## Steg 2: Playbook (demo_node.yml)

```yaml
- name: Vault Demo - Spara på målnoden
  hosts: all
  become: true
  tasks:

    - name: Skriv det avkrypterade lösenordet till en fil på noden
      ansible.builtin.copy:
        content: "Lösenordet som hämtades från Vault är: {{ vault_db_password }}\n"
        dest: /tmp/mellanlagrat_losenord.txt
        owner: root
        group: root
        mode: '0600'
```

## Steg 3: Körning av playbook

### Körning av playbook (G-nivå)

Playbooken kördes med flaggan `--ask-vault-pass` för att låsa upp variabeln-filen, samt `-K` för att köra sudo på målnoden.

Här behöver man skriva lösenordet:

```bash
ansible-playbook -i inventory.ini demo_node.yml -K --ask-vault-pass
```

**Resultat:**

```text
demo_node.yml -K --ask-vault-pass
BECOME password:
Vault password:

PLAY [Vault Demo - Spara på målnoden] ******************************************

TASK [Gathering Facts] *********************************************************
ok: [node1.local]
ok: [node2.local]

TASK [Skriv det avkrypterade lösenordet till en fil på noden] ******************
ok: [node1.local]
ok: [node2.local]

PLAY RECAP *********************************************************************
node1.local                : ok=2    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
node2.local                : ok=2    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
```

### Automatiserad körning med lösenordsfil (VG-nivå)

Ansible letar upp filen vault-pass.txt, läser av lösenordet därifrån och låser upp Vault helt automatiskt, utan att behöva skriva själva lösenord i detta fall:

```bash
ansible-playbook -i inventory.ini demo_node.yml -K --vault-password-file vault-pass.txt
```

**Resultat:**

```text
 ansible-playbook -i inventory.ini demo_node.yml -K --vault-password-file vault-pass.txt
BECOME password:

PLAY [Vault Demo - Spara på målnoden] ******************************************

TASK [Gathering Facts] *********************************************************
ok: [node1.local]
ok: [node2.local]

TASK [Skriv det avkrypterade lösenordet till en fil på noden] ******************
ok: [node2.local]
ok: [node1.local]

PLAY RECAP *********************************************************************
node1.local                : ok=2    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
node2.local                : ok=2    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
```

## Steg 4: Verifiering på målnoden

För att verifiera att lösenordet skrevs, loggade vi in på `node1.local` och läste filen:

**Resultat:**

```text
administrator@node1:/tmp$ sudo cat mellanlagrat_losenord.txt
[sudo] password for administrator:
Lösenordet som hämtades från Vault är: xxxx
```

## Rollen `mariadb` (task/main.yml)

Rollen ansvarar för att installera MariaDB och skapa användaren.
För att säkert kunna skapa användaren används `login_unix_socket`.

```yaml
- name: Installera maria-db server
  ansible.builtin.package:
    name: mariadb-server
    state: present

- name: Se till att maria-db är startad
  ansible.builtin.service:
    name: mariadb
    state: started
    enabled: true

- name: Skapa databasanvändare
  community.mysql.mysql_user:
    name: devops_user
    host: "192.168.100.20"
    password: "{{ vault_db_user_password }}"
    state: present
    priv: "*.*:ALL"
    login_unix_socket: /var/run/mysqld/mysqld.sock
  no_log: true
```

## Playbook (`db-playbook.yml`)

Playbooken anropar rollen som körs mot gruppen `[databases]` -> `node2`.

```yaml
- name: Konfigurera databas
  hosts: databases
  become: true
  vars:
    ansible_python_interpreter: /usr/bin/python3
  roles:
    - mariadb
```

## Körning och verifiering

Playbook kördes med en lösenordsfil för Vault (`vault-pass.txt`), som är skyddad av `.gitignore`.

```bash
ansible-playbook -i inventory.ini db-playbook.yml -K --vault-password-file vault-pass.txt
```

```bash
# Från node1:
mariadb -h node2.local -u devops_user -p -e "SHOW DATABASES;"
```

Anslutningen lyckades och användaren kunde lista databaserna:

**Skärmdump på lyckad nätverksanslutning från node1:**
![Databasanslutning från node1](screenshots/node1-db.png)

**Skärmdump på användare på node2:**
![Users från MariaDB](screenshots/users-db.png)

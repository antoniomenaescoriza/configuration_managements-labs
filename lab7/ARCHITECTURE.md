# Arkitekturmotivering & Systemdokumentation

**Författare:** Antonio Mena Escoriza  
**Datum:** 2026/10/27  
**Kurs:** Automation med Ansible

## 1. Systemöversikt & Verktygsval

* **Val av verktyg:** Ansible valdes för denna miljö eftersom det är ett verktyg som är enkelt att använda och kan konfigurera flera servrar (`node1` och `node2`)från en kontrollnod (`controlnode`).
Genom en playbook konfigurerade Ansible sedan MariaDB och skapade databasanvändaren på `node2`. För att möjliggöra kommunikationen installerades MariaDB-klienten manuellt på `node1`, vilket gav webbservern åtkomst att logga in mot databasen på `node2`.

* **Agentless vs. Agent-based:** Ansible använder en push-modell över SSH, vilket innebär att `controlnode` initierar anslutningen till `node1` och `node2` när en playbook körs.

* **Mapp- och rollstruktur:**

```text
├── db-playbook.yml
├── group_vars
│   └── all
│       └── vault.yml
├── inventory.ini
├── playbook.yml
├── roles
│   └── mariadb
│       └── tasks
│           └── main.yml
|
└── vault-pass.txt
```

`db-playbook.yml`: Huvudplaybooken för databasen. Den anropar `mariadb` -rollen och är specifikt riktad mot gruppen `[databases]` som skapades i `inventory.ini`.

`group_vars/all/vault.yml`: Den krypterade filen som innehåller alla hemligheter, databaslösenord i detta fall. Variablerna laddas automatiskt för alla servrar, men filen kan säkert versionshanteras i Git eftersom den är krypterade med `Ansible Vault`.

`inventory.ini`: Definierar grupperna `[servers]`, `[webservers]` och `[databases]`.

`demo_node.yml`: En enkel playbook som användes för att verifiera att Vault-funktionalitet fungerade genom att skriva ut det avkrypterade lösenordet till en fil på målnoden (dest: /tmp/mellanlagrat_losenord.txt).

`roles/mariadb/tasks/main.yml`: Innehåller all logik för databasservern. Här installeras MariaDB och databasanvändaren (`devops_user`) skapas. För att skapa användaren säkert används `login_unix_socket` och `no_log: true` för att dölja lösenordet i terminalen.

## 2. Säkerhet & Hemligheter (Secrets Management)

* **Ansible Vault:** För att hantera känslig data, såsom databaslösenord, används `Ansible Vault`. Istället för att spara lösenord i klartext i playbooks, krypteras de i en separat fil (`vault.yml`).
Filen krypteras med ett huvudlösenord och kan därefter säkert versionshanteras i Git utan att hemlig data exponeras. Denna lösenordsfil exkluderas från Git via `.gitignore` för att förhindra läckage.

* **Behörighetshöjning & SSH:** SSH-nycklar används för all kommunikation mellan `controlnode` och målnoderna. Detta eliminerar behovet av lösenord i klartext. Vi använder `become: true` för att säkerställa att Ansible inte körs som root i onödan.
För att ytterligare skydda känsliga uppgifter användes `no_log: true` på tasken som skapar databasanvändaren. Detta förhindrar att lösenordet skrivs ut i terminalen eller i loggar under körning.

## 3. Skalbarhet & Dynamik

* **Dynamiska vs. Statiska Inventories:** Vi använder en statisk `inventory.ini`:

```text
[servers]
node1.local
node2.local

[webservers]
node1.local

[databases]
node2.local
```

## 4. Drift, Optimering & Återhämtning

* **Idempotens:** Även om Playbooken körs flera gånger visar alltid samma önskade tillstånd. I detta fall innebär att när databasen och användaren `devops_user` väl hade skapats, resulterade i `changed=0` eftersom systemet redan var i rätt tillstånd, det vill säga, vi skapade förut och efter att köra playbooken fick vi samma resultat.
Samma sak observerades när vi körde `demo_node.yml` för att skriva ut lösenordet från `vault.yml` till målnoderna. Eftersom filen redan hade skapats vid en tidigare körning, gjordes inga ändringar (`changed=0`). Detta bevisar att playbooken är idempotent och säker att köra upprepade gånger.

* **Felsökning & Verifiering:** I denna lab verifierades databasanslutningen genom att använda MariaDB-klienten från `node1` för att ansluta till databasanvändaren `devops_user` som finns i  `node2`:

```bash
# Från node1:
mariadb -h node2.local -u devops_user -p -e "SHOW DATABASES;"
```

`mariadb`: MariaDB klientprogram.

`-h node2.local`: `h` står för "host" och `node2.local` är målet, där databasen ligger.

`-u devops_user`: `-u` står för "user" (användare) och `devops_user` är den databasanvändare som vi skapade med hjälp av Ansible-roll.

`-p`: Lösenordet (password) som finns i `vault.yml` utan att det syns på skärmen.

`-e "SHOW DATABASES;"`: `-e` står för "execute" för att köra kommandot direkt och sedan stänga anslutningen istället för att öppna en interaktiv MariaDB-prompt.

![Databasanslutning från node1](screenshots/node1-db.png)

## Hantering av lösenordsfil

För att automatisera körningarna användes en lokal lösenordsfil `vault-pass.txt` istället för att manuellt skriva in lösenordet varje gång.

Vid körning av playbooks användes kommandot:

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

För att verifiera att lösenordet skrevs, loggade vi in på `node1.local` och läste filen:

**Resultat:**

```text
administrator@node1:/tmp$ sudo cat mellanlagrat_losenord.txt
[sudo] password for administrator:
Lösenordet som hämtades från Vault är: xxxx
```

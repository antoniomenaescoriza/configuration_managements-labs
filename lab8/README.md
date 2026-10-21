# Lab 8: Hantering av CMDB och Configuration Items (CIs)

## Mål

Identifiera Configuration Items (CIs) coh generera en strukturerad rapport med Ansible.
För VG ingår även att analysera beroenden (impact) samt utökad insamling av systeminformation (installerade paket, hårddisk och uptid).

## 1. Playbook och Mall

För att automatisera CMDB-rapporten används en playbook som samlar in systemfakta och en jinja2-mall för att formatera utskriften.

### `playbook-cmdb.yaml`

```yaml
- name: Samla in facts och generera CMDB-rapport
  hosts: all
  become: true
  tasks:
    - name: Samla in paketinformation
      ansible.builtin.package_facts:
        manager: auto

    - name: Skapa Markdown-rapport per server på controlnode
      ansible.builtin.template:
        src: inventory_hostname_report.md.j2
        dest: "./reports/inventory_report_{{ inventory_hostname }}.md"
      delegate_to: localhost
```

### `templates/inventory_hostname_report.md.j2`

```markdown
## CMDB Rapport - {{ inventory_hostname }}

## Systeminformation
- **hostname:** {{ ansible_facts['hostname'] }}
- **Operativsystem:** {{ ansible_facts['distribution'] }} {{ ansible_facts['distribution_version'] }}
- **CPU:** {{ ansible_facts['processor_cores'] }}
- **RAM Totalt:** {{ ansible_facts['memtotal_mb'] }} MB
- **RAM Ledigt:** {{ ansible_facts['memfree_mb'] }} MB

## Hårddiskinformation
{% for mount in ansible_facts['mounts'] %}
{% if mount['mount'] == '/' %}
- **Filsystem (/):** {{ mount['size_total'] | human_readable }} Totalt, {{ mount['size_available'] | human_readable }} Ledigt
{% endif %}
{% endfor %}

## Upptid
{% set uptime = ansible_facts['uptime_seconds'] | int %}
{% set hours = (uptime // 3600) %}
{% set minutes = ((uptime % 3600) // 60) %}
{% set seconds = (uptime % 60) %}
- **Tid sedan senaste omstart:** {{ "%02d timmar, %02d minuter och %02d sekunder" | format(hours, minutes, seconds) }}

## Installerade paket
{% for pkg in ansible_facts['packages'] | dictsort %}
- {{ pkg[0] }} ({{ pkg[1][0]['version'] }})
{% endfor %}
```

## 2. CMDB - Relation mellan servrar

Alla servrar kan prata med varandra eftersom de befinner sig i samma nätverk (192.168.100.0/24) och kan kommunicera med varandra via ICMP (ping). Dock finns det ett specifikt funktionellt beroende: node1 (webbservern) är beroende av node2 (databasen) för att kunna hämta och spara data. Controlnode har ingen funktionell roll i själva tjänsten, utan används endast för drift och automatisering.

### Impact-analys

**Scenario A: `controlnode` kraschar**

- Direkt effekt: Man kan inte längre köra Ansible för att automatisera miljön.
- Användare som surfar märker inte på websidan (som skapas av Nginx på node1).
- Impact för IT-driften som inte kan styra längre via controlnode.

**Scenario B: `node1` (Webbserver) kraschar**

- Direkt effekt: Användaren kan inte längre nå webbsidan.
- Effekt på `node2`: Databasen fortsätter att köra som vanligt, men tar emot noll förfrågningar.
- Impact för slutanvändaren, som inte kan surfa längre.

**Scenario C: `node2` (Databasen) kraschar**

- Direkt effekt: `node1` kan fortfarande visa den statiska webbsidan, men allt som kräver data (inloggning exempelvis) misslyckas.
- Effekten på `node1`: Webbservern kan inte hämta information från databasen.
- Impact: Hela applikationen blir i praktiken obrukbar.

### Verifiering av beroende

För att bevisa beroendet mellan `node1` och `node2` skapade jag en enkel databas (labb_db) och en användare (test_user) på `node2` och gjorde en testanslutning från `node1`.
OBS! Man kan inte nå `node2` på port 3306 eftersom MariaDB lyssnar bara på localhost som default säkerhet. Jag ändrade till `bind-address = 0.0.0.0` så att `node1` kan nå databasen.

Kommando från `node1`:

```bash
 mariadb -h node2.local -u test_user -p -e "SHOW DATABASES";
```

OBS! `mariadb-client` installerades på `node1` för att kunna ansluta sig till databasen som finns i `node2` (Databas Server).

**Databas-anslutningen:**
![Databasberoende](screenshots/connect-db.png)

Ifall man pausar mariadb från `node2` tjänsten får `node1` inte ansluta till databasen.

`node2:`

```bash
sudo systemctl stop mariadb
```

`node1:`

```bash
 mariadb -h node2.local -u test_user -p -e "SHOW DATABASES";
```

**Misslyckade anslutning till databasen:**

![Databasberoende](screenshots/error.png)

## 3. Hur informationen kopplas till en CMDB

En CMDB (Configuration Management Database) är en central databas som lagrar information om alla Configuration Items (CIs) i en IT-miljö, det vil säga alla komponenter som behövs för att leverera en tjänst (servrar, programvaror, beroenden).

I den rapporten fungerar som en grundlöggande CMDB-post för varje nod:

1. Dokumentation av hårdvara och OS för att veta vilken kapacitet servern har.
2. Spåra livscykel och status för att övervaka när server senast startades om.
3. Hantera programvaruinventering som listar alla installerade paket.

Genom att automatisera denna datainsamling med Ansible säkertälls att CMDB-informationen alltid är korrekt och aktuell, vilket är avgörande för att analysera påverkan vid driftstörningar.

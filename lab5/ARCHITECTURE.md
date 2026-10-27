# Arkitekturmotivering & Systemdokumentation

**Författare:** Antonio Mena Escoriza  
**Datum:** 2026/10/27  
**Kurs:** Automation med Ansible

## 1. Systemöversikt & Verktygsval

* **Val av verktyg:** Ansible valdes för denna miljö eftersom det är ett verktyg som är enkel att använda och kunna konfigurera flera servrar från en kontrollnod, till skillnad från Puppet eller SaltStack, som kräver en agent installeras på varje målnod. Ansible använder YAML för sina Playbooks, vilket gör koden lättläst och enkel att versionshantera i Git.

* **Agentless vs. Agent-based:** Ansible använder push-modell över SSH, som innebär att `controlnode` initierar anslutningen till `node1` och `node2` när en playbook körs. Fördelen är att vi slipper installera och underhålla agenter på målnoderna, vilket sparar resurser.

* **Mapp- och rollstruktur:**

```text

├── inventori.ini
├── roles
│   ├── common
│   │   └── tasks
│   │       └── main.yml
│   └── webserver
│       ├── handlers
│       │   └── main.yml
│       └── tasks
│           └── main.yml
|
└── site.yml
```

`roles/comon`: Hanterar baskonfiguration för alla servrar, till exempel `devops_admin`.
`roles/webserver`: Hanterar allt specifikt för webbservrar (installation av Nginx, konfiguration och handlers).
`site.yml`: Fungerar som en "orkestrerare" som bestämmer vilka servrar som ska köra vilka roller.
`inventory.ini`: grupperna [servers] och [webservers].

Detta gör att vi enkelt kan återanvända samma roll i framtida projekt.

## 2. Säkerhet & Hemligheter (Secrets Management)

* **Behörighetshöjning & SSH:** För att minimera säkerhetsrisker används SSH-nycklar (public/private) för all kommunikation mellan `controlnode` och målnoderna. Med detta får vi möjligheten att logga in utan att exponera våra lösenord i klartext. När en playbook kräver root-rättigheter används `become: true`, vilket motsvarar `sudo` på målnoden. Detta säkerställer att Ansible inte körs som root i onödan, utan bara höjer behörigheten när det behövs.

## 3. Skalbarhet & Dynamik

* **Dynamiska vs. Statiska Inventories:** I lab 5 använder vi en statisk `inventory.ini` med grupperna [servers] och [webservers].

## 4. Drift, Optimering & Återhämtning

* **Idempotens:** En playbook ger samma resultat oavsett hur många gånger den körs. I detta fall, om Nginx redan är installerat och igång, kommer Ansible inte göra några ändringar (changed=0), vilket förhindrar onödiga omstarter och minskar risken för driftstörningar.

* **Felsökning & Verifiering:** För att verifiera att tjänsterna fungerar används `handlers`. I lab 5 konfigurerades en handler som automatiskt startar om Nginx om dess konfiguration ändras.
Jag stoppade tjänsten Nginx manuellt på `node1` för att verifiera att `handlers` fungerar precis som visas neråt:

**Resultat:**

```text
BECOME password: 

PLAY [Konfigurera webbservrar med roller] ********************************************

TASK [Gathering Facts] ***************************************************************
ok: [node1.local]

TASK [common : Uppdatera paketlistan] ************************************************
changed: [node1.local]

TASK [common : Skapa användaren devops_admin och lägg till i sudo-gruppen] ***********
ok: [node1.local]

TASK [webserver : Installera Nginx] **************************************************
ok: [node1.local]

TASK [webserver : Se till att Nginx är startad och körs vid systemstart] *************
changed: [node1.local]

RUNNING HANDLER [webserver : Starta om Nginx] ****************************************
changed: [node1.local]

PLAY RECAP ***************************************************************************
node1.local                : ok=6    changed=3    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
```

I detta fall ser man att Nginx startas med hjälp av `handlers`, medan användaren `devops_admin` som vi skapade förut inte genomgick ändringar.

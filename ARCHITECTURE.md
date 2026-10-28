# Arkitekturmotivering & Systemdokumentation

**Författare:** Antonio Mena Escoriza  
**Datum:** 2026/10/28  
**Kurs:** Automation med Ansible

## 1. Systemöversikt & Verktygsval

* **Val av verktyg:** Ansible valdes för denna miljö eftersom det är ett verktyg som är enkelt att använda och kan konfigurera flera servrar (`node1` och `node2`) från en kontrollnod (`controlnode`). Till skillnad från agentbaserade verktyg kräver Ansible ingen installation på målnoderna, vilket förenklar uppsättningen av labbmiljön.

* **Agentless vs. Agent-based:** Ansible använder en push-modell över SSH, vilket innebär att `controlnode` initierar anslutningen till `node1` och `node2` när en playbook körs. Detta gör att vi slipper installera och underhålla agenter på målnoderna, vilket sparar resurser.

* **Mapp- och rollstruktur:**

    `roles/common`: Hanterar baskonfiguration för alla servrar (till exempel `devops_admin`).

    `roles/webserver`: Hanterar allt specifikt för webbservrar (Nginx, Jinja2-mallar och handlers).

    `roles/mariadb`: Hanterar databasspecifik konfiguration (Installation av MariaDB och skapande av databasanvändare).

    `group_vars/`: Innehåller gruppspecifika variabler. Här ligger den krypterade `vault.yml` som automatiskt laddas in för alla servrar i gruppen `all`.

    `inventory.ini`: Definierar vilka servrar som finns och vilka grupper de tillhör (`[servers]`, `[webservers]`, `[databases]`).

    `site.yml` / `db-playbook.yml`: Bestämmer vilka servrar som ska köra vilka roller.

    Denna modularisering underlättar förvaltningen avsevärt. Genom att brytta ner koden i roller blir den lättare att felsöka och att återanvända i framtida prokekt.

## 2. Säkerhet & Hemligheter (Secrets Management)

* **Ansible Vault:** För att hantera känslig data, som databaslösenord, används Ansible Vault. Istället för att spara lösenord i klartext i playbooks, krypteras de i en separat fil (`group_vars/all/vault.yml`). Filen krypteras med ett huvudlösenord och kan därefter säkert versionshanteras i Git utan att hemlig data exponeras.

* **Hantering av lösenordsfil:** För att automatisera körningarna användes en lokal lösenordsfil (`vault-pass.txt`) istället för att manuellt skriva in lösenordet varje gång. Eftersom denna fil innehåller lösenord i klartext, exkluderas den omedelbart i `.gitignore` för att förhindra att den laddas upp till Git-repot.

* **Behörighetshöjning & SSH:**  För att minimera säkerhetsrisker används SSH-nycklar (public/private) för all kommunikation mellan `controlnode` och målnoderna. Med detta får vi möjligheten att logga in utan att exponera våra lösenord i klartext. När en playbook kräver root-rättigheter används `become: true`, vilket motsvarar `sudo` på målnoden. Detta säkerställer att Ansible inte körs som root i onödan, utan bara höjer behörigheten när det behövs.

## 3. Skalbarhet & Dynamik

* **Dynamiska vs. Statiska Inventories:** I detta projekt används en statisk `inventory.ini` med grupperna [servers], [webservers] och [databases]. Detta ger en tydlig överblick och rollfördelning i labbmiljön.
För att uppnå skalbarhet och automatisera hanteringen av servrar introducerades dock dynamiska inventories i Lab 9. Genom att skriva ett Python-skript (`inventory.py`) som returnerar JSON-data, kan Ansible dynamiskt hämta information om vilka servrar som finns tillgängliga i realtid istället för att förlita sig på en manuellt uppdaterad textfil och spendera onödig tid.

* **Jinja2 & Variabelseparation:** Genom att använda `ansible.builtin.template` kan vi separera koden (HTML-strukturen) från datan (Ansible Facts som `hostname`, `IP` och `OS`). Detta gör att samma HTML-mall kan användas för flera servrar i miljön, men varje server får en unik webbsida baserad på sin egen information. Detta är grunden för att kunna återanvända kod i olika miljöer (Dev, Test, Prod).

## 4. Drift, Optimering & Återhämtning

* **Idempotens:** Ett av de viktigaste koncepten i Ansible är idempotens. Det innebär att en playbook kan köras flera gånger och alltid resultera i samma önskade tillstånd. Ett exempel kan vara när vi körde `demo_node.yml` i lab 7 för att skriva ut lösenordet från `vault.yml` till målnoderna. Eftersom filen redan hade skapats vid en tidigare körning, gjordes inga ändringar (`changed=0`). Detta bevisar att playbooken är idempotent och säker att köra upprepade gånger.

* **Felsökning & Verifiering:** För att säkerställa att tjänsterna fungerar efter en utrullning används flera olika verifieringsmetoder. Här finns flera exempel som vi har gjort hittills:
  
  * **Tjänstestatus:** Efter installation av våra tjänster kontrollerar vi med att köra `systemctl status nginx` eller `mariadb`.
  * **Webbåtkomst:** Vi verifierar att webbsidan skapades korrekt med `curl http://node1.local` eller med att söka via `http://node1.local`.
  * **Handlers (Lab 5):** Genom att manuellt stoppa tjänsten Nginx och sedan köra playbooken verifierades att handlern triggades korrekt (`RUNNING HANDLER`).
  * **Nätverksberoenden (Lab 7):** Databasanslutningen verifierades genom att använda MariaDB-klienten från `node1` för att ansluta till `node2` (`mariadb -h node2.local -u devops_user -p`). Detta bevisade att nätverksberoendet fungerade som de skulle.
  * **Negativt test / Impact (Lab 8):** Genom att manuellt stoppa Mariadb-tjänsten på `node2` verifierades att `node1` omedelbart nekades åtkomst till databasen, vilket bekräftade det kritiska beroendet mellan noderna.
  * **Idempotens:** Genom att köra samma playbook flera gånger verifierades att detta ger samma resultat (`changed=0`), vilket säkerställer att systemet är stabilt och inte genomgår onödiga förändringar.
  
* **CMDB & Systemövervakning:** För att få en aktuell överblick av miljön (Configuration Items) genererades en automatiserad CMDB-rapport via Ansible-playbook i lab 8. Rapporten samlar in och dokumenterar hårdvara, OS-version, upptid och installerade paket för varje nod. Rapporterna sparas centralt på `controlnode` genom att använda `delegate_to: localhost`.

* **Beroende och Impact Analysis:** I vår arkitektur finns ett tydligt funktionellt beroende: `node1` (webbservern) är beroende av `node2` (databasen) för att kunna hämta och spara data. En analys av påverkan vid driftstörningar visar:
  * Om `node1` kraschar kan användaren inte nå webbsidan. Databasen på `node2` fortsätter köra men tar emot noll förfrågningar.
  * Om `node2` kraschar kan `node1` fortfarande visa den statiska webbsidan, men all databashantering som inloggning misslyckas.
  * Om `controlnode` kraschar, märker slutanvändaren ingen skillnad, men IT-driften kan inte längre automatisera målnoderna.

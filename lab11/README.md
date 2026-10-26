# Lab 11: Alternativt CM-verktyg

## Mål

Förstå alternativa CM verktyg.

**Fråga:** Hur skiljer sig Ansible (Push) från t.ex. Puppet (Pull) i hur koden når målnoderna?

**Svar:**
Ansible (Push) är ett agentlöst verktyg som körs från en kontrollnod för att nå målnoderna. När vi pratar om "push" menas att konfigurationer som vi vill göra körs från en central nod, och de slutliga noderna är beroende av denna. Puppet (Pull-modell) är dock en Agent-based verktyg där varje enskild node är självständigt och "frågar" efter sin konfiguration från sin Puppet. Agenten laddar ner ("pull") katalogen och applicerar sedan ändringarna lokalt för att uppnå det önskade tillståndet.

**Fråga:** Se på ordningen koden körs i. Vad händer om du ändrar ordning på raderna i Ansible vs. Puppet?

**Svar:**
Ansible kör uppgifter (tasks) i en playbook exakt i den ordning de är skrivna, uppifrån och ned så detta är relevant för att uppgifter körs i en bra ordning. Medan Puppet är oberoende av ordningen, det vill säga, deklarativ. Det som är relevant är själva resultat av körning, inte ordningen.

**Fråga:** Gör en jämförelsetabell där du listar Arkitektur, Språk/Syntax, Fördelar/Nackdelar

**Svar:**

| Egenskap | Ansible | Puppet |
|----------|---------|--------|
| Arkitektur | **Agentlös:** Använder en kontrollnod för att ansluta till målnoder via SSH. | **Agentbaserad:** Kräver en central Puppet Master och att en Puppet-agent installeras och körs på varje målnod. |
| Modell | **Push:** Man initierar körningen manuellt eller via schemaläggning. | **Pull:** Agenterna kontaktar mastern och hämtar själva sin konfiguration. |
| Språk/ Syntax | **YAML (Playbooks) + Jinja2** för mallar. Ingen speciell programmeringskunskap krävs. | **Puppet DSL:** Domain Specific Language. Detta är mer komplext och kräver lite mer inlärning, men kan vara kraftfullt för komplex logik. |
| Fördelar | Enkel att komma igång, lättläst med YAML, utmärkt för orkestrering och fungerar bra i molnmiljöer | Agenten säkerställer att systemet ständigt återgår till önskat tillstånd, stark på storskaligt (compliance) bra för reglerade miljöer och mycket stora infrastrukturer. |
| Nackdelar | Ingen kontinuerlig efterlevnad som standard | Kräver agentinstallation och underhåll av master, och kan vara "overkill" för små miljöer. |
| Bäst lämpad för | Ad-hoc-automatisering, molnprovisionering, mindre till medelstora miljöer | Stora miljöer där man vill ha kontinuerligt konfigurationsefterlevnad och detaljerad rapportering. |

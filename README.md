# Configuration Management - Laborationer

Detta repository innehåller en sammanfattning för varje vecka.

## Vecka 1

Jag har skapat tre virtuella (Ubuntu Server): `controlnode`, `node1` och `node2`.
Controlnode har det agentlösa verktyget `Ansible` installerat, vilket gör att vi kan styra `node1` och `node2` utan att behöva installera programvara på dem. Vi skapade en `inventory.ini` där vi la till grupperna [servers] och [webservers]. Därefter installerade jag `Nginx` på [webservers] (som består av node1) med hjälp av en `Playbook`, en enkel `YAML-fil`. Efteråt verifierade vi att tjänsten kördes på `node1` från `controlnode` via `SSH` genom att använda kommandot `systemctl status nginx`.

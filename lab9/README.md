# Lab 9: Dynamiska Inventories & API-koppling

## Mål

Förstå hur Ansible hämtar server dymaniskt från externa källor.

## Varför dymaniska inventories?

I moderna molnmiljöer (som AWS) skapas och förstörs servrar automatiskt. En statisk `inventory.ini` blir då snabbt inaktuell. Ett dynamisk inventory-skrypt (`inventory.py`) kan hämta och returnera aktuellt information direkt till Ansible.

## Källkod: `inventory.py`

```python
#!/usr/bin/env python3
import json

# Här definierar jag server dynamiskt
inventory = {
    "_meta": {
        "hostvars": {}
    },
    "all": {
        "children": ["servers"]
    },
    "servers": {
        "hosts": ["node1.local", "node2.local"]
    }
}

# Skriv ut JSON-strukturen
print(json.dumps(inventory, indent=2))
```

OBS! Vi måste ge "execute" rättigheter till inventory-skrypt för att detta kunna exekveras:

```bash
chmod +x inventory.py
```

## Verifiering och körning

```bash
ansible -i inventory.py servers -m ping -K
```

**Skärmdump:**
![Ping med dynamiskt inventory](screenshots/ping.png)

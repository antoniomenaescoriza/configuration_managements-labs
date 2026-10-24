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
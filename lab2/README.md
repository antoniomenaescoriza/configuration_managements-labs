# Labb 2: Köra adhoc kommandon på servers

## Mål

Använda ad-hoc för att hämta information och köra snabba kontrollkommando över hela infrastrukturen.

## Kommando 1: Diskutrymme på alla noder

**Kommando:**

```bash
 ansible -i inventory.ini servers -m command -a "df -h /"
 ```

 **Utskrift:**

 ```text
 node2.local | CHANGED | rc=0 >>
Filesystem                         Size  Used Avail Use% Mounted on
/dev/mapper/ubuntu--vg-ubuntu--lv   23G  4.8G   18G  22% /

node1.local | CHANGED | rc=0 >>
Filesystem                         Size  Used Avail Use% Mounted on
/dev/mapper/ubuntu--vg-ubuntu--lv   23G  4.8G   18G  22% /
```

**Skärdump:**

![df -h /](screenshots/df-h.png)

## Kommando 2: Lista alla noders Linux-distribution

**Kommando:**

```bash
ansible -i inventory.ini all -m setup -a "filter=ansible_distribution*"
```

**Utskrift:**

```json
node2.local | SUCCESS => {
    "ansible_facts": {
        "ansible_distribution": "Ubuntu",
        "ansible_distribution_file_parsed": true,
        "ansible_distribution_file_path": "/etc/os-release",
        "ansible_distribution_file_variety": "Debian",
        "ansible_distribution_major_version": "24",
        "ansible_distribution_release": "noble",
        "ansible_distribution_version": "24.04",
        "discovered_interpreter_python": "/usr/bin/python3"
    },
    "changed": false
}
node1.local | SUCCESS => {
    "ansible_facts": {
        "ansible_distribution": "Ubuntu",
        "ansible_distribution_file_parsed": true,
        "ansible_distribution_file_path": "/etc/os-release",
        "ansible_distribution_file_variety": "Debian",
        "ansible_distribution_major_version": "24",
        "ansible_distribution_release": "noble",
        "ansible_distribution_version": "24.04",
        "discovered_interpreter_python": "/usr/bin/python3"
    },
    "changed": false
}
```

**Skärdump:**

![distribution](screenshots/nodes-info.png)

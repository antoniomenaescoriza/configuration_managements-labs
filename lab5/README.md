# LAbb 5: Strukturering med Ansible Roles (G-nivå och VG-nivå)

## Mål

Bryta ner monolitiska playbooks till återanvändbara roller och förstå hur man använder handlers för att automatisera omstarter.

## Mappstruktur /roles

```text
.
├── common
│   ├── defaults
│   │   └── main.yml
│   ├── files
│   ├── handlers
│   │   └── main.yml
│   ├── meta
│   │   └── main.yml
│   ├── README.md
│   ├── tasks
│   │   └── main.yml
│   ├── templates
│   ├── tests
│   │   ├── inventory
│   │   └── test.yml
│   └── vars
│       └── main.yml
└── webserver
    ├── handlers
    │   └── main.yml
    └── tasks
        └── main.yml
```

## Källkod

- Hanterar grundläggande pakethantering och skapar användaren från Lab 4 i `roles/common/tasks/main.yml`:

```yaml
- name: Uppdatera paketlistan
  ansible.builtin.apt:
    update_cache: true

- name: Skapa användaren devops_admin och lägg till i sudo-gruppen
  ansible.builtin.user:
     name: devops_admin
     state: present
     create_home: true
     groups: sudo
     append: true
     shell: /bin/bash
```

- Här ligger logiken för att installera och starta webbserver i `roles/webserver/tasks/main.yml`:

```yaml
    - name: Installera Nginx
      ansible.builtin.apt:
        name: nginx
        state: present

    - name: Se till att Nginx är startad och körs vid systemstart
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true
      notify: Starta om Nginx
```

- Startar om Nginx när den blir notifierad av en task i `roles/webserver/handlers/main.yml`:

```yaml
- name: Starta om Nginx
  ansible.builtin.service:
    name: nginx
    state: restarted
```

- Huvud-playbooken som bestämmer vilka sevrar som ska köra rollen i rätt ordning i `site.yml`:

```yaml
- name: Konfigurera webbservrar med roller
  hosts: webservers
  become: true
  roles:
    - common
    - webserver
```

## Körning

- Playbooken kördes framgångsrikt mot [webservers] (`node1.local`):
  
```bash
ansible-playbook -i inventory.ini site.yml -K
```

- Playbooken kördes korrekt. För att verifiera att handlern fungerar stoppade jag Nginx manuellt på `node1` innan playbook kördes. När playbooken sedan kördes startades Nginx upp och handlern triggades korrekt. 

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

### Skärmdump på körningen

![Körning av site.yml](screenshots/run-vg.png)

### Skärmdump på mappstrukturen /roles

![Mappstruktur](screenshots/roles-tree.png)

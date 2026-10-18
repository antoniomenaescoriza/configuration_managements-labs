# LAbb 5: Strukturering med Ansible Roles (G-nivå)

## Mål

Bryta ner monolitiska playbooks till återanvändbara roller.

## Mappstruktur

```text
── lab5
│   ├── inventory.ini
│   ├── roles
│   │   └── webserver
│   │       └── tasks
│   │           └── main.yml
│   └── site.yml
```

## Källkod

- Här ligger logiken för att installera och starta webbserver i `roles/webserver/tasks/main.yml`:

```yaml
    - name: Installera Nginx-paketet
      ansible.builtin.apt:
        name: nginx
        state: present

    - name: Se till att Nginx är startad och körs vid systemstart
      ansible.builtin.service:
        name: nginx
        state: started
        enabled: true
```

- Huvud-playbooken som bestämmer vilka sevrar som ska köra rollen i `site.yml`:

```yaml
- name: Konfigurera webbservrar med roller
  hosts: webservers
  become: true
  roles:
    - webserver
```

## Körning

- Playbooken kördes framgångsrikt mot [webservers] (`node1.local`):
  
```bash
ansible-playbook -i inventory.ini site.yml -K
```

**Resultat:**

```text
 ansible-playbook -i inventory.ini site.yml -K
BECOME password: 

PLAY [Konfigurera webbservrar med roller] ***********************************************************************************************************************

TASK [Gathering Facts] ******************************************************************************************************************************************
ok: [node1.local]

TASK [webserver : Installera Nginx-paketet] *********************************************************************************************************************
ok: [node1.local]

TASK [webserver : Se till att Nginx är startad och körs vid systemstart] ****************************************************************************************
ok: [node1.local]

PLAY RECAP ******************************************************************************************************************************************************
node1.local                : ok=3    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
```

### Skärmdump på körningen

![Körning av site.yml](screenshots/lab5-run.png)

### Skärmdump på mappstrukturen

![Mappstruktur](screenshots/lab5-tree.png)

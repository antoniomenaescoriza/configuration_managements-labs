# Labb 4: Användar- och Behörighetshantering

## Mål

Automatisera skapande av användare och testa inloggning.

## Förberedelser

Innan playbooken kunde köras skapades ett SSH-nyckelpar på `controlnode` specifikt för den nya användaren (devops_admin):

```bash
ssh-keygen -t ed25519 -f ~/.ssh/devops_admin -C "devops_admin@controlnode"
```

## Källkod: users.yml

```yaml
- name: Skapa devops_admin och distribuera SSH-nyckel
  hosts: all
  become: true

  tasks:
    - name: Skapa användaren devops_admin och lägg till i sudo-gruppen
      ansible.builtin.user:
        name: devops_admin
        state: present
        create_home: true
        groups: sudo
        append: true
        shell: /bin/bash

    - name: Lägg till den publika SSH-nyckeln för devops_admin
      ansible.posix.authorized_key:
        user: devops_admin
        state: present
        key: "{{ lookup('file', '~/.ssh/devops_admin.pub') }}"
```

## Utskrift

```bash
ansible-playbook -i inventory.ini users.yml -K
BECOME password: 

PLAY [Skapa devops_admin och distribuera SSH-nyckel] *********************************************************************************************

TASK [Gathering Facts] ***************************************************************************************************************************
ok: [node1.local]
ok: [node2.local]

TASK [Skapa användaren devops_admin och lägg till i sudo-gruppen] ********************************************************************************
changed: [node2.local]
changed: [node1.local]

TASK [Lägg till den publika SSH-nyckeln för devops_admin] ****************************************************************************************
changed: [node1.local]
changed: [node2.local]

PLAY RECAP ***************************************************************************************************************************************
node1.local                : ok=3    changed=2    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0   
node2.local                : ok=3    changed=2    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0  
```

## Verifiering

**Kommando:**

```bash
ssh -i ~/.ssh/devops_admin devops_admin@node1.local
```

**Verifiering:** Här bekräftade jag identiteten och behörigheten:

![Bekräftelse](screenshots/verify.png)

### Skärmdump på lyckad inloggning utan lösenord:

![Inloggning som devops_admin](screenshots/logg.png)

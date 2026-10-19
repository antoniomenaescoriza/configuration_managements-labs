# Lab 7: Secrets Management med Ansible Vault

## Mål

Hantera känsliga data och lösenord på ett säkert sätt i kod genom att använda Ansible Vault (G)

## Steg 1: Skapa en variabel-fil

- Här visas innehållet i råformat:

```text
66323166393762366537613162656137356335303133313236373035383339636333353038323666
6130653434396230353237346533613933313466616534630a626137353837663136363032623835
66306563316162313537363439626631373630333131623836653963316536306362666162383565
3236363638313239340a626166353864633539353439653363653132643434643863323761343564
35303062373830633662303137643436356433353062376365316239326266343563323930653165
6631633164336439353838363866343066633036303133383537
```

## Steg 2: Playbook (playbook.yml)

```yaml
- name: Vault Demo - Spara på målnoden
  hosts: all
  become: true
  tasks:

    - name: Skriv det avkrypterade lösenordet till en fil på noden
      ansible.builtin.copy:
        content: "Lösenordet som hämtades från Vault är: {{ vault_db_password }}\n"
        dest: /tmp/mellanlagrat_losenord.txt
        owner: root
        group: root
        mode: '0600'
```

## Steg 3: Körning av playbook

Playbooken kördes med flaggan `--ask-vault-pass` för att låsa upp variabeln-filen, samt `-K` för att köra sudo på målden.

```bash
ansible-playbook -i inventory.ini playbook.yml -K --ask-vault-pass
```

## Resutat

```text
demo_node.yml -K --ask-vault-pass
BECOME password:
Vault password:

PLAY [Vault Demo - Spara på målnoden] ******************************************

TASK [Gathering Facts] *********************************************************
ok: [node1.local]
ok: [node2.local]

TASK [Skriv det avkrypterade lösenordet till en fil på noden] ******************
ok: [node1.local]
ok: [node2.local]

PLAY RECAP *********************************************************************
node1.local                : ok=2    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
node2.local                : ok=2    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
```

## Steg 4: Verifiering på målnoden

För att verifiera att lösenordet skrevs, loggade vi in på `node1.local` och läste filen:

**Resultat:**

```text
Lösenordet som hämtades från Vault är: xxxx
```

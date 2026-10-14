# Labb 1: Miljöuppsättning & Lösenordsfri SSH-anslutning

## Mål

Sätta upp labbmiljö med tre virtuella maskiner, konfigurera lösenordsfri SSH mellan dem och installera Ansible på controlnode.

## Miljö

- **controlnode:** 192.168.100.10
- **node1:** 192.168.100.20
- **node2:** 192.168.100.30
  
- **Hypervisor:** Hyper-V (Windows Server 2022)
- **OS:** Ubuntu Server 24.04
- **Nätverk:** Internal + NAT (Virtual Switch - Internal network, 192.168.100.0/24)
- **SSH:** OpenSSH Server installerat på alla tre

## Steg 1: Skapa tre virtuella maskiner

- **controlnode:** 192.168.100.10
- **node1:** 192.168.100.20
- **node2:** 192.168.100.30

## Steg 2: Installera mDNS (Avahi)

Avahi installeras på alla tre maskiner:

```bash
sudo apt update
sudo apt install avahi-daemon
sudo systemctl enable --now avahi-daemon
```

Detta ger varje maskin ett `.local`-namn:

- `controlnode.local`
- `node1.local`
- `node2.local`

```bash
ping -c 3 node1.local
ping -c 3 node2.local
```

## Steg 3: Lösenordsfri SSH från controlnode

```bash
ssh-keygen
ssh-copy-id administrator@node1.local
ssh-copy-id administrator@node2.local
```

**Verifiering:**

```bash
ssh administrator@node1.local hostname
ssh administrator@node2.local hostname
```

## Steg 4: Installera Ansible på controlnode

```bash
sudo apt update
sudo apt install ansible
```

## Steg 5: Verifiera anslutningen med Ansible ping

**Inventory (`inventory.ini`):**

```ini
[servers]
node1.local
node2.local
```

**Kommando:**

```bash
ansible -i inventory.ini servers -m ping
```

```json
node2.local | SUCCESS => {
    "ansible_facts": {
        "discovered_interpreter_python": "/usr/bin/python3"
    },
    "changed": false,
    "ping": "pong"
}
node1.local | SUCCESS => {
    "ansible_facts": {
        "discovered_interpreter_python": "/usr/bin/python3"
    },
    "changed": false,
    "ping": "pong"
}
```

## Bevis (skärmdumpar)

![Ansible ping](screenshots/ansible-ping.png)

![mDNS ping](screenshots/mDNS-ping.png)

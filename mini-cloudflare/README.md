# Mini Cloudflare

Group 23: Ali Zafar Awan, Zainab Tariq, Zoha Sohail
A FastAPI backend with PostgreSQL, plus a small socket program that says if a client is LOCAL or REMOTE.
Phase 2 adds a Vue frontend and runs everything on two VMs.

Sections 1 to 5 run the backend on your own laptop. Sections 6 and 7 are for the two VMs.

## Prereqs
Python 3.12+, PostgreSQL 16+, Git, curl, and bash (Git Bash on Windows).

## 1. Database

In psql:

```sql
CREATE USER minicf WITH PASSWORD 'your-password';
CREATE DATABASE minicf OWNER minicf;
```

Postgres should only listen on localhost (`SHOW listen_addresses;` should say `localhost`).

## 2. Setup

```bash
cd mini-cloudflare/backend
python -m venv venv
source venv/bin/activate # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env` (instructions are inside the file). Don't commit it.

## 3. Run the backend
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
python ../scripts/seed_admin.py   # creates the admin once
```

Open http://127.0.0.1:8000/docs

## 4. Smoke test

From `mini-cloudflare/`, with the backend running:


```bash
bash scripts/smoke.sh
```

## 5. Sockets

```bash
python sockets/server.py 0.0.0.0 # or 127.0.0.1
python sockets/client.py <server IP> --msg hi
```

If another device can't connect, allow ports 9000 and 8000 in the firewall.

## 6. Deploy on two VMs

| VM | Hostname | Lab IP | Runs |
|---|---|---|---|
| VM1 | `bscs25020-web` | `192.168.20.10` | Nginx and the frontend |
| VM2 | `bscs25020-api` | `192.168.20.20` | Backend and PostgreSQL |

You need VirtualBox 7, the Ubuntu Server 24.04 ISO, Node.js 22 or newer, about 25 GB of free disk and 8 GB of RAM. Windows 10/11 already has `ssh` and `scp`. Run the laptop commands in Git Bash on Windows.

### 6.1 Make the VMs

1. **Linux laptop only:** allow our network range in VirtualBox.

   ```bash
   sudo mkdir -p /etc/vbox && echo "* 192.168.20.0/24" | sudo tee /etc/vbox/networks.conf
   ```

2. Make two VMs with 1 CPU and 10 GB of disk each: `bscs25020-web` (1024 MB RAM) and `bscs25020-api` (1536 MB RAM).
3. Install Ubuntu Server on both. Use the VM name as the server name, `lab` as the username, and tick "Install OpenSSH server".

### 6.2 Network

Turn both VMs off first.

1. **Host-only network:** in VirtualBox open Network Manager, Host-only Networks, Create. Set the IP to `192.168.20.1` and the mask to `255.255.255.0`. On the DHCP Server tab, untick "Enable Server".
2. **Adapters, both VMs:** Adapter 1 is NAT. Adapter 2 is Host-only Adapter, using the network from step 1.
3. **Port forward, VM1 only:** Adapter 1, Port Forwarding, add `web`, TCP, host port `8080`, guest port `80`. Leave both IP boxes empty.
4. Start both VMs. In each VM window, make the file `/etc/netplan/60-lab.yaml` with `sudo nano`. Copy the text from `deploy/netplan/60-lab-web.yaml` (VM1) or `deploy/netplan/60-lab-api.yaml` (VM2). Then:

   ```bash
   sudo chmod 600 /etc/netplan/60-lab.yaml
   sudo netplan apply
   ip -br addr        # enp0s8 has 192.168.20.10 on VM1, 192.168.20.20 on VM2
   ```

   If the address is not there yet, wait a few seconds and run `ip -br addr` again.

5. **VM1 only:** give VM2 a name.

   ```bash
   echo "192.168.20.20  api.lab.local" | sudo tee -a /etc/hosts
   ping -c 3 api.lab.local
   ```

From now on you can use `ssh lab@192.168.20.10` and `ssh lab@192.168.20.20` from the laptop.

### 6.3 Copy the code to VM2

On VM2:

```bash
sudo mkdir -p /opt/minicf && sudo chown lab:lab /opt/minicf
```

On the laptop, in the top folder of the repo. This sends only committed files, so your own `.env` is never copied:

```bash
git archive main mini-cloudflare/backend mini-cloudflare/scripts mini-cloudflare/deploy \
  | ssh lab@192.168.20.20 "tar -x -C /opt/minicf --strip-components=1"
```

### 6.4 PostgreSQL on VM2

```bash
sudo apt update && sudo apt install -y postgresql python3-venv
sudo -u postgres psql -c "CREATE USER minicf;" -c "CREATE DATABASE minicf OWNER minicf;"
sudo -u postgres psql -c "\password minicf"
sudo cp /opt/minicf/deploy/postgres/pg_hba.conf /etc/postgresql/16/main/pg_hba.conf
sudo systemctl restart postgresql
psql -h 127.0.0.1 -U minicf minicf -c "SELECT 1;"
```

Use only letters and numbers in this password, because it goes inside a URL in the next step.

### 6.5 Backend on VM2

```bash
sudo useradd --system --no-create-home --shell /usr/sbin/nologin minicf
cd /opt/minicf/backend
python3 -m venv venv
venv/bin/pip install -r requirements.txt
cp .env.example .env
nano .env
```

Fill in `.env` with new secrets made on VM2 (the commands are inside the file, use `venv/bin/python`). Set `SERVER_IP=192.168.20.20`, keep `COOKIE_SECURE=false`, and use the database password from 6.4. Then:

```bash
sudo chown lab:minicf .env && sudo chmod 640 .env
venv/bin/python ../scripts/seed_admin.py
sudo cp ../deploy/systemd/minicf-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now minicf-api
```

Check from the laptop: `curl http://192.168.20.20:8000/api/v1/health` shows `bscs25020-api` and `"database":true`.

### 6.6 Nginx and the frontend on VM1

On VM1:

```bash
sudo apt update && sudo apt install -y nginx
sudo mkdir -p /var/www/app && sudo chown lab:lab /var/www/app
```

On the laptop, in `mini-cloudflare/frontend`:

```bash
npm ci
npm run build
scp -r dist/* lab@192.168.20.10:/var/www/app/
scp ../deploy/nginx/lab.conf lab@192.168.20.10:/tmp/lab
```

On VM1:

```bash
sudo cp /tmp/lab /etc/nginx/sites-available/lab
sudo ln -s /etc/nginx/sites-available/lab /etc/nginx/sites-enabled/lab
sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
```

Open http://192.168.20.10 on the laptop.

### 6.7 After a code change

- **Backend:** run the `git archive` command again, then `sudo systemctl restart minicf-api` on VM2.
- **Frontend:** run `npm run build` and the first `scp` command again.

### 6.8 If something is wrong

| Problem | Fix |
|---|---|
| `nginx -t` says "host not found in upstream" | Add the `api.lab.local` line on VM1 (6.2, step 5) |
| The page opens but shows "Backend not reachable" | On VM2: `systemctl status minicf-api` and `journalctl -u minicf-api -n 30` |
| Status page says the database is not connected | On VM2: `sudo systemctl restart postgresql`, then check the password in `.env` |

## 7. Test from a phone or another laptop

Other devices cannot open `192.168.20.10`, because that network is only inside your laptop. They use port 8080 on your laptop, which goes to VM1.

1. Put the phone or other laptop on the same Wi-Fi. Turn mobile data off on the phone.
2. Find your laptop's Wi-Fi IP with `ip a` (Linux) or `ipconfig` (Windows).
3. Allow port 8080 in the firewall. Linux with ufw: `sudo ufw allow 8080/tcp`. Windows: add an inbound rule for TCP 8080.
4. Stop the Phase 1 backend if it is still running on your laptop.
5. On the other device, open `http://<laptop IP>:8080`. The Status page should say the database is connected.

These two must **fail** from the other device:

```bash
curl -m 5 http://<laptop IP>:8000/api/v1/health
nc -vz <laptop IP> 5432
```

From another laptop you can also run the smoke test, in `mini-cloudflare/`:

```bash
BASE=http://<laptop IP>:8080/api/v1 bash scripts/smoke.sh
```

If the page does not open, the Wi-Fi may block devices from each other. Use a phone hotspot, or put Tailscale on both laptops and open `http://<laptop's 100.x address>:8080`.

## Part 1: Lab network and web server (Ali Zafar Awan, BSCS25042)

This part covers the network between the two VMs, how they find each other, Nginx on VM1, how other devices reach the app, and questions Q1, Q2 and Q4. Both VMs ran on my laptop, which is our deployment host. Text evidence is given as a path inside `report/phase2/`.

### 1.1 The lab network

The app runs on two Ubuntu Server 24.04 VMs in VirtualBox 7.2.6. VM1 is the web server and VM2 has the backend and the database. Our lowest roll number is BSCS25020, so XX = 20 and the lab network is `192.168.20.0/24`.

Each VM has two network adapters:

| Adapter | Type | Used for |
|---|---|---|
| 1 (`enp0s3`) | NAT | Internet access, only for `apt` and `pip` |
| 2 (`enp0s8`) | Host-only (`vboxnet0`) | Traffic between my laptop, VM1 and VM2 |

The host-only network exists only inside my laptop. Its DHCP server is off, because the VMs use fixed addresses. If DHCP gave out the addresses, VM2 could get a new IP one day and Nginx would no longer find it.

![Host-only network vboxnet0 with DHCP disabled](../evidence/02-addressing/T45-host-only-network-dhcp-off.png)

*T-45: the host-only network is 192.168.20.1/24 and its DHCP server is disabled.*

![VirtualBox settings of VM1](../evidence/02-addressing/T45-vm1-adapters.png)

![VirtualBox settings of VM2](../evidence/02-addressing/T45-vm2-adapters.png)

*T-45: VM1 and VM2 each have a NAT adapter and a host-only adapter.*

**Text evidence:** `evidence/02-addressing/T45-virtualbox-settings.txt`

### 1.2 Addresses

| Machine | Hostname | Lab IP / mask | Gateway on the lab network | MAC of lab adapter | Role |
|---|---|---|---|---|---|
| My laptop | (own) | `192.168.20.1/24` | none (on-link) | `0a:00:27:00:00:00` | Browser, curl, ssh |
| VM1 | `bscs25020-web` | `192.168.20.10/24` | none (on-link) | `08:00:27:c7:ed:33` | Nginx and frontend |
| VM2 | `bscs25020-api` | `192.168.20.20/24` | none (on-link) | `08:00:27:c3:a7:dc` | Backend and PostgreSQL |

The lab IPs are set with netplan. The files, `deploy/netplan/60-lab-web.yaml` and `60-lab-api.yaml`, give `enp0s8` a fixed address and no gateway. The default gateway of both VMs is `10.0.2.2`, on the NAT adapter. My laptop's is the home Wi-Fi router.

Both VMs show the same address, `10.0.2.15`, on the NAT adapter. That isn't a clash, because VirtualBox gives each VM its own private NAT network.

![Hostname, addresses and routes on VM1](../evidence/02-addressing/T46-vm1-addresses-routes.png)

*T-46: hostname, IPs, MACs and routes on VM1.*

![Hostname, addresses and routes on VM2](../evidence/02-addressing/T46-vm2-addresses-routes.png)

*T-46: the same on VM2.*

**Text evidence:** `evidence/02-addressing/T46-host-vboxnet0.txt` (the laptop's side)

### 1.3 Routes and connectivity

This is the routing table on VM1:

```
default via 10.0.2.2 dev enp0s3 proto dhcp src 10.0.2.15 metric 100
10.0.2.0/24 dev enp0s3 proto kernel scope link src 10.0.2.15 metric 100
10.0.2.2 dev enp0s3 proto dhcp scope link src 10.0.2.15 metric 100
10.0.2.3 dev enp0s3 proto dhcp scope link src 10.0.2.15 metric 100
192.168.20.0/24 dev enp0s8 proto kernel scope link src 192.168.20.10
```

The last line is the lab network. It has no `via`, so VM1 sends to VM2 directly. The first line is the only default route, and it goes out through the NAT adapter.

VM1 and VM2 can ping each other, and my laptop can ping both, all with 0% packet loss. After the ping, `ip neigh` on VM1 shows VM2's MAC address. VM1 learned it with ARP: it asked the lab network who has `192.168.20.20`, and VM2 answered.

![VM1 pings VM2, then ip neigh](../evidence/03-connectivity/T47-vm1-ping-vm2.png)

*T-47: VM1 pings VM2, and `ip neigh` shows VM2's MAC address.*

![VM2 pings VM1, then ip neigh](../evidence/03-connectivity/T47-vm2-ping-vm1.png)

*T-47: VM2 pings VM1.*

**Text evidence:** `evidence/03-connectivity/T47-host-ping-both-vms.txt`

### 1.4 Names

Nginx reaches the backend by name, not by IP. The name is one line in `/etc/hosts` on VM1:

```
192.168.20.20  api.lab.local
```

If VM2's address ever changes, this line is the only thing to change on VM1, followed by an Nginx reload. The Nginx config stays the same. Nginx looks the name up when it starts, so the line must be there first. Without it, `nginx -t` fails with "host not found in upstream".

![Hosts file, lookup and ping by name on VM1](../evidence/04-name-resolution/T48-vm1-name-resolution.png)

*T-48: the hosts file, the lookup, a ping by name and the `nsswitch.conf` line on VM1.*

### 1.5 Nginx on VM1

Nginx does two jobs on port 80. The config is `deploy/nginx/lab.conf`:

```nginx
server {
    listen 80 default_server;
    root /var/www/app;
    location / { try_files $uri /index.html; }

    location /api/ {
        proxy_pass http://api.lab.local:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

1. **It serves the frontend.** The built Vue files are in `/var/www/app`. If the path is a real file, Nginx sends it. For any other path, such as `/sites`, it sends `index.html` and vue-router shows the right page. Without `try_files`, refreshing `/sites` would give a 404.
2. **It passes `/api/` requests to VM2.** This makes it a reverse proxy: the browser asks Nginx, Nginx asks the backend, and the answer comes back the same way.

`proxy_pass` has no path after the port, so `/api/v1/health` reaches the backend unchanged.

Nginx is enabled in systemd, so it starts when VM1 boots. Before the backend was running, `/api/` requests got 502 Bad Gateway, which means the server behind the proxy didn't answer.

![nginx -t passes on VM1](../evidence/05-services/T52-vm1-nginx-test.png)

*T-52: the config test passes.*

![Nginx service status and config on VM1](../evidence/05-services/T52-vm1-nginx.png)

*T-52: Nginx is enabled and running, with our config.*

![Listening sockets on VM1](../evidence/05-services/T52-vm1-listening-sockets.png)

*T-52: Nginx listens on 0.0.0.0:80.*

![VM1 tries ports 5432 and 8000 on VM2](../evidence/05-services/T49-vm1-to-vm2-ports.png)

*T-49: from VM1, port 8000 on VM2 is open and port 5432 is refused.*

**Text evidence:** `evidence/05-services/T52-host-curl-and-port-forward.txt` (`/` and `/sites` both return 200)

### 1.6 One request, two TCP connections

When the app calls the backend, the request crosses two separate connections:

| | From | To |
|---|---|---|
| Connection 1 | my laptop, `192.168.20.1` | Nginx, `192.168.20.10:80` |
| Connection 2 | Nginx, `192.168.20.10` | backend, `192.168.20.20:8000` |

Nginx reads the request from connection 1 and sends a new one over connection 2. The backend only sees connection 2, so for it the client is VM1. Nginx adds the real address as a header, otherwise it would be lost.

I added two fields to `/whoami` to show this, and one log line in the backend:

| How I called `/whoami` | `client_ip` | `x_real_ip` |
|---|---|---|
| Through Nginx, `http://192.168.20.10` | `192.168.20.10` | `192.168.20.1` |
| Straight to VM2, `http://192.168.20.20:8000` | `192.168.20.1` | `null` |

The log line for the first call:

```
whoami client=192.168.20.10 x-real-ip=192.168.20.1
```

The local/remote verdict still uses only the address of the TCP connection. A header is just text, so anyone who can reach the backend directly could send a false one.

![Status page opened through VM1](../evidence/07-client-ip/T55-host-status-page-through-vm1.png)

*T-55: the Status page through VM1. The client IP is VM1, and X-Real-IP is my laptop.*

![Backend log on VM2](../evidence/07-client-ip/T55-vm2-log-client-ip.png)

*T-55: the backend log on VM2 shows both addresses.*

**Text evidence:** `evidence/07-client-ip/T55-whoami-through-vm1.txt`

### 1.7 Opening the app from another device

The lab network is only inside my laptop, so a phone can't open `192.168.20.10`. We used a VirtualBox port forward for this: port 8080 on my laptop goes to port 80 on VM1. Nothing is forwarded to VM2.

I tested this with my phone on the same Wi-Fi. My laptop's address was `192.168.100.56`.

| From my phone | Result |
|---|---|
| `http://192.168.100.56:8080/status` | The app opens and the database is connected |
| `http://192.168.100.56:8000/api/v1/health` | Connection refused |

So from outside, the only way in is through Nginx.

The Status page showed my phone's own address, `192.168.100.132`, as X-Real-IP. When I opened port 8080 on the laptop itself with `127.0.0.1`, it showed `10.0.2.2`, the VirtualBox NAT gateway. We had expected `10.0.2.2` for every device, so we corrected our plan after this test.

![Status page on my phone](../evidence/09-remote-clients/T56-phone-status-page.png)

*T-56: the Status page on my phone, with the phone's address as X-Real-IP.*

![Port 8000 refused on my phone](../evidence/09-remote-clients/T56-phone-8000-refused.png)

*T-56: connection refused on my phone. The page shows only the laptop's IP; the port I opened was 8000.*

![Backend log with the phone's address](../evidence/09-remote-clients/T56-vm2-log-phone-request.png)

*T-56: the backend log on VM2 with my phone's address.*

### 1.8 Testing the setup guide

The README explains how to build both VMs from zero. To check it, we followed section 6 on two new, empty VMs on my laptop. Every step worked, and the smoke test through VM1 passed 14 of 14 checks. Some steps were done by script instead of by hand, and we didn't test the guide on Windows.

![Checks on the new VM1](../evidence/06-integration/T59-fresh-vm1.png)

![Checks on the new VM2](../evidence/06-integration/T59-fresh-vm2.png)

*T-59: the two new VMs after following the README.*

![Status page served by the new VMs](../evidence/06-integration/T59-fresh-vms-status-page.png)

*T-59: the Status page on the new VMs.*

**Text evidence:** `evidence/06-integration/T59-readme-on-fresh-vms.md`

### 1.9 Final check

We ran the final check on the finished version. The smoke test, `scripts/smoke.sh`, sends 14 requests and checks the status code of each one.

| Test | Address used | Result |
|---|---|---|
| Smoke test from my laptop | `http://192.168.20.10` | 14 of 14 passed |
| Smoke test from Zainab's laptop | `http://100.77.79.20:8080` | 14 of 14 passed |
| Health check through VM1 | `http://192.168.20.10/api/v1/health` | `bscs25020-api`, `192.168.20.20`, `database: true` |
| Services after both VMs were started again | - | Nginx, the backend and PostgreSQL all came up by themselves |

We tested from two other devices: my phone (1.7) and Zainab's laptop. That laptop was not on my Wi-Fi. It reached mine over Tailscale, a private network between our devices, and `100.77.79.20` is my laptop's address there. Its requests came in the same way as my phone's: port 8080, then Nginx on VM1. The Status page showed `100.88.228.114`, the Tailscale address of Zainab's laptop, as X-Real-IP. Ports 8000 and 5432 could not be reached from it.

![Smoke test on Zainab's laptop, 14 passed](../evidence/09-remote-clients/T58-smoke-laptop.png)

*T-58: the smoke test from Zainab's laptop.*

![Status page on Zainab's laptop](../evidence/09-remote-clients/T56-laptop-status-page.png)

*T-56: the Status page on Zainab's laptop.*

![Ports 8000 and 5432 tried from Zainab's laptop](../evidence/09-remote-clients/T56-laptop-ports-refused.png)

*T-56: from Zainab's laptop, port 8000 timed out after 5 seconds and port 5432 could not connect.*

![Nginx enabled and active on VM1](../evidence/08-reboot/T57-vm1-services-after-start.png)

![Backend and PostgreSQL enabled and active on VM2](../evidence/08-reboot/T57-vm2-services-after-start.png)

*T-57: the services are enabled and active on both VMs.*

**Text evidence:** `evidence/06-integration/T58-smoke-host-through-vm1.txt` and `evidence/06-integration/T54-health-through-vm1.txt`

### 1.10 Known limits

1. **Plain HTTP.** Passwords and cookies cross the Wi-Fi without encryption when another device uses port 8080. HTTPS comes in Phase 3.
2. **One web server.** If VM1 stops, the whole app is unreachable, even if VM2 is fine.
3. **Names are set by hand.** `api.lab.local` exists only in VM1's hosts file.
4. **The backend's port is open to the whole lab network.** My laptop can call VM2 on port 8000 without going through Nginx. In the lab only my laptop and VM1 are there, but a firewall rule on VM2 that allows only VM1 would be safer.

### 1.11 Q1: Subnet, and direct or gateway?

*What are the network address, broadcast address and number of usable hosts of your subnet? How does VM1 decide between sending directly and sending to the default gateway?*

| | |
|---|---|
| Subnet | `192.168.20.0/24`, mask `255.255.255.0` |
| Network address | `192.168.20.0` |
| Broadcast address | `192.168.20.255` |
| Usable hosts | 2^8 - 2 = **254** (`192.168.20.1` to `192.168.20.254`) |

We subtract 2 because the first address names the network and the last one is for broadcast.

For every packet, VM1 compares the destination IP with its routing table and picks the most specific route that matches.

- **To `192.168.20.20`:** the first 24 bits match `192.168.20.0/24`. That route has no gateway, so VM1 sends directly. It uses ARP to get VM2's MAC address and puts that MAC in the frame.
- **To an internet address such as `8.8.8.8`:** only the default route matches. VM1 sends the packet to the gateway `10.0.2.2` through the NAT adapter. The frame has the gateway's MAC address, but the destination IP in the packet is still `8.8.8.8`.

### 1.12 Q2: How does Linux look up names?

*In what order does Linux look up names (/etc/nsswitch.conf)? What would change with a DNS server?*

VM1 has this line in `/etc/nsswitch.conf`:

```
hosts:          files dns
```

Linux goes from left to right. First it checks `files`, which means `/etc/hosts`. If the name is there, it stops. If not, it asks `dns`. So `api.lab.local` is answered from the hosts file and no DNS question is sent. A name like `archive.ubuntu.com` isn't in the file, so it goes to DNS, which on VM1 is `10.0.2.3` through the NAT adapter.

With our own DNS server for the lab:

- We'd write `api.lab.local` once on the server, not in the hosts file of every machine that needs it.
- If VM2's IP changed, we'd change one record. The other machines would get the new address after their saved copy expired.
- Every VM would have to be told to use that server, and names would stop working if it went down.
- The order would stay the same, so an old line in `/etc/hosts` would still win over DNS.

For two VMs and one name, the hosts file is enough.

![DNS server used by VM1](../evidence/04-name-resolution/T48-vm1-dns-server.png)

*T-48: VM1's DNS server is 10.0.2.3, on the NAT adapter.*

### 1.13 Q4: Why does the backend see VM1 as the client?

*Through Nginx, the backend sees 192.168.XX.10 as the client instead of your laptop. Why, and which header carries the real client IP?*

Nginx is a reverse proxy, so it doesn't forward my laptop's packets. It ends my laptop's TCP connection and opens its own connection to VM2. The source address of that second connection is VM1's, so `request.client.host` in the backend is `192.168.20.10`.

The real address is in the `X-Real-IP` header. Nginx sets it to `$remote_addr`, the address on the other end of connection 1. In our test it was `192.168.20.1`, my laptop.

Nginx also sends `X-Forwarded-For`. This one is a list, and each proxy adds the address it saw to the end. We have one proxy, so normally both headers show the same address.

`X-Real-IP` is the safer one. Nginx replaces any `X-Real-IP` the client sends, but it only adds to `X-Forwarded-For`, so a client can fake the start of that list. I tested this by sending each header with the false address `9.9.9.9`:

| Header I sent | What the backend got |
|---|---|
| `X-Real-IP: 9.9.9.9` | `192.168.20.1` (my false address was replaced) |
| `X-Forwarded-For: 9.9.9.9` | `9.9.9.9, 192.168.20.1` (my false address is still there) |

**Text evidence:** `evidence/07-client-ip/T55-fake-headers.txt`

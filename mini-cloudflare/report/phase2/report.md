# Mini Cloudflare: Phase 2 Report

Computer Networks Project 01, Phase 2: Frontend, Integration & VM Deployment
Group 23

- Ali Zafar Awan (BSCS25042): lab network, Nginx and the final check
- Zainab Tariq (BSCS25086): frontend and the backend service on VM2
- Zoha Sohail (BSCS25020): records pages and PostgreSQL on VM2

## Introduction

In Phase 1 we built the backend, the database and the socket tests, each of us on our own laptop. In Phase 2 we added a Vue frontend and moved everything onto two VirtualBox VMs on a private lab network, 192.168.20.0/24:

- **VM1 (bscs25020-web, 192.168.20.10)** runs Nginx. It serves the built frontend and passes /api/ requests on to VM2.
- **VM2 (bscs25020-api, 192.168.20.20)** runs the backend under gunicorn on port 8000, and PostgreSQL on 127.0.0.1:5432.

The browser only ever talks to VM1. Other devices reach VM1 through port 8080 on the laptop, which VirtualBox forwards to VM1's port 80. We still worked from three homes, so we wrote and tested our own code on our own laptops and did the final runs on Ali's laptop, our deployment host, over a call.

The report has three parts, one per member. All evidence is inside report/phase2/evidence/. The questions are answered where they fit best: Q1, Q2 and Q4 in Part 1 (1.11 to 1.13), Q5 in Part 2 (2.9) and Q3 in Part 3 (3.7).

Contents:

- Part 1: Lab network and web server (Ali)
- Part 2: Frontend and backend service (Zainab)
- Part 3: Records pages and PostgreSQL on VM2 (Zoha)

---

## Part 1: Lab network and web server

Ali Zafar Awan (BSCS25042)

This part covers the network between the two VMs, how they find each other, Nginx on VM1, how other devices reach the app, and questions Q1, Q2 and Q4. Both VMs ran on my laptop, which is our deployment host. Text evidence is given as a path inside `report/phase2/`.

### 1.1 The lab network

The app runs on two Ubuntu Server 24.04 VMs in VirtualBox 7.2.6. VM1 is the web server and VM2 has the backend and the database. Our lowest roll number is BSCS25020, so XX = 20 and the lab network is `192.168.20.0/24`.

Each VM has two network adapters:

| Adapter | Type | Used for |
|---|---|---|
| 1 (`enp0s3`) | NAT | Internet access, only for `apt` and `pip` |
| 2 (`enp0s8`) | Host-only (`vboxnet0`) | Traffic between my laptop, VM1 and VM2 |

The host-only network exists only inside my laptop. Its DHCP server is off, because the VMs use fixed addresses. If DHCP gave out the addresses, VM2 could get a new IP one day and Nginx would no longer find it.

![Host-only network vboxnet0 with DHCP disabled](evidence/02-addressing/T45-host-only-network-dhcp-off.png)

*T-45: the host-only network is 192.168.20.1/24 and its DHCP server is disabled.*

![VirtualBox settings of VM1](evidence/02-addressing/T45-vm1-adapters.png)

![VirtualBox settings of VM2](evidence/02-addressing/T45-vm2-adapters.png)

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

![Hostname, addresses and routes on VM1](evidence/02-addressing/T46-vm1-addresses-routes.png)

*T-46: hostname, IPs, MACs and routes on VM1.*

![Hostname, addresses and routes on VM2](evidence/02-addressing/T46-vm2-addresses-routes.png)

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

![VM1 pings VM2, then ip neigh](evidence/03-connectivity/T47-vm1-ping-vm2.png)

*T-47: VM1 pings VM2, and `ip neigh` shows VM2's MAC address.*

![VM2 pings VM1, then ip neigh](evidence/03-connectivity/T47-vm2-ping-vm1.png)

*T-47: VM2 pings VM1.*

**Text evidence:** `evidence/03-connectivity/T47-host-ping-both-vms.txt`

### 1.4 Names

Nginx reaches the backend by name, not by IP. The name is one line in `/etc/hosts` on VM1:

```
192.168.20.20  api.lab.local
```

If VM2's address ever changes, this line is the only thing to change on VM1, followed by an Nginx reload. The Nginx config stays the same. Nginx looks the name up when it starts, so the line must be there first. Without it, `nginx -t` fails with "host not found in upstream".

![Hosts file, lookup and ping by name on VM1](evidence/04-name-resolution/T48-vm1-name-resolution.png)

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

![nginx -t passes on VM1](evidence/05-services/T52-vm1-nginx-test.png)

*T-52: the config test passes.*

![Nginx service status and config on VM1](evidence/05-services/T52-vm1-nginx.png)

*T-52: Nginx is enabled and running, with our config.*

![Listening sockets on VM1](evidence/05-services/T52-vm1-listening-sockets.png)

*T-52: Nginx listens on 0.0.0.0:80.*

![VM1 tries ports 5432 and 8000 on VM2](evidence/05-services/T49-vm1-to-vm2-ports.png)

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

![Status page opened through VM1](evidence/07-client-ip/T55-host-status-page-through-vm1.png)

*T-55: the Status page through VM1. The client IP is VM1, and X-Real-IP is my laptop.*

![Backend log on VM2](evidence/07-client-ip/T55-vm2-log-client-ip.png)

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

![Status page on my phone](evidence/09-remote-clients/T56-phone-status-page.png)

*T-56: the Status page on my phone, with the phone's address as X-Real-IP.*

![Port 8000 refused on my phone](evidence/09-remote-clients/T56-phone-8000-refused.png)

*T-56: connection refused on my phone. The page shows only the laptop's IP; the port I opened was 8000.*

![Backend log with the phone's address](evidence/09-remote-clients/T56-vm2-log-phone-request.png)

*T-56: the backend log on VM2 with my phone's address.*

### 1.8 Testing the setup guide

The README explains how to build both VMs from zero. To check it, we followed section 6 on two new, empty VMs on my laptop. Every step worked, and the smoke test through VM1 passed 14 of 14 checks. Some steps were done by script instead of by hand, and we didn't test the guide on Windows.

![Checks on the new VM1](evidence/06-integration/T59-fresh-vm1.png)

![Checks on the new VM2](evidence/06-integration/T59-fresh-vm2.png)

*T-59: the two new VMs after following the README.*

![Status page served by the new VMs](evidence/06-integration/T59-fresh-vms-status-page.png)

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

![Smoke test on Zainab's laptop, 14 passed](evidence/09-remote-clients/T58-smoke-laptop.png)

*T-58: the smoke test from Zainab's laptop.*

![Status page on Zainab's laptop](evidence/09-remote-clients/T56-laptop-status-page.png)

*T-56: the Status page on Zainab's laptop.*

![Ports 8000 and 5432 tried from Zainab's laptop](evidence/09-remote-clients/T56-laptop-ports-refused.png)

*T-56: from Zainab's laptop, port 8000 timed out after 5 seconds and port 5432 could not connect.*

![Nginx enabled and active on VM1](evidence/08-reboot/T57-vm1-services-after-start.png)

![Backend and PostgreSQL enabled and active on VM2](evidence/08-reboot/T57-vm2-services-after-start.png)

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

![DNS server used by VM1](evidence/04-name-resolution/T48-vm1-dns-server.png)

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

---

## Part 2: Frontend and backend service

Zainab Tariq (BSCS25086)

### 2.1 The frontend

I built the frontend with Vue 3 and Vite. I kept each page in a separate `.vue` file. Vite was what I used to run the frontend while working on it and to build it later for deployment. Since this is a single-page app, the browser loads one HTML file and the page content changes through JavaScript.

| File | What it does |
|---|---|
| `main.js` | starts the app |
| `App.vue` | the top bar and the spot where each page renders |
| `api.js` | the only file that calls the backend |
| `auth.js` | tracks who is logged in |
| `router.js` | maps each URL to its page |
| `views/` | the page files themselves |
| `style.css` | styling for the app |

One of the first things I did was create empty pages for all of us and set up the routes. This way Zoha and Ali could just work in their own files and we wouldn't have to keep editing the same `router.js`.

### 2.2 Talking to the backend

In `api.js`, I used relative paths for all the requests, for example `/api/v1/auth/me`. I didn't put any IP or port directly in the frontend code. The request goes to the same address the page was loaded from, so I could use the same frontend code on my laptop and on the VMs.

The backend response has `ok: true` and the data if it works, or `ok: false` and an error message if it doesn't. In `api.js`, I return the data in the first case and throw the error in the second so the page can show it. If the backend isn't reachable at all, the message is "Backend not reachable".

![Login request going to localhost:5173](evidence/01-frontend-dev/T36-relative-requests.jpeg)

*T-36: the login request goes to port 5173, not straight to the backend on 8000.*

### 2.3 Logging in

The server doesn't keep track of who is logged in between requests. When you log in, it returns a signed JWT in a cookie. The token has your user ID, role and expiry time. The signature is there so the token can't be changed without detection.

The cookie is:
- **HttpOnly**, so JavaScript on the page can't read it
- **SameSite=Strict**, so other websites can't make your browser send it
- valid for 30 minutes
- not marked Secure, since we're still on plain HTTP

Since I can't read the cookie from the frontend code, I call `/auth/me` to find out who is logged in and store the result in memory. When I refresh, that information is lost, so the app calls `/auth/me` again. The cookie is still there, so you don't have to log in again if it hasn't expired.

I also kept the error message the same for a wrong password and an email that isn't registered. This way someone can't tell whether an account exists just from the login error.

![Token cookie marked HttpOnly and Strict](evidence/01-frontend-dev/T37-cookie-httponly.jpeg)

*T-37: the token cookie is HttpOnly and Strict.*

![Empty local storage](evidence/01-frontend-dev/T37-localstorage-empty.jpeg)

*T-37: nothing is saved in local storage.*

### 2.4 Protecting pages

Before loading a page, I check in the router if the user is allowed to access it. If they aren't logged in, I send them to login and keep track of the page they wanted to open. If a normal user tries `/admin`, they get redirected to Sites.

This check alone isn't enough for security because it's on the frontend. Its main purpose is to redirect the user to the right page. The backend still checks the requests itself. 401 means not logged in and 403 means the user doesn't have permission.

![Logged out user sent to login](evidence/01-frontend-dev/T38-logged-out-redirect.png)

*T-38: opening /sites while logged out leads to the login page.*

![Normal user sent away from admin](evidence/01-frontend-dev/T44-non-admin-admin-url-redirected.png)

*T-44: a normal user trying /admin ends up on Sites.*

### 2.5 My pages

**Register:** The user enters their email and password twice. I check if the passwords match before sending anything to the backend. If they don't, an error is shown. If registration works, the user is redirected to login with the message "Account created".

**Login:** After logging in, the user is taken to the page they were trying to open earlier.

**Change password:** Here the user enters their old password and the new password twice. The backend checks the old password first. The passwords are stored as bcrypt hashes, not plain text.

I also made the top bar change depending on whether someone is logged in. The Admin link is only visible if the logged-in user is an admin.

![Wrong password message](evidence/01-frontend-dev/T39-wrong-password.png)

*T-39: wrong password.*

![Email already registered message](evidence/01-frontend-dev/T39-email-already-registered.png)

*T-39: that email is already taken.*

![Passwords do not match message](evidence/01-frontend-dev/T39-passwords-do-not-match.png)

*T-39: the two passwords are different.*

![Wrong old password message](evidence/01-frontend-dev/T40-wrong-old-password.png)

*T-40: the old password is wrong.*

![Password changed message](evidence/01-frontend-dev/T40-password-changed.png)

*T-40: password changed.*

![Logged in again](evidence/01-frontend-dev/T40-login-new-password.png)

*T-40: logging in again with the new password.*

### 2.6 Laptop vs VMs

On my laptop, Vite runs on port 5173 and forwards requests starting with `/api` to the backend. After deployment, Nginx does this instead. It serves the built frontend and forwards `/api` requests to VM2. In both cases, the browser is talking to one address, which also avoids CORS issues.

| | Laptop | VMs |
|---|---|---|
| Serves the pages | Vite (5173) | Nginx on VM1 (80) |
| Proxies `/api` | to `127.0.0.1:8000` | to `api.lab.local:8000` |
| Files | the source code | the built `dist/` folder |

I ran `npm run build` to generate the `dist/` folder and copied it to VM1. I also searched the built files for IP addresses and port 8000 to make sure the backend address wasn't there.

![Empty search of the build folder](evidence/01-frontend-dev/T41-no-address-in-build.jpeg)

*T-41: no backend address inside the built files.*

### 2.7 Running the backend on VM2

For the backend on VM2, I used Gunicorn with two uvicorn workers. Having two workers means the other one can still handle requests if one fails. I used systemd to start the backend on boot and restart it if it stops.

These were the steps I followed:
1. Created a separate `minicf` user to run the backend. I disabled login for this user.
2. Copied our committed code into `/opt/minicf`.
3. Installed PostgreSQL, created the database and its user and set up `pg_hba.conf`.
4. Created a virtual environment and installed the required packages.
5. Made a separate `.env` for VM2 with its own keys and restricted who could read it.
6. Created the admin account.
7. Created the service file and enabled it.

Some of the important lines in the service file were:

| Line | Why |
|---|---|
| `User=minicf` | avoid running as root |
| `--workers 2` | run two worker processes |
| `--bind 192.168.20.20:8000` | listen only on the lab network |
| `Restart=always` | restart automatically after a crash |
| `After=postgresql.service` | wait for PostgreSQL to start first |

![Service running](evidence/05-services/T51-api-service-running.jpeg)

*T-51: the service is active and enabled.*

![Listening ports](evidence/05-services/T51-api-ports.jpeg)

*T-51: the backend is on 192.168.20.20:8000 and PostgreSQL only on 127.0.0.1.*

![Health check from the laptop](evidence/05-services/T51-health-from-laptop.jpeg)

*T-51: health check from my laptop.*

### 2.8 Final integration run

For the final integration run, we used Ali's laptop since that's where our two VMs were running. Ali ran the commands on his laptop and I joined remotely.

#### Admin access through VM1

I tested `/api/v1/admin/users` in three cases. When logged in as admin, I got the user list with 200. As a normal user, I got 403 ("Admin only") and when logged out, I got 401 ("Not logged in"). This confirmed that the backend was checking the role and not just depending on the Admin link being hidden.

![Admin gets the list](evidence/06-integration/T53-admin-200.png)
![Normal user gets 403](evidence/06-integration/T53-user-403.png)
![Logged out gets 401](evidence/06-integration/T53-logged-out-401.png)

*T-53: 200 for admin, 403 for a user, 401 when logged out.*

#### Crash test

For this test, Ali stopped the backend process intentionally. We wanted to see if it would start again on its own. Since I had set `Restart=always` in the service file, systemd restarted it. The PID changed from 783 to 1037 and the service was active again.

![Crash test](evidence/08-reboot/T57-crash-test.png)

*T-57: new process ID after the crash.*

#### Reboot

Next, we rebooted both VMs. After they came back up, we checked the services at around 2 minutes of uptime. They were already active and we didn't have to start them manually. We also checked the site we had added earlier and it was still in the list.

![VM2 after reboot](evidence/08-reboot/T57-vm2-after-reboot.png)
![VM1 after reboot](evidence/08-reboot/T57-vm1-after-reboot.png)
![Sites after reboot](evidence/08-reboot/T57-list-after-reboot.png)

*T-57: services and data after reboot.*

#### Another laptop

I then tried opening the site from my own laptop using Tailscale. I could access the pages, but when I tried connecting directly to the backend and the database ports, the connections failed. So from this laptop I could use the website but couldn't access those ports directly.

![Sites from my laptop](evidence/09-remote-clients/T56-laptop-sites.png)

*T-56: the Sites page from my laptop. The Status page and the port test from this laptop are shown in 1.9.*

#### Secrets check

I checked that `.env` wasn't being tracked by git. On VM2, the file permissions restrict reading it to its owner and the `minicf` group. I also searched the frontend files on VM1 for the secret key names and didn't find any.

![No .env in git](evidence/06-integration/T60-laptop-no-env.png)
![.env permissions on VM2](evidence/06-integration/T60-vm2-env.png)
![No secrets on VM1](evidence/06-integration/T60-vm1-no-secrets.png)

*T-60: secrets stay on VM2.*

### 2.9 Q5: Why doesn't the browser talk to VM2 directly?

The main reason is that VM2 has both our backend and database. We don't want every client connecting to it directly. Instead, the browser sends requests to VM1 and VM1 forwards the API requests to VM2. Other devices access VM1 through port 8080 on the laptop.

Another reason is CORS. Since the frontend and API appear to come from the same origin, I didn't have to configure CORS separately and the `SameSite=Strict` cookie works. Also, if VM2's IP changes, I only need to update one line in `/etc/hosts` on VM1. We could also add things like HTTPS or rate limiting at VM1 later.

One downside is that there are two connections now: browser to VM1 and VM1 to VM2. The backend sees VM1's IP instead of the client's IP. To deal with this, Nginx sends the client's IP in the `X-Real-IP` header.

(My laptop can still access VM2 directly through the lab network. That's how I ran the health check earlier. The browser using the website doesn't connect to VM2 directly.)

![Status page through VM1](evidence/06-integration/T54-status-through-vm1.jpeg)

*T-54: the backend sees 192.168.20.10 (VM1), and X-Real-IP shows 192.168.20.1 (my laptop).*

---

## Part 3: Records pages and PostgreSQL on VM2

Zoha Sohail (BSCS25020)

This part of the report covers:

- the three pages for sites: the list, the form and the admin page
- how the form shows errors for bad input
- PostgreSQL on VM2
- the two settings that lock PostgreSQL down: listen_addresses and pg_hba.conf
- the database evidence on the VMs
- the answer to Q3
- how the three of us worked together using Git

The VM results in this part were taken on our deployment host (Ali's laptop), and the hostnames bscs25020-api and bscs25020-web are visible in the screenshots.

### 3.1 Testing setup

- **Laptop:** Windows 11, with the backend running on 127.0.0.1:8000
- **Frontend:** the Vite dev server on http://127.0.0.1:5173, which sends /api/ requests to the backend
- **Database for the page tests:** PostgreSQL on my laptop, the same one as Phase 1
- **Test accounts:** a normal user, a second normal user and an admin, all made only for testing in my own database

For the pages I used my own laptop. The pages call the same /api/v1 paths whether they run on the dev server or behind Nginx on VM1, so the same code runs on the VMs. PostgreSQL on VM2 is separate and is covered in 3.4 and 3.5.

### 3.2 The three pages

All three pages call the backend only through api.js, which Zainab wrote. The URLs are relative, for example /api/v1/sites. The login token is in an HttpOnly cookie, so my pages never see it.

**SitesView.vue (route /sites)** is the list of the user's sites. It shows a table with name, slug, origin URL, secret, cache, rate limit, status and created date. Every row has an Edit link and a Delete button. Delete asks "Delete <name>?" first. If there are no sites, the page says "No sites yet." The page asks /auth/me who is logged in. Only an admin gets the box "Show all users' sites", which calls GET /sites?all=true.

**SiteFormView.vue (routes /sites/new and /sites/:id/edit)** is one form with two modes.

- **Create mode:** name, slug, origin URL and origin secret. It sends POST /sites. On success it goes back to the list.
- **Edit mode:** it loads the site with GET /sites/{id} and lets the user change the name, cache enabled, cache TTL and rate limit. It sends only those with PATCH. The slug and origin URL are shown greyed out, because the backend refuses to change them.
- The secret is never loaded back into the form. The API only returns "****" and the last 4 characters, so there is nothing to fill in.

**AdminView.vue (route /admin)** shows two read-only tables: all users (id, email, role, created) and all sites. The users table has no password hashes, because the API never sends them. It loads both at the same time. The router already sends a non-admin away, and the backend also answers 403 to a non-admin, so the data is safe even if someone skips the page.

All three pages go to the login page if the backend answers 401.

**Tests on my laptop**

- A normal user created a site, and it showed in the list with the secret as ****1234. This passed.
- The same user edited the site and the list showed the new value. This passed.
- The same user deleted the site after the confirm, and the list showed "No sites yet." This passed.
- The admin opened /admin and saw all users and all sites. This passed.
- The admin opened /sites and got the "Show all users' sites" box. A normal user did not get it. This passed.
- A normal user typed /admin in the address bar and ended up on /sites. This passed.

![New site in the list with the secret masked](evidence/01-frontend-dev/T42-create-ok-list-masked-secret.png)

*T-42: the new site in the list, with the secret shown as ****1234.*

![List after the edit](evidence/01-frontend-dev/T43-edit-ok-list-ttl-120.png)

![Empty list after delete](evidence/01-frontend-dev/T43-delete-empty-list.png)

*T-43: the list after the edit, and the empty list after the delete.*

![Admin page, all users](evidence/01-frontend-dev/T44-admin-all-users.png)

![Admin page, all sites](evidence/01-frontend-dev/T44-admin-all-sites.png)

![Show all users' sites box for the admin](evidence/01-frontend-dev/T44-admin-sites-show-all-switch.png)

*T-44: the admin page with all users and all sites, and the show-all box on the list.*

![Normal user has no Admin link](evidence/01-frontend-dev/T44-non-admin-nav-no-admin-link.png)

*T-44: a normal user has no Admin link. The redirect from /admin to /sites is shown in 2.4.*

### 3.3 Bad input in the form

The backend decides what is valid. The form does not repeat the rules in the browser. I also put novalidate on the form, so the browser's own checks are off. This means a bad value always reaches the backend. The backend answers 400 with a short message, and the form shows that message in red.

The rules come from the backend's schemas_sites.py:

- **name:** 1 to 80 characters, not blank
- **slug:** only a-z, 0-9 and -, 3 to 40 characters, and not used by another site
- **origin URL:** starts with http:// or https://, and is 8 to 2048 characters
- **origin secret:** 8 to 128 characters
- **cache TTL (edit):** 0 to 86400
- **rate limit (edit):** 1 to 10000

The backend also rejects fields it does not know, like owner_id. FastAPI's own 422 is turned into a 400 with the message "Invalid input: <field>".

**Slug already used**

- Typed: slug test-site, which already existed
- Message on the page: Slug already taken

This passed.

**Slug too short**

- Typed: slug AB
- Message on the page: Invalid input: slug

This passed. The slug is also not allowed to have capital letters.

**Wrong URL type**

- Typed: origin URL ftp://example.com
- Message on the page: Invalid input: origin_url

This passed.

**Cache TTL below zero**

- Typed: cache TTL -1 on the edit form
- Message on the page: Invalid input: cache_ttl_s

This passed. After I changed it to 120, the save worked and the list showed "on, 120 s".

Keeping the rules only in the backend means there is one copy to keep correct. It also covers someone who skips the page and calls the API directly with curl.

![Slug already taken](evidence/01-frontend-dev/T42-create-slug-taken.png)

![Bad slug](evidence/01-frontend-dev/T42-create-bad-slug.png)

![Bad origin URL](evidence/01-frontend-dev/T42-create-bad-origin-url.png)

*T-42: the three create errors, each shown in red under the form.*

![Bad cache TTL](evidence/01-frontend-dev/T43-edit-bad-ttl.png)

*T-43: cache TTL -1 refused on the edit form.*

### 3.4 PostgreSQL on VM2

VM2 runs PostgreSQL 16 from Ubuntu's own packages. It has one database called minicf, and one database user called minicf that owns it. I set the password with \password, so PostgreSQL stores only a salted SCRAM hash and never the password itself. The backend on VM2 uses this user through DATABASE_URL in VM2's own .env. That file is never committed.

The steps I wrote for the setup guide are:

- install PostgreSQL with apt
- create the user and database as the postgres user
- set the password with \password minicf
- check the settings with SHOW listen_addresses, SHOW password_encryption and SHOW hba_file, and expect localhost, scram-sha-256 and /etc/postgresql/16/main/pg_hba.conf
- copy deploy/postgres/pg_hba.conf to /etc/postgresql/16/main/pg_hba.conf and restart PostgreSQL

The live pg_hba.conf and listen_addresses on VM2 are shown in 3.5. PostgreSQL being enabled at boot is shown in Part 1 (1.9), where the services on VM2 are enabled and active after the VMs start. The backend logging in to PostgreSQL on 127.0.0.1 with the minicf password is shown by /health in 3.6.

### 3.5 Two locks: listen_addresses and pg_hba.conf

PostgreSQL on VM2 is protected by two different settings. They answer two different questions.

**Lock 1: listen_addresses = 'localhost'**

This decides which addresses PostgreSQL accepts connections on at all. With localhost, port 5432 is only opened on loopback, 127.0.0.1. Nothing is listening on VM2's lab address 192.168.20.20. So a connection from VM1 or from any other device is refused straight away, before anyone can try a password.

**Lock 2: pg_hba.conf**

This decides who may log in over a connection that did reach PostgreSQL. My file, deploy/postgres/pg_hba.conf, has only two rules:

- local, all databases, user postgres, method peer
- host, database minicf, user minicf, address 127.0.0.1/32, method scram-sha-256

The first rule is for admin work. I run sudo -u postgres psql, and peer means PostgreSQL trusts the operating system about who is asking. The second rule lets the user minicf into the database minicf, over TCP, only from 127.0.0.1, and only with a password. Anything that matches no rule is rejected.

The two locks cover different mistakes. If someone changed listen_addresses to '*' by accident, port 5432 would be open on the lab network, but pg_hba.conf has no rule for 192.168.20.0/24, so the login would still be rejected. If someone added a rule that was too wide to pg_hba.conf, listen_addresses would still keep the port closed on the lab address.

**Why scram-sha-256**

- trust lets anyone in without a password.
- md5 stores a hash that is easier to reuse if it leaks.
- scram-sha-256 stores a salted and slow hash, and the password is never sent over the connection, only a proof that the client knows it. It is also the default password_encryption in PostgreSQL 16.

On VM2 I checked these three things, and they match the two locks:

- The live pg_hba.conf has only the two rules above (the comments are filtered out).
- listen_addresses is still 'localhost'.
- sudo ss -tlnp | grep 5432 shows LISTEN on 127.0.0.1:5432, owned by postgres, and no 0.0.0.0. This passed.

From VM1, nc -vz 192.168.20.20 5432 gave "Connection refused". The same check on port 8000 succeeded, so VM1 can reach the backend but not the database. This passed (the screenshot is in 1.5).

![pg_hba.conf, listen_addresses and ss on VM2](evidence/05-services/T49-vm2-pg-hba.png)

*T-49: the two rules in pg_hba.conf, listen_addresses = 'localhost', and PostgreSQL listening only on 127.0.0.1:5432.*

### 3.6 Database evidence on VM2

This repeats my Phase 1 database evidence on the VMs. It shows two things: nothing sensitive is stored in a readable form, and the app really depends on the database.

**Encrypted site fields**

- We made a test site (slug z13-demo) in the browser on the VMs and looked at its row with sudo -u postgres psql on VM2.
- origin_url_enc and origin_secret_enc are long strings starting with gAAAAA, which is Fernet ciphertext. The real origin URL and secret cannot be read from the database.
- The browser shows the same site with the secret masked. This passed.

**Password hashes**

- The password_hash column of the users table holds values starting with $2b$12$, which is bcrypt with cost 12. No readable password is stored. This passed.

**Health with PostgreSQL stopped**

- Through VM1, /api/v1/health gave "database": true.
- After sudo systemctl stop postgresql it gave "database": false. The request itself still worked ("ok": true), so the backend did not crash.
- After sudo systemctl start postgresql it gave "database": true again. The response also shows "hostname": "bscs25020-api". This passed.

![Encrypted row in psql on VM2](evidence/10-database/T50-encrypted-row.png)

![The same site in the browser](evidence/10-database/T50-browser-same-site.png)

*T-50: the same site as ciphertext in the database and with the secret masked in the browser.*

![bcrypt password hashes](evidence/10-database/T50-password-hashes.png)

*T-50: every password_hash starts with $2b$12$.*

![Health true, false, true](evidence/10-database/T54-health-true-false-true.png)

*T-54: database true, then false with PostgreSQL stopped, then true again.*

### 3.7 Q3: 127.0.0.1, 0.0.0.0 or a specific IP?

*What is the difference between a server listening on 127.0.0.1, on 0.0.0.0, and on a specific IP address? Which one does each service in our lab use?*

A server chooses which of the machine's addresses it listens on, and only connections sent to those addresses reach it.

- **127.0.0.1** is the loopback address. It never leaves the machine, so only programs on the same machine can connect. It is the strictest choice.
- **0.0.0.0** means every address the machine has. The server can be reached on loopback and on every network adapter. It is the widest choice.
- **A specific IP**, like 192.168.20.20, means only that one adapter. Programs on other networks cannot reach it, and it cannot be reached on 127.0.0.1.

What our services use:

- **PostgreSQL on VM2:** 127.0.0.1, port 5432 (listen_addresses = 'localhost'). Only the backend on the same VM needs it, so nobody else should be able to reach it.
- **Backend on VM2:** 192.168.20.20, port 8000 (gunicorn --bind 192.168.20.20:8000). Nginx on VM1 has to reach it over the lab network, so loopback would not work. I also do not want it on the NAT adapter.
- **Nginx on VM1:** port 80 on every address (listen 80, which is 0.0.0.0). It is the front door. My laptop reaches it on 192.168.20.10, and a phone reaches it through the laptop's port 8080, which VirtualBox forwards to VM1's port 80.

This is the same idea as my socket tests in Phase 1. There the server on 127.0.0.1 refused my phone, and the same server on 0.0.0.0 accepted it. In the VMs the choice is made on purpose for each service. The database is closed to everyone except the backend, the backend is open only to Nginx, and Nginx is the only part that other devices can reach.

### 3.8 Known limits

- The page tests with bad input were done on my laptop with the dev server. On the VMs we checked the database side (3.5 and 3.6), and the pages through VM1 are covered in Parts 1 and 2.
- The admin page is read-only. An admin can see every site there, but cannot edit or delete from that page.
- The form shows only the first bad field, because the backend's message names one field at a time.
- The test accounts are only in my laptop's database, not on the VMs.

### 3.9 Git history

We used the same GitHub repo and the same way of working as in Phase 1. Each of us had our own branch (ali, zainab and zoha). When a task worked, I merged main into my branch, tested it, then merged my branch into main and pushed. Each file has one owner, so there were no conflicts in my files. Every commit message starts with the task ID, for example "Z11: site create and edit form".

My Phase 2 commits are Z9 (pg_hba.conf), Z10 (the list page), Z11 (the form and its evidence), Z12 (the admin page and its evidence) and this report part (Z14).

At the time of writing, git shortlog -sn main shows commits from all three of us:

- Ali Zafar Awan: 38
- Zainab Tariq: 31
- Zoha: 26 (16 as zsohail2407 and 10 as zoha, from two different machines)

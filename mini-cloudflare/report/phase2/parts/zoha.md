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

![New site in the list with the secret masked](../evidence/01-frontend-dev/T42-create-ok-list-masked-secret.png)

*T-42: the new site in the list, with the secret shown as ****1234.*

![List after the edit](../evidence/01-frontend-dev/T43-edit-ok-list-ttl-120.png)

![Empty list after delete](../evidence/01-frontend-dev/T43-delete-empty-list.png)

*T-43: the list after the edit, and the empty list after the delete.*

![Admin page, all users](../evidence/01-frontend-dev/T44-admin-all-users.png)

![Admin page, all sites](../evidence/01-frontend-dev/T44-admin-all-sites.png)

![Show all users' sites box for the admin](../evidence/01-frontend-dev/T44-admin-sites-show-all-switch.png)

*T-44: the admin page with all users and all sites, and the show-all box on the list.*

![Normal user has no Admin link](../evidence/01-frontend-dev/T44-non-admin-nav-no-admin-link.png)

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

![Slug already taken](../evidence/01-frontend-dev/T42-create-slug-taken.png)

![Bad slug](../evidence/01-frontend-dev/T42-create-bad-slug.png)

![Bad origin URL](../evidence/01-frontend-dev/T42-create-bad-origin-url.png)

*T-42: the three create errors, each shown in red under the form.*

![Bad cache TTL](../evidence/01-frontend-dev/T43-edit-bad-ttl.png)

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

![pg_hba.conf, listen_addresses and ss on VM2](../evidence/05-services/T49-vm2-pg-hba.png)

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

![Encrypted row in psql on VM2](../evidence/10-database/T50-encrypted-row.png)

![The same site in the browser](../evidence/10-database/T50-browser-same-site.png)

*T-50: the same site as ciphertext in the database and with the secret masked in the browser.*

![bcrypt password hashes](../evidence/10-database/T50-password-hashes.png)

*T-50: every password_hash starts with $2b$12$.*

![Health true, false, true](../evidence/10-database/T54-health-true-false-true.png)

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

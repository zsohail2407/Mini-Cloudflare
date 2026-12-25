## Part 2: Frontend and backend service (Zainab Tariq, BSCS25086)

## The frontend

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

## Talking to the backend

In `api.js`, I used relative paths for all the requests, for example `/api/v1/auth/me`. I didn't put any IP or port directly in the frontend code. The request goes to the same address the page was loaded from, so I could use the same frontend code on my laptop and on the VMs.

The backend response has `ok: true` and the data if it works, or `ok: false` and an error message if it doesn't. In `api.js`, I return the data in the first case and throw the error in the second so the page can show it. If the backend isn't reachable at all, the message is "Backend not reachable".

![Login request going to localhost:5173](../evidence/01-frontend-dev/T36-relative-requests.jpeg)

*T-36: the login request goes to port 5173, not straight to the backend on 8000.*

## Logging in

The server doesn't keep track of who is logged in between requests. When you log in, it returns a signed JWT in a cookie. The token has your user ID, role and expiry time. The signature is there so the token can't be changed without detection.

The cookie is:
- **HttpOnly**, so JavaScript on the page can't read it
- **SameSite=Strict**, so other websites can't make your browser send it
- valid for 30 minutes
- not marked Secure, since we're still on plain HTTP

Since I can't read the cookie from the frontend code, I call `/auth/me` to find out who is logged in and store the result in memory. When I refresh, that information is lost, so the app calls `/auth/me` again. The cookie is still there, so you don't have to log in again if it hasn't expired.

I also kept the error message the same for a wrong password and an email that isn't registered. This way someone can't tell whether an account exists just from the login error.

![Token cookie marked HttpOnly and Strict](../evidence/01-frontend-dev/T37-cookie-httponly.jpeg)

*T-37: the token cookie is HttpOnly and Strict.*

![Empty local storage](../evidence/01-frontend-dev/T37-localstorage-empty.jpeg)

*T-37: nothing is saved in local storage.*

## Protecting pages

Before loading a page, I check in the router if the user is allowed to access it. If they aren't logged in, I send them to login and keep track of the page they wanted to open. If a normal user tries `/admin`, they get redirected to Sites.

This check alone isn't enough for security because it's on the frontend. Its main purpose is to redirect the user to the right page. The backend still checks the requests itself. 401 means not logged in and 403 means the user doesn't have permission.

![Logged out user sent to login](../evidence/01-frontend-dev/T38-logged-out-redirect.png)

*T-38: opening /sites while logged out leads to the login page.*

![Normal user sent away from admin](../evidence/01-frontend-dev/T44-non-admin-admin-url-redirected.png)

*T-44: a normal user trying /admin ends up on Sites.*

## My pages

**Register:** The user enters their email and password twice. I check if the passwords match before sending anything to the backend. If they don't, an error is shown. If registration works, the user is redirected to login with the message "Account created".

**Login:** After logging in, the user is taken to the page they were trying to open earlier.

**Change password:** Here the user enters their old password and the new password twice. The backend checks the old password first. The passwords are stored as bcrypt hashes, not plain text.

I also made the top bar change depending on whether someone is logged in. The Admin link is only visible if the logged-in user is an admin.

![Wrong password message](../evidence/01-frontend-dev/T39-wrong-password.png)

*T-39: wrong password.*

![Email already registered message](../evidence/01-frontend-dev/T39-email-already-registered.png)

*T-39: that email is already taken.*

![Passwords do not match message](../evidence/01-frontend-dev/T39-passwords-do-not-match.png)

*T-39: the two passwords are different.*

![Wrong old password message](../evidence/01-frontend-dev/T40-wrong-old-password.png)

*T-40: the old password is wrong.*

![Password changed message](../evidence/01-frontend-dev/T40-password-changed.png)

*T-40: password changed.*

![Logged in again](../evidence/01-frontend-dev/T40-login-new-password.png)

*T-40: logging in again with the new password.*


## Laptop vs VMs

On my laptop, Vite runs on port 5173 and forwards requests starting with `/api` to the backend. After deployment, Nginx does this instead. It serves the built frontend and forwards `/api` requests to VM2. In both cases, the browser is talking to one address, which also avoids CORS issues.

| | Laptop | VMs |
|---|---|---|
| Serves the pages | Vite (5173) | Nginx on VM1 (80) |
| Proxies `/api` | to `127.0.0.1:8000` | to `api.lab.local:8000` |
| Files | the source code | the built `dist/` folder |

I ran `npm run build` to generate the `dist/` folder and copied it to VM1. I also searched the built files for IP addresses and port 8000 to make sure the backend address wasn't there.

![Empty search of the build folder](../evidence/01-frontend-dev/T41-no-address-in-build.jpeg)

*T-41: no backend address inside the built files.*


## Running the backend on VM2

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

![Service running](../evidence/05-services/T51-api-service-running.jpeg)

*T-51: the service is active and enabled.*

![Listening ports](../evidence/05-services/T51-api-ports.jpeg)

*T-51: the backend is on 192.168.20.20:8000 and PostgreSQL only on 127.0.0.1.*

![Health check from the laptop](../evidence/05-services/T51-health-from-laptop.jpeg)

*T-51: health check from my laptop.*


## Final integration run

For the final integration run, we used Ali's laptop since that's where our two VMs were running. Ali ran the commands on his laptop and I joined remotely.

### Admin access through VM1

I tested `/api/v1/admin/users` in three cases. When logged in as admin, I got the user list with 200. As a normal user, I got 403 ("Admin only") and when logged out, I got 401 ("Not logged in"). This confirmed that the backend was checking the role and not just depending on the Admin link being hidden.

![Admin gets the list](../evidence/06-integration/T53-admin-200.png)
![Normal user gets 403](../evidence/06-integration/T53-user-403.png)
![Logged out gets 401](../evidence/06-integration/T53-logged-out-401.png)

*T-53: 200 for admin, 403 for a user, 401 when logged out.*

### Crash test

For this test, Ali stopped the backend process intentionally. We wanted to see if it would start again on its own. Since I had set `Restart=always` in the service file, systemd restarted it. The PID changed from 783 to 1037 and the service was active again.

![Crash test](../evidence/08-reboot/T57-crash-test.png)

*T-57: new process ID after the crash.*

### Reboot

Next, we rebooted both VMs. After they came back up, we checked the services at around 2 minutes of uptime. They were already active and we didn't have to start them manually. We also checked the site we had added earlier and it was still in the list.

![VM2 after reboot](../evidence/08-reboot/T57-vm2-after-reboot.png)
![VM1 after reboot](../evidence/08-reboot/T57-vm1-after-reboot.png)
![Sites after reboot](../evidence/08-reboot/T57-list-after-reboot.png)

*T-57: services and data after reboot.*

### Another laptop

I then tried opening the site from my own laptop using Tailscale. I could access the pages, but when I tried connecting directly to the backend and database ports, the connections were refused. So from this laptop I could use the website but couldn't access those ports directly.

![Sites from my laptop](../evidence/09-remote-clients/T56-laptop-sites.png)
![Status page from my laptop](../evidence/09-remote-clients/T56-laptop-status-page.png)
![Ports refused](../evidence/09-remote-clients/T56-laptop-ports-refused.png)

*T-56: access from a second laptop.*

### Secrets check

I checked that `.env` wasn't being tracked by git. On VM2, the file permissions restrict reading it to its owner and the `minicf` group. I also searched the frontend files on VM1 for the secret key names and didn't find any.

![No .env in git](../evidence/06-integration/T60-laptop-no-env.png)
![.env permissions on VM2](../evidence/06-integration/T60-vm2-env.png)
![No secrets on VM1](../evidence/06-integration/T60-vm1-no-secrets.png)

*T-60: secrets stay on VM2.*

## Q5. Why doesn't the browser talk to VM2 directly?

The main reason is that VM2 has both our backend and database. We don't want every client connecting to it directly. Instead, the browser sends requests to VM1 and VM1 forwards the API requests to VM2. Other devices access VM1 through port 8080 on the laptop.

Another reason is CORS. Since the frontend and API appear to come from the same origin, I didn't have to configure CORS separately and the `SameSite=Strict` cookie works. Also, if VM2's IP changes, I only need to update one line in `/etc/hosts` on VM1. We could also add things like HTTPS or rate limiting at VM1 later.

One downside is that there are two connections now: browser to VM1 and VM1 to VM2. The backend sees VM1's IP instead of the client's IP. To deal with this, Nginx sends the client's IP in the `X-Real-IP` header.

(My laptop can still access VM2 directly through the lab network. That's how I ran the health check earlier. The browser using the website doesn't connect to VM2 directly.)

![Status page through VM1](../evidence/06-integration/T54-status-through-vm1.jpeg)

*T-54: the backend sees 192.168.20.10 (VM1), and X-Real-IP shows 192.168.20.1 (my laptop).*
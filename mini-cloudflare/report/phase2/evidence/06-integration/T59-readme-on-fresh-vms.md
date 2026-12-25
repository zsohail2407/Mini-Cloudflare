# T-59: README followed on two fresh VMs

Date: 2026-12-25. Laptop: Ali's (Linux, VirtualBox 7.2.6). Two new Ubuntu Server 24.04.3 VMs were made only for this test.

| README section | Result |
|---|---|
| 6.1 Make the VMs | Worked. Ubuntu was installed with an answer file instead of by hand |
| 6.2 Network | Worked. The VirtualBox settings were made with `VBoxManage` instead of the window |
| 6.3 Copy the code to VM2 | Worked. Branch `ali` was used instead of `main`, because the files were not on `main` yet |
| 6.4 PostgreSQL on VM2 | Worked |
| 6.5 Backend on VM2 | Worked. `.env` was filled in by a script instead of `nano` |
| 6.6 Nginx and the frontend on VM1 | Worked |

One line was added to the README afterwards: the lab IP can take a few seconds to show after `netplan apply`.

**Not tested:** Windows, and a run on another member's laptop.

Smoke test through VM1, from Ali's laptop:

```
$ BASE=http://192.168.20.10/api/v1 bash scripts/smoke.sh
Smoke test against http://192.168.20.10/api/v1
----------------------------------------------------------------
PASS   1  GET /health                                    (got 200)
PASS   2  register new user                              (got 201)
PASS   3  register bad email -> 400 (not 422)            (got 400)
PASS   4  /auth/me without cookie                        (got 401)
PASS   5  login (sets cookie)                            (got 200)
PASS   6  /auth/me with cookie                           (got 200)
PASS   7  POST /sites                                    (got 201)
PASS   8  GET /sites (own list)                          (got 200)
PASS   9  GET /sites/{id}                                (got 200)
PASS  10  GET /sites/999999 -> 404                       (got 404)
PASS  11  /admin/users as normal user                    (got 403)
PASS  12  /admin/users without cookie                    (got 401)
PASS  13  logout                                         (got 200)
PASS  14  /auth/me after logout                          (got 401)
----------------------------------------------------------------
Result: 14 passed, 0 failed (of 14)
```

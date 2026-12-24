# Git Team Guide for Mini Cloudflare

This guide explains how our group of three works together on one repo without breaking each other's code. The rules behind it are in [SRS §9.5](docs/SRS.md#95-git-workflow).

## How it works

- `main` is the shared, working version of the project. **Nobody writes code directly on `main`.**
- Each person has their own branch (a personal copy of the code to work on):

| Person | Branch |
|--------|--------|
| Ali Zafar Awan | `ali` |
| Zainab Tariq | `zainab` |
| Zoha Sohail | `zoha` |

- You work on your branch. When a task works, **you merge your own branch into `main`** and push it, one person at a time. Everyone then pulls `main` into their own branch. We do not use pull requests.

```
main     ──●────────●────────●──────▶
            \      /  \      /         ← you merge your own finished task
your branch  ●──●──●    ●──●─●
```

---

## One-time setup

### 1. Install the tools
- [Git](https://git-scm.com/downloads)
- [VS Code](https://code.visualstudio.com/)
- Python 3.12 or newer, PostgreSQL 16 or newer, curl (on Windows also Git Bash). Details: [SRS §9.1](docs/SRS.md#91-tools-and-versions)

### 2. Tell Git who you are
Open a terminal and run:

```bash
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

Use the same email as your GitHub account, so your commits count as yours (the PDF checks that every member has commits).

### 3. Clone the repo
Pick a folder where you keep projects, then:

```bash
git clone https://github.com/zsohail2407/Mini-Cloudflare.git
cd Mini-Cloudflare
```

`https://github.com/zsohail2407/Mini-Cloudflare.git` is the green **Code** button on the GitHub repo page (HTTPS link). GitHub may ask you to sign in the first time.

### 4. Open it in VS Code

```bash
code .
```

Or: VS Code → **File → Open Folder** → select the cloned folder.

Open the built-in terminal with **Ctrl + `** (backtick). Run all commands below there.

### 5. Switch to your own branch

```bash
git fetch
git switch ali            # use YOUR branch name: ali, zainab or zoha
git branch                # the * shows the branch you are on
```

VS Code also shows the current branch in the **bottom-left corner**. Always check it before you start coding.

### 6. Make your own venv and `.env`

Everything we submit is inside `mini-cloudflare/`. Set up the backend once:

```bash
cd mini-cloudflare/backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then fill in YOUR OWN values (SRS §7.3)
```

`.env` holds your secrets. Git ignores it. **Never commit it and never paste it in the group chat.**

---

## Daily workflow

### Step 1: Before you start work, get the latest code

```bash
git status                # should say "nothing to commit, working tree clean"
git switch main
git pull                  # download the newest main
git switch ali            # back to YOUR branch
git merge main            # bring everyone's latest work into your branch
```

### Step 2: Do your work

Only edit **files you own** ([SRS §9.2](docs/SRS.md#92-folder-and-file-structure)). If you need a change in someone else's file, ask them.

To test, run the backend and open `http://127.0.0.1:8000/docs`:

```bash
cd mini-cloudflare/backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Once `scripts/smoke.sh` exists, also run `bash scripts/smoke.sh` from `mini-cloudflare/`.

### Step 3: Save your work (commit) and upload it (push)

```bash
git status                # check that .env is NOT in the list
git add .
git commit -m "A5: add POST /auth/login"
git push
```

Start every commit message with your **task ID** (`A5`, `G4`, `Z2`…), then say what you did.

> The first time you push your branch, Git may ask you to use `git push -u origin ali` (with your branch name). Run exactly what it suggests.

Commit often (every small finished piece), not once at the end of the day.

### Step 4: When your task is finished, update from main again

Someone else may have merged into `main` while you worked.

```bash
git switch main
git pull
git switch ali
git merge main
git push
```

If Git reports a **conflict**, see the section below before continuing.

### Step 5: Merge your work into main

Only after Step 4, and only when your code runs. Nobody reviews it for you, so test it yourself first.

1. Write **"merging"** in the group chat. **Only one person merges at a time.**
2. Merge and push:

```bash
git status                # must be clean
git switch main
git pull                  # once more, in case main changed in the last minutes
git merge ali             # YOUR branch name
git push
git switch ali            # straight back to your branch
```

3. Write **"merged A5"** (your task ID) in the group chat.

If `git push` is refused because `main` changed, run `git pull` and push again. If `git pull` shows a conflict, fix it (see below) before pushing.

### Step 6: Everyone updates

After a merge, all three start their next task with **Step 1**, so everyone receives the new work.

---

## Fixing a merge conflict

A conflict happens when two people changed the same lines of the same file. Git stops and asks you to decide. Because every file has one owner, this should be rare.

1. Run `git status`. Files marked `both modified` have conflicts.
2. Open the file in VS Code. You'll see:

```
<<<<<<< HEAD
your version of the code
=======
the other person's version
>>>>>>> main
```

3. VS Code shows buttons above it: **Accept Current**, **Accept Incoming**, **Accept Both**. Choose the correct result (or edit by hand), and make sure no `<<<<<<<`, `=======`, `>>>>>>>` lines remain.
4. Save the file, then:

```bash
git add .
git commit -m "Merge main into ali, resolve conflict in <file>"
```

5. Run the backend (and `bash scripts/smoke.sh` if it exists) to confirm everything still works before you push.

If you're unsure which version is correct, **ask the teammate who owns that file** instead of guessing.

---

## If a secret gets committed

For example, `.env` or a real password ends up in a commit.

1. **Tell the group at once.** Don't hide it: it is easy to fix if caught early.
2. **Make new secrets.** This is the real fix, because anyone who saw the old ones can still use them. Generate a new `JWT_SECRET` and `FERNET_KEY` (SRS §7.3) and change the Postgres password:
   ```bash
   sudo -u postgres psql -c "ALTER ROLE minicf WITH PASSWORD '<new-password>';"
   ```
   Then put the new values in your `.env`. Sites you encrypted with the old `FERNET_KEY` can no longer be read; delete them and add them again.
3. **Stop tracking the file** (it stays on your laptop):
   ```bash
   git rm --cached mini-cloudflare/backend/.env
   git commit -m "Stop tracking .env"
   git push
   ```
4. Check `.gitignore` still contains `.env`, and that `git ls-files | grep "\.env$"` prints nothing.

The old secret stays in Git history, which is why step 2 matters most.

---

## Rules

1. **Never code on `main`.** `main` changes only when someone merges their own branch into it (Step 5).
2. **Check your branch** (bottom-left of VS Code, or `git branch`) before editing.
3. **Run `git status` before every `git switch`.** Uncommitted changes can block the switch or follow you to the wrong branch.
4. **Pull from `main` before you start and before you merge.**
5. **Never push code that doesn't run.**
6. **Only edit files you own** ([SRS §9.2](docs/SRS.md#92-folder-and-file-structure)). For example, only Ali edits `main.py`; only Zoha edits `sockets/server.py`.
7. **Commit messages start with the task ID**: `G4: add GET /sites/{id}`, not `update`, `fix` or `.`.
8. **Never commit `.env` or paste secrets** in the chat or the report.

---

## Quick command reference

| What you want | Command |
|---------------|---------|
| Download the repo | `git clone <REPO_URL>` |
| See which branch you're on | `git branch` |
| See what changed | `git status` |
| Get remote branch list | `git fetch` |
| Switch branch | `git switch <branch>` |
| Download newest changes | `git pull` |
| Bring `main` into your branch | `git merge main` |
| Stage all changes | `git add .` |
| Save a snapshot | `git commit -m "A5: message"` |
| Upload your commits | `git push` |
| Merge your branch into `main` | `git switch main`, `git pull`, `git merge <your-branch>`, `git push` |
| Undo uncommitted changes in a file | `git restore <file>` |
| Check no `.env` is tracked | `git ls-files \| grep "\.env$"` (must print nothing) |

## Using the VS Code buttons instead of commands

The **Source Control** icon (left sidebar, third icon) can do the same things:

- **Stage** changes: click `+` next to a file
- **Commit**: type a message, click **Commit**
- **Push / Pull**: click **Sync Changes** or the `...` menu
- **Switch branch**: click the branch name at the bottom-left

The terminal commands above are clearer and work the same for everyone, so use them when something goes wrong.

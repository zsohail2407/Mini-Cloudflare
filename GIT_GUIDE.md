# Git Team Guide for Mini Cloudflare

This guide explains how our group of three works together on one repo without breaking each other's code. The rules behind it are in [SRS §9.5](docs/SRS.md#95-git-workflow).

## How it works

- `main` is the shared, working version of the project. **Nobody writes code on `main`, and nobody pushes to `main`.**
- Each person has their own branch (a personal copy of the code to work on):

| Person | Branch |
|--------|--------|
| Ali Zafar Awan | `ali` |
| Zainab Tariq | `zainab` |
| Zoha Sohail | `zoha` |

- You work on your branch and push it. Then you open a **pull request (PR)** to `main`. A teammate reviews it and merges it. Everyone then pulls `main` into their own branch.
- **Review ring:** each person always reviews the same teammate.

| Author | Reviewer (merges the PR) |
|--------|--------------------------|
| Ali | Zoha |
| Zoha | Zainab |
| Zainab | Ali |

```
main     ──●────────●────────●──────▶
            \      /  \      /         ← each merge is a reviewed PR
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

### Step 5: Open a pull request

1. Open `https://github.com/zsohail2407/Mini-Cloudflare/compare/main...ali` (put your branch name at the end), or on GitHub: **Pull requests → New pull request**, base `main`, compare your branch.
2. **Title:** the task ID and what it does, for example `A5: register, login, logout`.
3. **Description:** what changed and how you tested it.
4. **Reviewers:** add your reviewer from the review ring.
5. Click **Create pull request** and tell the group chat.

**Do not merge it yourself, and never run `git merge` into `main` or `git push` on `main`.** Your reviewer merges it.

While you wait, you can keep working on your branch. New commits you push are added to the same PR.

### Step 6: Review and merge (when you are the reviewer)

Answer within **15 minutes**: the author's next task usually needs this on `main`.

1. On GitHub, open the PR → **Files changed**. Read the code.
2. Try it on your laptop:

   ```bash
   git status                         # must be clean first
   git fetch
   git switch --detach origin/zoha    # the AUTHOR's branch
   # run the backend or the script and check it works
   git switch zainab                  # back to YOUR branch
   ```

3. If something is wrong, leave a comment (**Review changes → Request changes**). The author fixes it and pushes again.
4. If it works: **Review changes → Approve**. Write "merging" in the group chat, click **Merge pull request**, then write "merged".

**Only one merge at a time.**

### Step 7: Everyone updates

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

1. **Never code on `main`, and never push to `main`.** `main` changes only through a reviewed PR.
2. **Check your branch** (bottom-left of VS Code, or `git branch`) before editing.
3. **Run `git status` before every `git switch`.** Uncommitted changes can block the switch or follow you to the wrong branch.
4. **Pull from `main` before you start and before you open a PR.**
5. **Never push code that doesn't run.**
6. **Only edit files you own** ([SRS §9.2](docs/SRS.md#92-folder-and-file-structure)). For example, only Ali edits `main.py`; only Zoha edits `sockets/server.py`.
7. **Commit messages start with the task ID**: `G4: add GET /sites/{id}`, not `update`, `fix` or `.`.
8. **Never commit `.env` or paste secrets** in the chat, the report or a PR.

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
| Try a teammate's PR | `git fetch` then `git switch --detach origin/<their-branch>` |
| Undo uncommitted changes in a file | `git restore <file>` |
| Check no `.env` is tracked | `git ls-files \| grep "\.env$"` (must print nothing) |

## Using the VS Code buttons instead of commands

The **Source Control** icon (left sidebar, third icon) can do the same things:

- **Stage** changes: click `+` next to a file
- **Commit**: type a message, click **Commit**
- **Push / Pull**: click **Sync Changes** or the `...` menu
- **Switch branch**: click the branch name at the bottom-left

Pull requests are opened, reviewed and merged on the GitHub website.

The terminal commands above are clearer and work the same for everyone, so use them when something goes wrong.

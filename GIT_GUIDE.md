# Git Team Guide for FlowState

This guide explains how our group of three works together on one repo without breaking each other's code.

## How it works

- `main` is the shared, working version of the app. **Nobody writes code on `main`.**
- Each person has their own branch (a personal copy of the code to work on):

| Person | Branch |
|--------|--------|
| Zainab Tariq | `zainab` |
| Zoha Sohail | `zoha` |
| Ali Zafar Awan | `ali` |

- You work on your branch, then merge your finished work into `main`. Others then pull it into their own branches.

```
main     ──●────────●────────●──────▶
            \      /  \      /
your branch  ●──●──●    ●──●─●
```

---

## One-time setup

### 1. Install the tools
- [Git](https://git-scm.com/downloads)
- [VS Code](https://code.visualstudio.com/)
- Flutter SDK (already used in class)

### 2. Tell Git who you are
Open a terminal and run:

```bash
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

Use the same email as your GitHub account.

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
git switch member1        # use YOUR branch name
git branch                # the * shows the branch you are on
```

VS Code also shows the current branch in the **bottom-left corner**. Always check it before you start coding.

---

## Daily workflow

### Step 1: Before you start work, get the latest code

```bash
git status                # should say "nothing to commit, working tree clean"
git switch main
git pull                  # download the newest main
git switch member1        # back to your branch (use YOUR branch name)
git merge main            # bring everyone's latest work into your branch
```

### Step 2: Do your work

Write code on your branch. Run the app with `flutter run` to test.

### Step 3: Save your work (commit) and upload it (push)

```bash
git add .
git commit -m "Short message about what you did"
git push
```

> The first time you push a new branch, Git may ask you to use `git push -u origin member1`. Run exactly what it suggests.

Commit often (every small finished piece), not once at the end of the day.

### Step 4: When your feature is finished, update from main again

Someone else may have merged into `main` while you worked.

```bash
git switch main
git pull
git switch member1
git merge main
flutter run               # make sure the app still works
git push
```

If Git reports a **conflict**, see the section below before continuing.

### Step 5: Merge your work into main

```bash
git switch main
git pull                  # once more, in case main changed in the last minutes
git merge member1
git push
```

> Tell the group chat before you do this. **Only one person merges into `main` at a time.**

### Step 6: Tell the others

After you merge, the other two start their next task with **Step 1** so they receive your work.

---

## Fixing a merge conflict

A conflict happens when two people changed the same lines of the same file. Git stops and asks you to decide.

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
git commit -m "Resolve merge conflict with main"
```

5. Run `flutter run` to confirm the app works before you push.

If you're unsure which version is correct, **ask the teammate who wrote the other part** instead of guessing.

---

## Rules

1. **Never code on `main`.** Use it only to `pull` and `merge`.
2. **Check your branch** (bottom-left of VS Code, or `git branch`) before editing.
3. **Run `git status` before every `git switch`.** Uncommitted changes can block the switch or follow you to the wrong branch.
4. **Pull from `main` before you start and before you merge.**
5. **Never push code that doesn't run.**
6. **Split work by file or feature.** Two people editing the same file (for example `main.dart`) causes most conflicts. Agree on who owns what.
7. **Write clear commit messages**: "Add Focus Score calculation", not "update" or "fix".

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
| Save a snapshot | `git commit -m "message"` |
| Upload your commits | `git push` |
| Merge your branch into current branch | `git merge <branch>` |
| Undo uncommitted changes in a file | `git restore <file>` |

## Using the VS Code buttons instead of commands

The **Source Control** icon (left sidebar, third icon) can do the same things:

- **Stage** changes: click `+` next to a file
- **Commit**: type a message, click **Commit**
- **Push / Pull**: click **Sync Changes** or the `...` menu
- **Switch branch**: click the branch name at the bottom-left

The terminal commands above are clearer and work the same for everyone, so use them when something goes wrong.

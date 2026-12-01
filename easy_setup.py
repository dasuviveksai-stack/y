#!/usr/bin/env python3
"""Guided setup: python3 easy_setup.py

Run it again whenever your LeetCode cookies expire. Cookies go straight to
GitHub's encrypted secrets and are never written to disk.
"""

import getpass
import os
import re
import shutil
import subprocess
import sys
import time
import webbrowser

from sync import ROOT, LeetCode, SyncError, git

PROJECT_FILES = [
    ".env.example", ".github/workflows/sync.yml", ".gitignore", "README.md",
    "easy_setup.py", "sync.py", "test_sync.py",
]


def gh(*args, secret=None):
    result = subprocess.run(
        ["gh", *args], cwd=ROOT, input=secret, capture_output=True, text=True
    )
    if result.returncode:
        raise SyncError(f"gh {' '.join(args[:2])} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def succeeds(function, *args):
    try:
        function(*args)
        return True
    except SyncError:
        return False


def yes(question):
    return input(f"{question} [y/n] ").strip().lower() in ("y", "yes")


def read_cookie(name):
    """Read a cookie without showing it.

    macOS terminals cut off pasted lines at about 1,000 characters, and the
    session cookie can be longer, so use the clipboard there.
    """
    if not shutil.which("pbpaste"):
        return getpass.getpass(f"Paste the {name} value (hidden), then press Enter: ").strip()
    input(f"Copy the {name} value, come back here, and press Enter (don't paste it). ")
    value = subprocess.run(["pbpaste"], capture_output=True, text=True).stdout.strip()
    return value


def ask_for_cookies():
    print(
        "\nNow your LeetCode cookies. Opening leetcode.com; sign in if needed.\n"
        "  Chrome:  press Cmd+Option+I (Ctrl+Shift+I on Linux), then go to\n"
        "           Application > Cookies > https://leetcode.com\n"
        "  Firefox: open the developer tools, then Storage > Cookies\n"
        "Double-click a cookie's value to select it, then copy it.\n"
    )
    webbrowser.open("https://leetcode.com")
    while True:
        session = read_cookie("LEETCODE_SESSION")
        csrf = read_cookie("csrftoken")
        if not re.fullmatch(r"[!-:<-~]+", session) or not re.fullmatch(r"\w{16,128}", csrf, re.ASCII):
            print("Those don't look like the right values. Let's try again.\n")
            continue
        print("Checking them with LeetCode...")
        try:
            print(f"Signed in to LeetCode as {LeetCode(session, csrf).username()}")
        except SyncError as error:
            print(f"{error}\n")
            if not yes("Try again?"):
                raise SyncError("Setup stopped. Nothing was saved to GitHub.") from error
            continue
        if shutil.which("pbcopy"):
            subprocess.run(["pbcopy"], input="", text=True)  # clear the clipboard
        return session, csrf


def system_timezone():
    path = os.path.realpath("/etc/localtime")
    return path.split("zoneinfo/", 1)[1] if "zoneinfo/" in path else "UTC"


def is_own_repo():
    return (ROOT / ".git").exists()


def choose_repo(login):
    while True:
        name = input("Repository name [leetcode-solutions]: ").strip() or "leetcode-solutions"
        if not re.fullmatch(r"[A-Za-z0-9._-]+", name):
            print("Use only letters, numbers, dots, dashes and underscores.")
        elif succeeds(gh, "repo", "view", f"{login}/{name}"):
            print(f"{login}/{name} already exists. Choose another name.")
        else:
            break
    public = yes("Make it public, so anyone can see your solutions? (n = private)")
    return f"{login}/{name}", "--public" if public else "--private"


def prepare_git(login):
    if not is_own_repo():
        git(ROOT, "init", "-b", "main")
    # Make this repository (only) use the GitHub CLI's account for pushes.
    helper = "credential.https://github.com.helper"
    git(ROOT, "config", "--replace-all", helper, "")
    git(ROOT, "config", "--add", helper, "!gh auth git-credential")
    if not succeeds(git, ROOT, "rev-parse", "--verify", "HEAD"):
        user_id = gh("api", "user", "--jq", ".id")
        git(ROOT, "config", "user.name", login)
        git(ROOT, "config", "user.email", f"{user_id}+{login}@users.noreply.github.com")
        git(ROOT, "add", "--", *PROJECT_FILES)
        git(ROOT, "commit", "-m", "Add LeetCode sync")


def start_workflow(repo):
    # GitHub can take a few seconds to notice a newly pushed workflow.
    for attempt in range(6):
        try:
            gh("workflow", "run", "sync.yml", "--repo", repo)
            return
        except SyncError:
            if attempt == 5:
                raise
            time.sleep(5)


def main():
    if not shutil.which("gh"):
        raise SyncError("Install the GitHub CLI first: https://cli.github.com")
    if not succeeds(gh, "auth", "status", "--active"):
        raise SyncError("Sign in to GitHub first: gh auth login")

    login = gh("api", "user", "--jq", ".login")
    if not yes(f"Use the GitHub account {login}?"):
        raise SyncError("Run `gh auth login` to switch accounts, then run this again.")

    has_remote = is_own_repo() and succeeds(git, ROOT, "remote", "get-url", "origin")
    if has_remote:
        repo = gh("repo", "view", git(ROOT, "remote", "get-url", "origin"),
                  "--json", "nameWithOwner", "--jq", ".nameWithOwner")
        print(f"Using your existing repository, {repo}.")
    else:
        repo, visibility = choose_repo(login)

    session, csrf = ask_for_cookies()

    if not has_remote:
        if not yes(f"\nCreate {repo} ({visibility[2:]}) on GitHub and start syncing?"):
            raise SyncError("Setup stopped. Nothing was saved to GitHub.")
    if "workflow" not in gh("auth", "status", "--active"):
        print("GitHub needs your permission to add the daily workflow.")
        subprocess.run(
            ["gh", "auth", "refresh", "-h", "github.com", "-s", "workflow"], check=False
        )
    prepare_git(login)
    if not has_remote:
        gh("repo", "create", repo, visibility, "--source", str(ROOT), "--remote", "origin")
    if not git(ROOT, "ls-remote", "--heads", "origin"):
        git(ROOT, "push", "-u", "origin", "HEAD")

    print("Saving your cookies as GitHub secrets...")
    gh("secret", "set", "LEETCODE_SESSION", "--repo", repo, secret=session)
    gh("secret", "set", "LEETCODE_CSRF_TOKEN", "--repo", repo, secret=csrf)
    if not has_remote or "TIMEZONE" not in gh("variable", "list", "--repo", repo):
        timezone = system_timezone()
        gh("variable", "set", "TIMEZONE", "--repo", repo, "--body", timezone)
        print(f"Timezone set to {timezone}.")
    start_workflow(repo)

    print(
        "\nSetup is finished and the first sync has been started.\n"
        f"Check that it succeeds: https://github.com/{repo}/actions\n"
        "It will then run once a day. If your cookies expire, run this again."
    )


if __name__ == "__main__":
    try:
        main()
    except SyncError as error:
        sys.exit(f"Error: {error}")
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nSetup stopped. You can run it again at any time.")

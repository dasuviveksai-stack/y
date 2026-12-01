#!/usr/bin/env python3
"""Sync accepted LeetCode submissions into this git repository.

Each solve becomes one commit, authored at the time it was actually submitted.
Uses only the Python standard library (3.9+). See README.md for setup.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
API_URL = "https://leetcode.com/graphql"
PAGE_SIZE = 20
REQUEST_DELAY = 1.0  # seconds between requests, to be polite to LeetCode
MAX_ATTEMPTS = 4

README_START = "<!-- leetcode:start -->"
README_END = "<!-- leetcode:end -->"
MANAGED_PATHS = ["solutions", "data", "README.md"]

EXTENSIONS = {
    "bash": "sh", "c": "c", "cpp": "cpp", "csharp": "cs", "dart": "dart",
    "elixir": "ex", "erlang": "erl", "golang": "go", "java": "java",
    "javascript": "js", "kotlin": "kt", "mssql": "sql", "mysql": "sql",
    "oraclesql": "sql", "php": "php", "postgresql": "sql", "python": "py",
    "python3": "py", "pythondata": "py", "racket": "rkt", "react": "jsx",
    "ruby": "rb", "rust": "rs", "scala": "scala", "swift": "swift",
    "typescript": "ts",
}

USER_QUERY = "query { userStatus { isSignedIn username } }"

LIST_QUERY = """
query submissions($offset: Int!, $limit: Int!, $lastKey: String, $slug: String) {
  submissionList(offset: $offset, limit: $limit, lastKey: $lastKey, questionSlug: $slug) {
    lastKey
    hasNext
    submissions { id title titleSlug statusDisplay lang timestamp }
  }
}"""

DETAILS_QUERY = """
query details($id: Int!) {
  submissionDetails(submissionId: $id) {
    code
    runtimeDisplay
    runtimePercentile
    memoryDisplay
    memoryPercentile
  }
}"""

QUESTION_QUERY = """
query question($slug: String!) {
  question(titleSlug: $slug) {
    questionFrontendId
    title
    difficulty
    topicTags { name }
  }
}"""


class SyncError(Exception):
    """A problem worth showing to the user without a traceback."""


# --- LeetCode client ---------------------------------------------------------


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse redirects so the session cookie is never sent to another host."""

    def redirect_request(self, *args, **kwargs):
        return None


class LeetCode:
    def __init__(self, session, csrf):
        self.opener = urllib.request.build_opener(NoRedirect)
        self.headers = {
            "Content-Type": "application/json",
            "Referer": "https://leetcode.com",
            "User-Agent": "Mozilla/5.0",
            "Cookie": f"LEETCODE_SESSION={session}; csrftoken={csrf}",
            "x-csrftoken": csrf,
        }

    def query(self, query, **variables):
        body = json.dumps({"query": query, "variables": variables}).encode()
        for attempt in range(1, MAX_ATTEMPTS + 1):
            time.sleep(REQUEST_DELAY)
            try:
                request = urllib.request.Request(API_URL, body, self.headers)
                with self.opener.open(request, timeout=30) as response:
                    result = json.load(response)
                break
            except urllib.error.HTTPError as error:
                if error.code in (401, 403):
                    raise SyncError(
                        f"LeetCode refused the request (HTTP {error.code}). Either your "
                        "cookies have expired, or LeetCode is blocking this network. "
                        "Refresh the cookies first; if a GitHub Actions run still "
                        "fails, run sync.py on your own computer instead."
                    ) from error
                if error.code != 429 and error.code < 500:
                    raise SyncError(f"LeetCode returned HTTP {error.code}.") from error
                reason = f"HTTP {error.code}"
            except (OSError, ValueError) as error:
                # OSError covers timeouts and network errors; ValueError, bad JSON.
                reason = str(error)
            if attempt == MAX_ATTEMPTS:
                raise SyncError(f"LeetCode request kept failing: {reason}")
            wait = 5 * 2 ** (attempt - 1)
            print(f"  request failed ({reason}); retrying in {wait}s")
            time.sleep(wait)

        if result.get("errors"):
            messages = "; ".join(str(e.get("message")) for e in result["errors"])
            raise SyncError(f"LeetCode API error: {messages}")
        return result["data"]

    def username(self):
        status = self.query(USER_QUERY)["userStatus"]
        if not status or not status["isSignedIn"]:
            raise SyncError(
                "Not signed in to LeetCode. Your cookies are wrong or expired; "
                "copy fresh values (see README.md)."
            )
        return status["username"]

    def accepted_since(self, last_id):
        """Return accepted submissions newer than last_id, oldest first."""
        accepted = {}
        offset, last_key = 0, None
        while True:
            page = self.query(
                LIST_QUERY, offset=offset, limit=PAGE_SIZE, lastKey=last_key, slug=""
            )["submissionList"]
            if not page or page["submissions"] is None:
                raise SyncError("LeetCode did not return your submission list.")
            submissions = page["submissions"]
            for item in submissions:
                if int(item["id"]) > last_id and item["statusDisplay"] == "Accepted":
                    accepted[int(item["id"])] = item
            reached_known = any(int(item["id"]) <= last_id for item in submissions)
            if reached_known or not submissions or not page["hasNext"]:
                return [accepted[key] for key in sorted(accepted)]
            offset += len(submissions)
            last_key = page["lastKey"]
            print(f"  scanned {offset} submissions...")

    def details(self, submission_id):
        return self.query(DETAILS_QUERY, id=submission_id)["submissionDetails"]

    def question(self, slug):
        question = self.query(QUESTION_QUERY, slug=slug)["question"]
        if not question:
            raise SyncError(f"LeetCode returned no information for problem '{slug}'.")
        return question


# --- Choosing and writing solutions ------------------------------------------


def local_date(timestamp):
    """Calendar date in the local timezone (set the TZ variable to override)."""
    return time.strftime("%Y-%m-%d", time.localtime(int(timestamp)))


def latest_per_day(submissions):
    """Keep the last accepted submission per problem, language and day.

    Input and output are both ordered oldest first.
    """
    chosen = {}
    for item in submissions:
        key = (item["titleSlug"], item["lang"], local_date(item["timestamp"]))
        chosen[key] = item
    return sorted(chosen.values(), key=lambda item: int(item["id"]))


def safe_name(text):
    """Reduce text from the API to something safe to use in a path."""
    name = re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")
    if not name:
        raise SyncError(f"Cannot build a file name from {text!r}.")
    return name


def solution_path(number, slug, lang):
    folder = f"{safe_name(number).zfill(4)}-{safe_name(slug)}"
    # The language is in the file name because several share an extension
    # (python/python3, mysql/postgresql/...).
    filename = f"{safe_name(lang)}.{EXTENSIONS.get(lang, 'txt')}"
    return f"solutions/{folder}/{filename}"


def format_stat(display, percentile):
    if not display:
        return "n/a"
    if percentile is None:
        return display
    return f"{display} (beats {percentile:.1f}%)"


def record_solution(index, item, details, question):
    """Add one solve to the index and return (problem, solution)."""
    slug, lang = item["titleSlug"], item["lang"]
    problem = index["problems"].setdefault(slug, {"solutions": {}})
    problem.update(
        number=question["questionFrontendId"],
        title=question["title"],
        difficulty=question["difficulty"],
        tags=[tag["name"] for tag in question["topicTags"] or []],
    )
    previous = problem["solutions"].get(lang)
    solution = {
        # Keep the original path if LeetCode ever renumbers a problem.
        "path": previous["path"] if previous
        else solution_path(problem["number"], slug, lang),
        "submission_id": int(item["id"]),
        "timestamp": int(item["timestamp"]),
        "date": local_date(item["timestamp"]),
        "runtime": format_stat(details["runtimeDisplay"], details["runtimePercentile"]),
        "memory": format_stat(details["memoryDisplay"], details["memoryPercentile"]),
    }
    problem["solutions"][lang] = solution
    index["last_submission_id"] = int(item["id"])
    return problem, solution


# --- README ------------------------------------------------------------------


def problem_sort_key(entry):
    number = str(entry[1]["number"])
    return (0, int(number), "") if number.isdigit() else (1, 0, number)


def cell(text):
    return str(text).replace("|", "\\|")


def render_summary(index):
    problems = sorted(index["problems"].items(), key=problem_sort_key)
    counts = Counter(problem["difficulty"] for _, problem in problems)
    lines = [
        f"**{len(problems)} solved**: {counts['Easy']} easy, "
        f"{counts['Medium']} medium, {counts['Hard']} hard",
        "",
        "| # | Problem | Difficulty | Solutions | Topics | Last solved |",
        "|---|---|---|---|---|---|",
    ]
    for slug, problem in problems:
        solutions = problem["solutions"]
        links = ", ".join(
            f"[{cell(lang)}]({solutions[lang]['path']} "
            f"\"{solutions[lang]['runtime']}, {solutions[lang]['memory']}\")"
            for lang in sorted(solutions)
        )
        latest = max(solutions.values(), key=lambda solution: solution["timestamp"])
        lines.append(
            f"| {cell(problem['number'])} "
            f"| [{cell(problem['title'])}](https://leetcode.com/problems/{slug}/) "
            f"| {problem['difficulty']} | {links} "
            f"| {cell(', '.join(problem['tags']))} | {latest['date']} |"
        )
    return "\n".join(lines)


def update_readme(root, index):
    path = root / "README.md"
    text = path.read_text(encoding="utf-8")
    before, start, rest = text.partition(README_START)
    _, end, after = rest.partition(README_END)
    if not start or not end:
        raise SyncError(f"README.md must contain {README_START} and {README_END}.")
    path.write_text(
        f"{before}{start}\n{render_summary(index)}\n{end}{after}", encoding="utf-8"
    )


# --- Local files and git -----------------------------------------------------


def load_env(path):
    """Load KEY=VALUE lines without overriding variables that are already set."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))
    time.tzset()  # apply TZ if .env set it


def load_index(root):
    path = root / "data" / "index.json"
    if not path.exists():
        return {"last_submission_id": 0, "problems": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def write_file(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def git(root, *args):
    result = subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise SyncError(f"git {args[0]} failed: {detail}")
    return result.stdout.strip()


def check_repo(root):
    top = Path(git(root, "rev-parse", "--show-toplevel")).resolve()
    if top != root.resolve():
        raise SyncError("This folder must be its own git repository (see README.md).")
    # Leftovers from an interrupted run must not be mistaken for synced work.
    if git(root, "status", "--porcelain", "--", *MANAGED_PATHS):
        raise SyncError(
            "README.md, solutions/ or data/ has uncommitted changes. "
            "Commit or discard them, then run the sync again."
        )


def save_and_commit(root, index, item, details, question):
    problem, solution = record_solution(index, item, details, question)
    write_file(root / solution["path"], details["code"].rstrip("\n") + "\n")
    write_file(
        root / "data" / "index.json",
        json.dumps(index, indent=2, ensure_ascii=False) + "\n",
    )
    update_readme(root, index)

    paths = [solution["path"], "data/index.json", "README.md"]
    message = (
        f"Solve {problem['number']}. {problem['title']} "
        f"({problem['difficulty']}, {item['lang']})"
    )
    authored = time.strftime(
        "%Y-%m-%dT%H:%M:%S%z", time.localtime(solution["timestamp"])
    )
    git(root, "add", "--", *paths)
    # Naming the paths leaves anything else you have staged out of the commit.
    git(root, "commit", "-m", message, f"--date={authored}", "--", *paths)
    return message


# --- Entry point -------------------------------------------------------------


def sync(client, root, dry_run=False):
    """Sync new solves, oldest first, and return how many were committed.

    Progress is saved in every commit, so an interrupted run resumes cleanly.
    """
    print(f"Signed in to LeetCode as {client.username()}")
    index = load_index(root)
    pending = latest_per_day(client.accepted_since(index["last_submission_id"]))
    if not pending:
        print("Already up to date.")
        return 0

    print(f"{len(pending)} new solve(s) to sync")
    if dry_run:
        for item in pending:
            print(f"  {local_date(item['timestamp'])}  {item['title']} ({item['lang']})")
        return 0

    committed = 0
    for item in pending:
        details = client.details(int(item["id"]))
        if not details or details.get("code") is None:
            client.username()  # stop here if the session expired mid-run
            print(
                f"  WARNING: skipped {item['title']} (submission {item['id']}): "
                "LeetCode did not return its code"
            )
            continue
        question = client.question(item["titleSlug"])
        print("  " + save_and_commit(root, index, item, details, question))
        committed += 1
    print(f"Synced {committed} solve(s).")
    return committed


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--dry-run", action="store_true",
        help="list what would be synced without changing anything",
    )
    parser.add_argument(
        "--push", action="store_true", help="push to GitHub when finished"
    )
    args = parser.parse_args()

    load_env(ROOT / ".env")
    session = os.environ.get("LEETCODE_SESSION", "").strip()
    csrf = os.environ.get("LEETCODE_CSRF_TOKEN", "").strip()
    if not session or not csrf:
        raise SyncError(
            "Set LEETCODE_SESSION and LEETCODE_CSRF_TOKEN (see README.md)."
        )

    if not args.dry_run:
        check_repo(ROOT)
    try:
        sync(LeetCode(session, csrf), ROOT, dry_run=args.dry_run)
    finally:
        # Also runs after a failure, so solves already committed still get pushed.
        if args.push and not args.dry_run:
            git(ROOT, "push", "origin", "HEAD")
            print("Pushed to GitHub.")


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)  # show progress live in CI logs
    try:
        main()
    except SyncError as error:
        sys.exit(f"Error: {error}")
    except KeyboardInterrupt:
        sys.exit("Stopped. Run the sync again to continue where it left off.")

"""Offline tests: python3 -m unittest -v

They use a fake LeetCode client and temporary git repositories.
"""

import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import sync

DAY = 86400
NOON = 1700049600  # 2023-11-15 12:00 UTC


def submission(id, slug="two-sum", lang="python3", when=NOON, status="Accepted"):
    return {
        "id": str(id), "title": slug.replace("-", " ").title(), "titleSlug": slug,
        "statusDisplay": status, "lang": lang, "timestamp": str(when),
    }


class FakeLeetCode(sync.LeetCode):
    """Serves canned responses through the real pagination code."""

    def __init__(self, submissions, missing=(), fail_on=None):
        self.submissions = sorted(submissions, key=lambda s: -int(s["id"]))
        self.missing = missing
        self.fail_on = fail_on
        self.pages = 0

    def query(self, query, **variables):
        if query == sync.USER_QUERY:
            return {"userStatus": {"isSignedIn": True, "username": "tester"}}
        if query == sync.LIST_QUERY:
            self.pages += 1
            start = variables["offset"]
            end = start + variables["limit"]
            return {"submissionList": {
                "lastKey": None,
                "hasNext": end < len(self.submissions),
                "submissions": self.submissions[start:end],
            }}
        if query == sync.DETAILS_QUERY:
            if variables["id"] == self.fail_on:
                raise sync.SyncError("simulated outage")
            if variables["id"] in self.missing:
                return {"submissionDetails": None}
            return {"submissionDetails": {
                "code": f"# submission {variables['id']}",
                "runtimeDisplay": "5 ms", "runtimePercentile": 91.234,
                "memoryDisplay": "17 MB", "memoryPercentile": None,
            }}
        slug = variables["slug"]
        return {"question": {
            "questionFrontendId": "1" if slug == "two-sum" else "20",
            "title": slug.replace("-", " ").title(), "difficulty": "Easy",
            "topicTags": [{"name": "Array"}],
        }}


class SyncTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "commit.gpgsign", "false")
        (self.root / "README.md").write_text(
            f"intro\n{sync.README_START}\n{sync.README_END}\noutro\n"
        )
        self.git("add", ".")
        self.git("commit", "-qm", "init")

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.root, check=True, capture_output=True, text=True
        ).stdout.strip()

    def run_sync(self, client, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            return sync.sync(client, self.root, **kwargs)

    def commit_count(self):
        return int(self.git("rev-list", "--count", "HEAD"))

    def test_creates_one_dated_commit_per_solve(self):
        client = FakeLeetCode([
            submission(1),
            submission(2, "valid-parentheses", "cpp", NOON + DAY),
            submission(3, status="Wrong Answer"),
        ])
        self.assertEqual(self.run_sync(client), 2)
        self.assertEqual(
            self.git("log", "--reverse", "--format=%at", "-2").split(),
            [str(NOON), str(NOON + DAY)],
        )
        code = self.root / "solutions/0001-two-sum/python3.py"
        self.assertEqual(code.read_text(), "# submission 1\n")
        self.assertTrue((self.root / "solutions/0020-valid-parentheses/cpp.cpp").exists())
        readme = (self.root / "README.md").read_text()
        self.assertIn("**2 solved**: 2 easy", readme)
        self.assertIn("5 ms (beats 91.2%), 17 MB", readme)
        self.assertTrue(readme.startswith("intro\n"))
        self.assertTrue(readme.endswith("outro\n"))
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_second_run_only_syncs_new_solves(self):
        first = [submission(1)]
        self.run_sync(FakeLeetCode(first))
        self.assertEqual(self.run_sync(FakeLeetCode(first)), 0)
        self.assertEqual(self.commit_count(), 2)
        later = first + [submission(2, when=NOON + DAY)]
        self.assertEqual(self.run_sync(FakeLeetCode(later)), 1)
        code = self.root / "solutions/0001-two-sum/python3.py"
        self.assertEqual(code.read_text(), "# submission 2\n")

    def test_keeps_latest_per_problem_language_and_day(self):
        chosen = sync.latest_per_day([
            submission(1), submission(2, when=NOON + 60),
            submission(3, lang="cpp"), submission(4, when=NOON + 2 * DAY),
        ])
        self.assertEqual([item["id"] for item in chosen], ["2", "3", "4"])

    def test_pagination_reads_everything_then_stops_at_known(self):
        history = [submission(n) for n in range(1, 46)]
        client = FakeLeetCode(history)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(len(client.accepted_since(0)), 45)
            self.assertEqual(client.pages, 3)
            client.pages = 0
            self.assertEqual(
                [s["id"] for s in client.accepted_since(43)], ["44", "45"]
            )
        self.assertEqual(client.pages, 1)

    def test_resumes_after_a_failure(self):
        history = [submission(1), submission(2, "valid-parentheses")]
        with self.assertRaises(sync.SyncError):
            self.run_sync(FakeLeetCode(history, fail_on=2))
        self.assertEqual(self.commit_count(), 2)
        sync.check_repo(self.root)
        self.assertEqual(self.run_sync(FakeLeetCode(history)), 1)

    def test_skips_submission_without_code(self):
        history = [submission(1), submission(2, "valid-parentheses")]
        self.assertEqual(self.run_sync(FakeLeetCode(history, missing={1})), 1)

    def test_dry_run_changes_nothing(self):
        self.run_sync(FakeLeetCode([submission(1)]), dry_run=True)
        self.assertEqual(self.commit_count(), 1)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_leaves_unrelated_staged_files_alone(self):
        (self.root / "notes.txt").write_text("mine")
        self.git("add", "notes.txt")
        self.run_sync(FakeLeetCode([submission(1)]))
        self.assertEqual(self.git("status", "--porcelain"), "A  notes.txt")

    def test_refuses_dirty_managed_files(self):
        (self.root / "README.md").write_text("edited")
        with self.assertRaisesRegex(sync.SyncError, "uncommitted"):
            sync.check_repo(self.root)

    def test_paths_cannot_escape_solutions(self):
        self.assertEqual(
            sync.solution_path("1", "../../etc/x", "../sh"),
            "solutions/0001-etc-x/sh.txt",
        )

    def test_signed_out_is_reported(self):
        client = FakeLeetCode([])
        signed_out = {"userStatus": {"isSignedIn": False, "username": ""}}
        with mock.patch.object(client, "query", return_value=signed_out):
            with self.assertRaisesRegex(sync.SyncError, "Not signed in"):
                client.username()

    def test_index_is_valid_json(self):
        self.run_sync(FakeLeetCode([submission(7)]))
        index = json.loads((self.root / "data/index.json").read_text())
        self.assertEqual(index["last_submission_id"], 7)


if __name__ == "__main__":
    unittest.main()

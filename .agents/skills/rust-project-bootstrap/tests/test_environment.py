"""Offline checks for the launcher. No vault or live environment required."""

from pathlib import Path
import runpy
import unittest

ensure = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/cursor-environment.py"))["ensure"]
repo = "example/demo"
url = f"https://github.com/{repo}"
item = {"owner": "personal", "name": "demo", "repos": [{"url": url}],
        "repoFile": {"url": url}, "id": "env-1"}


class EnvironmentTest(unittest.TestCase):
    def setUp(self):
        self.calls = []

        def request(query="", payload=None):
            self.calls.append((query, payload))
            return next(self.responses)

        self.request = request

    def test_read_only(self):
        self.responses = iter([{"items": []}])
        self.assertEqual(ensure(repo, False, self.request), ("absent", None))

    def test_create(self):
        self.responses = iter([{"items": []}, item])
        self.assertEqual(ensure(repo, True, self.request), ("created", "env-1"))
        self.assertEqual(self.calls[1][1], {k: v for k, v in item.items() if k != "id"})

    def test_resume(self):
        self.responses = iter([{"items": [], "nextCursor": "a+b"}, {"items": [item]}])
        self.assertEqual(ensure(repo, True, self.request), ("reused", "env-1"))
        self.assertIn("cursor=a%2Bb", self.calls[1][0])

    def test_conflict(self):
        for items in ([dict(item, repoFile=None)], [item, dict(item, id="env-2")]):
            self.responses = iter([{"items": items}])
            with self.assertRaisesRegex(SystemExit, "incompatible"):
                ensure(repo, True, self.request)


if __name__ == "__main__":
    unittest.main()

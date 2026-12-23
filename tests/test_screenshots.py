"""Screenshot checks for file and inline annotations."""

from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/annotate-merge-request/scripts"))
from sync_state import main, screenshot_defects


class ScreenshotTests(unittest.TestCase):
    def check_images(self, body, kind="file"):
        marked = [({"id": 7, "body": body}, {"kind": kind, "slug": "captions"})]
        return screenshot_defects(marked, {"captions": ["Captions — on"]})

    def test_markdown_in_file_and_inline_notes(self):
        self.assertEqual(self.check_images("Text\r\n![Captions — on](https://example.org/a.png)\r\n"), [])
        self.assertEqual(self.check_images("![Captions — on](/uploads/a.png)", "inline"), [])

    def test_links_quotes_and_local_files_do_not_count(self):
        for body in ["[Captions — on](https://example.org/a.png)", "> ![Captions — on](https://example.org/a.png)",
                     "![Captions — on](file:///tmp/a.png)", "![Captions — on](./a.png)"]:
            with self.subTest(body=body):
                self.assertEqual(self.check_images(body)[0]["defect"], "missing screenshot")

    def test_duplicates_and_missing_target(self):
        result = self.check_images("![Captions — on](https://example.org/1.png)\n![Captions — on](https://example.org/2.png)")
        self.assertEqual(result[0]["defect"], "duplicate screenshot")
        self.assertEqual(result[0]["comment_id"], 7)
        missing = screenshot_defects([], {"captions": ["Captions — on"]})
        self.assertIsNone(missing[0]["comment_id"])
        self.assertEqual(missing[0]["defect"], "missing screenshot")


class ScreenshotPlanTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        inventory = root / "inventory.json"
        inventory.write_text(json.dumps({"files": [{"path": "menu.js", "file_fingerprint": "abc"}]}))
        comments = root / "comments.json"
        comments.write_text(json.dumps([
            {"id": 1, "body": "<!-- sdmr:v1 kind=overview -->"},
            {"id": 2, "body": "![Open](/uploads/open.png)\n"
                              "<!-- sdmr:v1 kind=file slug=menu anchor=menu.js ffp=abc -->"},
            {"id": 3, "in_reply_to_id": 2, "body": "![Closed](/uploads/closed.png)"},
        ]))
        self.args = ["--inventory", str(inventory), "--comments", str(comments), "--json"]
        self.plan = root / "screenshots.json"

    def report(self, plan=None):
        args = self.args.copy()
        if plan is not None:
            self.plan.write_text(json.dumps(plan))
            args.extend(["--screenshots", str(self.plan)])
        output = StringIO()
        with redirect_stdout(output):
            main(args)
        return json.loads(output.getvalue())

    def test_unchanged_comment_needs_all_planned_images_in_the_comment_itself(self):
        self.assertEqual(self.report()["defects"], [])
        report = self.report({"menu": ["Open", "Closed"]})
        self.assertEqual(report["summary"]["ok"], 1)
        self.assertEqual(report["summary"]["defects"], 1)
        self.assertEqual(report["defects"], [
            {"comment_id": 2, "defect": "missing screenshot", "detail": "menu — Closed"}
        ])

    def test_invalid_plan_is_rejected(self):
        for plan in [{"menu": "Open"}, {"menu": ["Open", "Open"]}, {" ": ["Open"]}]:
            with self.subTest(plan=plan), redirect_stderr(StringIO()), self.assertRaises(SystemExit) as err:
                self.report(plan)
            self.assertEqual(err.exception.code, 2)

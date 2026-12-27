"""Check the line breaks in the Markdown examples copied into review comments."""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "skills/annotate-merge-request/references/annotation-format.md"


def examples(path):
    return re.findall(r"```markdown\n(.*?)\n```", path.read_text(encoding="utf-8"), re.DOTALL)


class LineBreakTests(unittest.TestCase):
    def test_form_reset_has_three_claims_in_one_paragraph(self):
        body = next(example for example in examples(GUIDE) if "shouldDirty" in example)
        lines = body.splitlines()
        self.assertEqual([line.endswith("\\") for line in lines], [True, True, False])
        for line, setting in zip(lines, ("onChange", "shouldDirty", "shouldValidate")):
            self.assertIn(setting, line)

    def test_no_accidental_wrapping_in_prose(self):
        # The examples use GitLab syntax. A bare newline collapses on GitLab
        # but breaks the sentence in a GitHub PR comment.
        for path in (GUIDE, ROOT / "README.md"):
            for body in examples(path):
                for paragraph in body.split("\n\n"):
                    if paragraph.startswith(("|", "<!--")):
                        continue
                    lines = paragraph.splitlines()
                    with self.subTest(file=path.name, paragraph=paragraph):
                        for line, following in zip(lines, lines[1:]):
                            if re.match(r"(?:- |\d+\. )", following):
                                self.assertFalse(line.endswith("\\"), line)
                            else:
                                self.assertTrue(line.endswith("\\"), line)
                        self.assertFalse(paragraph.endswith("\\"))

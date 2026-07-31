import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
SKILL = ROOT / "skills" / "wealthinsight-agent"


class SkillLayoutTests(unittest.TestCase):
    def test_required_skill_metadata_and_resources_exist(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
        self.assertIsNotNone(frontmatter)
        keys = [
            line.split(":", 1)[0]
            for line in frontmatter.group(1).splitlines()
            if ":" in line
        ]
        self.assertEqual(keys, ["name", "description"])
        for relative in (
            "agents/openai.yaml",
            "references/api.md",
            "references/account-enrollment.md",
            "references/manage-on-website.md",
            "scripts/enroll.py",
            "scripts/request.py",
        ):
            self.assertTrue((SKILL / relative).is_file(), relative)

    def test_skill_points_to_enrollment_and_website_management(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("scripts/enroll.py", text)
        self.assertIn("scripts/request.py", text)
        self.assertIn("references/manage-on-website.md", text)
        self.assertIn("/agent/security-prices/refresh", text)
        self.assertIn(
            "https://getwealthinsight.com/pages/agent-access.html",
            (SKILL / "references/manage-on-website.md").read_text(encoding="utf-8"),
        )


if __name__ == "__main__":
    unittest.main()

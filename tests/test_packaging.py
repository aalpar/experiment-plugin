"""What `claude plugin validate` does not check: prose pointing at files that
exist, manifests that agree, and a findings table that matches the script."""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "experiment"
SKILL = PLUGIN / "skills" / "experiment"


class Packaging(unittest.TestCase):
    def test_manifests_agree(self) -> None:
        plugin = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        entry = next(p for p in market["plugins"] if p["name"] == plugin["name"])
        self.assertEqual(ROOT / entry["source"], PLUGIN)
        self.assertEqual(entry["version"], plugin["version"])
        self.assertEqual(entry["description"], plugin["description"])

    def test_skill_cites_existing_files(self) -> None:
        text = (SKILL / "SKILL.md").read_text()
        cited = set(re.findall(r"`((?:templates|references|scripts)/[\w.-]+)`", text))
        self.assertTrue(cited)
        for rel in cited:
            self.assertTrue((SKILL / rel).exists(), rel)
        for rel in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/(\S+?)\"", text):
            self.assertTrue((PLUGIN / rel).exists(), rel)

    def test_checks_reference_lists_every_finding(self) -> None:
        script = (SKILL / "scripts" / "experiment.py").read_text()
        emitted = set(re.findall(r'finding\("([a-z-]+)"', script))
        documented = set(re.findall(r"^\| `([a-z-]+)` \|",
                                    (SKILL / "references" / "checks.md").read_text(), re.M))
        self.assertEqual(emitted, documented - {"freeze", "run", "score", "amend", "close"})


if __name__ == "__main__":
    unittest.main()

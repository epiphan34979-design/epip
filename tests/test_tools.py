import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "skills/grill-my-repo/scripts"


class Tools(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.repo = self.home / "demo repo"
        self.repo.mkdir()

    def invoke(self, script, *args):
        return subprocess.check_output(
            [sys.executable, "-I", TOOLS / script, *args],
            env=dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home)),
            cwd=self.repo, text=True)

    def test_scan(self):
        (self.repo / "demo.py").write_text(
            "raise RuntimeError()\nasync def test(): pass")
        (self.repo / "bad.py").write_text("def (")
        (self.repo / ".private.py").write_text("def secret(): pass")
        rows = list(map(json.loads, self.invoke("scan_repo.py", self.repo).splitlines()))
        self.assertEqual(rows, [{"file": "bad.py", "skipped": "SyntaxError"},
                                {"file": "demo.py", "symbol": "test", "line": 2}])

    def test_cards(self):
        def cards(*args):
            return self.invoke("progress.py", self.repo, *args)
        self.assertEqual(json.loads(cards("review")), [])
        cards("save", "stock", "guided", "retry")
        cards("save", "stock", "independent", "timeout")
        cards("save", "支付", "unresolved", "refund")
        rows = json.loads(cards("review"))
        self.assertEqual([item["topic"] for item in rows], ["支付", "stock"])
        self.assertEqual(rows[1]["level"], "independent")
        self.assertEqual(list(self.repo.iterdir()), [])
        other = self.home / "other"
        other.mkdir()
        self.assertEqual(json.loads(self.invoke("progress.py", other, "review")), [])

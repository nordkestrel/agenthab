"""Black-box checks against isolated local workspaces."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "agenthab.py"


class Handoffs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.root = self.base / ".agenthab"
        self.card = self.root / "1.md"
        self.cli("init")
        self.cli("add", "plan", "Save leading zeros", "Keep 00701 intact.")

    def invoke(self, *args):
        return subprocess.run([sys.executable, str(CLI), *args], cwd=self.base,
                              text=True, capture_output=True, timeout=15)

    def cli(self, *args, fail=False):
        result = self.invoke(*args)
        self.assertEqual(result.returncode, int(fail), result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stderr if fail else result.stdout

    def test_round_trip(self):
        (self.root / "CONTEXT.md").write_text("Use the CSV fixture.")
        self.cli("claim", "1", "a")
        self.cli("pause", "1", "a", "Next: remove the cast.")
        self.cli("claim", "1", "b")
        self.cli("submit", "1", "b", "Passed round-trip check.")
        brief = self.cli("brief", "1")
        for part in ["Use the CSV fixture.", "00701", "Next: remove", "Passed", "[review] (b)"]:
            self.assertIn(part, brief)
        self.cli("approve", "1", "c", "Retested.")
        self.assertIn("[done]", self.cli("list"))
        self.cli("claim", "1", "d", fail=True)
        self.cli("note", "1", "a", "Reopen", fail=True)

    def test_return_and_resubmit(self):
        self.cli("claim", "1", "a")
        self.cli("submit", "1", "a", "Verified")
        self.cli("approve", "1", "A", "Checked", fail=True)
        self.cli("return", "1", "review", "Test non-ASCII text.")
        self.cli("claim", "1", "b")
        self.cli("submit", "1", "b", "Added Åland")
        self.cli("approve", "1", "review", "Checked")
        self.assertIn("Åland", self.cli("brief", "1"))

    def test_concurrent_claims(self):
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(lambda name: self.invoke("claim", "1", name), "abcd"))
        self.assertEqual(sorted(r.returncode for r in results), [0, 1, 1, 1])
        self.assertEqual(self.card.read_text().count("## Claim"), 1)
        for result in results:
            if result.returncode:
                self.assertIn("owner", result.stderr)

    def test_concurrent_add(self):
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda name: self.cli("add", name, name, "Test"), "abcd"))
        self.assertEqual(len(self.cli("list").splitlines()), 5)

    def test_recover_requires_expected_owner(self):
        self.cli("claim", "1", "old")
        self.cli("recover", "1", "new", "--previous", "wrong", "Stopped.", fail=True)
        self.cli("recover", "1", "new", "--previous", "old", "Stopped.")
        self.cli("submit", "1", "old", "Done", fail=True)
        self.assertIn("Replaced old.", self.cli("brief", "1"))

    def test_refusals_do_not_change_card(self):
        self.cli("claim", "1", "a")
        before = self.card.read_bytes()
        self.cli("pause", "1", "b", "Wrong session", fail=True)
        self.cli("approve", "1", "c", "Early", fail=True)
        self.cli("pause", "1", "a", "  ", fail=True)
        self.cli("note", "1", "a", "x\n## forged entry", fail=True)
        self.cli("init", fail=True)
        self.assertEqual(before, self.card.read_bytes())

    def test_note_and_context(self):
        self.cli("note", "1", "reader", "Which file?")
        self.cli("note", "1", "plan", "export.csv")
        self.assertIn("[open]", self.cli("list"))
        self.assertIn("export.csv", self.cli("brief", "1"))

    def test_symlinks_refused(self):
        external = self.base / "external"
        external.write_text("unchanged")
        (self.root / "2.md").symlink_to(external)
        self.cli("brief", "2", fail=True)
        self.cli("claim", "2", "a", fail=True)
        self.assertEqual(external.read_text(), "unchanged")
        moved = self.base / "moved"
        self.root.rename(moved)
        self.root.symlink_to(moved, target_is_directory=True)
        self.cli("list", fail=True)
        self.cli("init", fail=True)

    def test_damaged_card_refused(self):
        self.card.write_text("hand edited")
        self.cli("claim", "1", "b", fail=True)
        self.assertEqual(self.card.read_text(), "hand edited")

    def test_demo_does_not_change_project(self):
        before = self.card.read_bytes()
        self.assertIn("[done]", self.cli("demo"))
        self.assertEqual(before, self.card.read_bytes())

    def test_git_ignores_local_notes(self):
        subprocess.run(["git", "init", "-q"], cwd=self.base, check=True)
        status = subprocess.check_output(["git", "status", "--porcelain", "-uall"],
                                         cwd=self.base, text=True)
        self.assertEqual(status, "")


if __name__ == "__main__":
    unittest.main()

import subprocess
import tempfile
import unittest
from pathlib import Path

from replay_all import compare, run, sha256, test_count, verify_manifest


class ReplayChecks(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.archive = self.root / "archive"
        self.fresh = self.root / "fresh"
        self.archive.mkdir()
        self.fresh.mkdir()
        for folder in (self.archive, self.fresh):
            (folder / "a.csv").write_bytes(b"x\n1\n")
        self.manifest = self.root / "SHA256SUMS"
        self.entry = f"{sha256(self.archive / 'a.csv')}  a.csv\n"
        self.manifest.write_text(self.entry)

    def test_identical_replay(self):
        self.assertEqual(compare(self.archive, self.fresh, ("a.csv",)), 1)

    def test_changed_replay(self):
        (self.fresh / "a.csv").write_bytes(b"x\n2\n")
        with self.assertRaisesRegex(ValueError, "Replay differs"):
            compare(self.archive, self.fresh, ("a.csv",))

    def test_missing_and_extra_replay(self):
        (self.fresh / "a.csv").unlink()
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            compare(self.archive, self.fresh, ("a.csv",))
        (self.fresh / "a.csv").write_bytes(b"x\n1\n")
        (self.fresh / "extra.csv").write_text("surprise")
        with self.assertRaisesRegex(ValueError, "Unexpected"):
            compare(self.archive, self.fresh, ("a.csv",))

    def test_missing_archived_file(self):
        (self.archive / "a.csv").unlink()
        with self.assertRaisesRegex(ValueError, "missing archive"):
            compare(self.archive, self.fresh, ("a.csv",))

    def test_manifest_mutation(self):
        self.assertEqual(verify_manifest(self.archive, self.manifest), 1)
        (self.archive / "a.csv").write_text("changed")
        with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
            verify_manifest(self.archive, self.manifest)

    def test_manifest_malformed_duplicate(self):
        for text in (self.entry * 2, "not a manifest\n"):
            self.manifest.write_text(text)
            with self.assertRaises(ValueError):
                verify_manifest(self.archive, self.manifest)

    def test_documented_exclusion_must_exist(self):
        self.assertEqual(verify_manifest(self.archive, self.manifest,
                                         skip=("a.csv",)), 0)
        with self.assertRaisesRegex(ValueError, "Missing expected"):
            verify_manifest(self.archive, self.manifest, skip=("missing.csv",))

    def test_test_count_rejects_empty_or_failed(self):
        self.assertEqual(test_count("Ran 3 tests in 0.1s\n\nOK\n"), 3)
        for output in ("Ran 0 tests in 0s\nOK\n", "Ran 1 test in 0s\nFAILED\n"):
            with self.assertRaises(ValueError):
                test_count(output)

    def test_child_failure(self):
        with self.assertRaises(subprocess.CalledProcessError):
            run(self.root, "-c", "raise SystemExit(7)")


if __name__ == "__main__":
    unittest.main()

"""Black-box tests for non-destructive preflight failure modes."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "preflight.py"


class PreflightCliTests(unittest.TestCase):
    def test_missing_asset_root_is_actionable_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--asset-root", str(root / "absent"),
                 "--output-dir", str(root / "output")],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("missing input", result.stderr)
            self.assertFalse((root / "output").exists())


if __name__ == "__main__":
    unittest.main()

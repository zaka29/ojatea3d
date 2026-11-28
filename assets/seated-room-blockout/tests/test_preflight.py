"""Exercise orchestration with real files and a controlled Blender boundary."""

import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import preflight
from study_contract import StudyError, validate_inventory


class PreflightTests(unittest.TestCase):
    def test_success_pins_files_and_refuses_overwrite(self):
        self.run_fixture("success")

    def test_changed_source_during_inspection_writes_nothing(self):
        self.run_fixture("source-change")

    def test_failed_blender_writes_nothing(self):
        self.run_fixture("blender-failure")

    def test_missing_inventory_writes_nothing(self):
        self.run_fixture("missing-inventory")

    def run_fixture(self, outcome):
        with tempfile.TemporaryDirectory(dir=preflight.HERE) as directory:
            workspace = Path(directory)
            authoring = workspace / "authoring"
            source = workspace / "source"
            authoring.mkdir()
            source.mkdir()
            (workspace / "src").mkdir()
            for name in ("App.tsx", "sceneLayout.ts"):
                (workspace / "src" / name).write_text("app reference")
            for name in ("cup.blend", "README.md", "asset-metadata.json"):
                (source / name).write_text("pinned input")
            spec = {"branch": "furnishing", "commit": "pinned", "references": [],
                    "assets": {"cup": {"file": "cup.blend", "collection": "CUP", "anchors": []}}}
            (authoring / "input-spec.json").write_text(json.dumps(spec))
            blender = workspace / "blender"
            blender.touch()
            output = workspace / "output"
            inventory = {"blenderVersion": "test-double", "missingResources": [],
                         "assets": {"cup": {"collection": "CUP", "nodes": [],
                                             "bounds": {"min": [0, 0, 0], "max": [1, 1, 1]}}}}

            def git_result(root, *args):
                return "furnishing" if args[0] == "branch" else "pinned"

            def blender_result(command, **kwargs):
                self.assertIn("--background", command)
                self.assertIn("--factory-startup", command)
                if outcome == "source-change":
                    (source / "cup.blend").write_text("changed")
                if outcome != "missing-inventory":
                    destination = Path(command[command.index("--output") + 1])
                    destination.write_text(json.dumps(inventory))
                return subprocess.CompletedProcess(command, 1 if outcome == "blender-failure" else 0,
                                                   stdout="inspection", stderr="failure")

            with patch.object(preflight, "HERE", authoring), patch.object(preflight, "WORKSPACE", workspace), \
                    patch.object(preflight, "git", side_effect=git_result), \
                    patch.object(preflight.subprocess, "run", side_effect=blender_result):
                if outcome != "success":
                    message = {"source-change": "source changed", "blender-failure": "inspection failed",
                               "missing-inventory": "no inventory"}[outcome]
                    with self.assertRaisesRegex(StudyError, message):
                        preflight.preflight(source, output, blender)
                    self.assertFalse(output.exists())
                    return
                result = preflight.preflight(source, output, blender)
                self.assertEqual(result["sourceFilesChecked"], 3)
                manifest = json.loads((output / "input-manifest.json").read_text())
                self.assertEqual(manifest["commit"], "pinned")
                self.assertEqual(manifest["files"]["cup.blend"]["bytes"], 12)
                report = json.loads((output / "preflight-report.json").read_text())
                validate_inventory(report["inventory"], spec["assets"])
                with self.assertRaisesRegex(StudyError, "output exists"):
                    preflight.preflight(source, output, blender)

    def test_git_failure_is_actionable(self):
        with patch.object(preflight.subprocess, "run", return_value=subprocess.CompletedProcess(
                [], 1, stdout="", stderr="source unavailable")):
            with self.assertRaisesRegex(StudyError, "source Git check failed: source unavailable"):
                preflight.git(Path.cwd(), "rev-parse", "HEAD")

    def test_git_success_returns_trimmed_output(self):
        with patch.object(preflight.subprocess, "run", return_value=subprocess.CompletedProcess(
                [], 0, stdout="pinned\n", stderr="")):
            self.assertEqual(preflight.git(Path.cwd(), "rev-parse", "HEAD"), "pinned")

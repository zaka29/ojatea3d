"""Behavior tests for the study's safety and interchange boundary."""

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from study_contract import (
    StudyError, collect_inputs, guard_output, validate_contract,
    validate_inventory, verify_inputs,
)


IDENTITY = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]


def contract():
    return {
        "schemaVersion": 1,
        "layoutRevision": 1,
        "coordinates": {
            "units": "metres", "handedness": "right", "up": "+Z",
            "right": "+X", "rear": "+Y", "origin": "floor-below-table-centre",
            "runtimeCalibration": "not-calibrated",
            "tableSurface": .720, "serviceSurface": .756,
            "supportTolerance": .002,
        },
        "objects": {
            name: {"frame": "world", "matrix": copy.deepcopy(IDENTITY)}
            for name in ("table", "tray", "kettle", "caddy", "kyusu", "cup", "scoop")
        },
        "profiles": {
            name: {
                "size": size, "projection": "perspective", "matrix": copy.deepcopy(IDENTITY),
                "verticalFovDegrees": fov, "near": .01, "far": 20,
                "quaternion": [0, 0, 0, 1],
            }
            for name, size, fov in (
                ("desktop", [1440, 900], 43), ("portrait", [390, 844], 48)
            )
        },
    }


class ContractTests(unittest.TestCase):
    def test_valid_physical_contract(self):
        validate_contract(contract())

    def test_missing_objects_and_frames_fail_with_context(self):
        for name in ("cup", "scoop", "table"):
            data = contract()
            del data["objects"][name]
            with self.subTest(name=name), self.assertRaisesRegex(StudyError, name):
                validate_contract(data)
        data = contract()
        data["objects"]["cup"]["frame"] = "tray-local-unspecified"
        with self.assertRaisesRegex(StudyError, "frame"):
            validate_contract(data)

    def test_coordinate_and_height_corruption_is_rejected(self):
        for key, value in (
            ("units", "centimetres"), ("up", "+Y"), ("right", "-X"),
            ("rear", "-Y"), ("handedness", "left"), ("origin", "unknown"),
            ("runtimeCalibration", "calibrated"), ("tableSurface", .75),
            ("serviceSurface", .76), ("supportTolerance", .1),
        ):
            data = contract()
            data["coordinates"][key] = value
            with self.subTest(key=key), self.assertRaises(StudyError):
                validate_contract(data)

    def test_invalid_schema_or_revision_is_rejected(self):
        for key, value in (("schemaVersion", 2), ("schemaVersion", True), ("layoutRevision", 0), ("layoutRevision", True)):
            data = contract()
            data[key] = value
            with self.subTest(key=key), self.assertRaises(StudyError):
                validate_contract(data)

    def test_nonfinite_nonrigid_or_malformed_matrices_fail(self):
        matrices = [[], [[1, 2]], copy.deepcopy(IDENTITY), copy.deepcopy(IDENTITY),
                    copy.deepcopy(IDENTITY), copy.deepcopy(IDENTITY)]
        matrices[2][0][3] = float("nan")
        matrices[3][0][0] = 2
        matrices[4][3][0] = 1
        matrices[5][0][0] = -1
        for matrix in matrices:
            data = contract()
            data["objects"]["cup"]["matrix"] = matrix
            with self.subTest(matrix=matrix), self.assertRaisesRegex(StudyError, "cup"):
                validate_contract(data)

    def test_profile_shape_lens_and_orientation_are_checked(self):
        data = contract()
        del data["profiles"]["portrait"]
        with self.assertRaisesRegex(StudyError, "portrait"):
            validate_contract(data)
        for key, value in (
            ("size", [390, 843]), ("projection", "orthographic"),
            ("verticalFovDegrees", 0), ("verticalFovDegrees", float("inf")),
            ("near", -1), ("far", .001), ("quaternion", [0, 0, 0, 2]),
            ("quaternion", [0, 0, 1, 0]), ("matrix", [[0]]),
        ):
            data = contract()
            data["profiles"]["portrait"][key] = value
            with self.subTest(key=key), self.assertRaises(StudyError):
                validate_contract(data)

    def test_json_round_trip_preserves_transform_contract(self):
        data = contract()
        data["objects"]["cup"]["matrix"][0][3] = .31
        restored = json.loads(json.dumps(data, allow_nan=False))
        validate_contract(restored)
        self.assertEqual(data, restored)


class InputTests(unittest.TestCase):
    def test_missing_inputs_and_path_escape_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for path in ("missing.blend", "../escape.blend"):
                with self.subTest(path=path), self.assertRaises(StudyError):
                    collect_inputs(root, [path])

    def test_manifest_hashes_detect_changed_or_missing_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.blend"
            source.write_bytes(b"test source")
            manifest = collect_inputs(root, ["source.blend"])
            self.assertEqual(manifest["source.blend"]["sha256"], hashlib.sha256(b"test source").hexdigest())
            self.assertEqual(manifest["source.blend"]["bytes"], 11)
            verify_inputs(root, manifest)
            source.write_bytes(b"changed")
            with self.assertRaisesRegex(StudyError, "changed"):
                verify_inputs(root, manifest)
            source.unlink()
            with self.assertRaisesRegex(StudyError, "missing"):
                verify_inputs(root, manifest)

    def test_existing_outputs_live_ui_and_source_overwrites_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.blend"
            source.touch()
            output = root / "study" / "new.blend"
            guard_output(output, root, [source], background=True)
            for path, background in ((source, True), (output, False), (root.parent / "escape.blend", True)):
                with self.subTest(path=path), self.assertRaises(StudyError):
                    guard_output(path, root, [source], background=background)
            output.parent.mkdir()
            output.touch()
            with self.assertRaisesRegex(StudyError, "exists"):
                guard_output(output, root, [source], background=True)

    def test_output_symlink_cannot_escape_workspace(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            (root / "link").symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(StudyError, "workspace"):
                guard_output(root / "link" / "new.blend", root, [], background=True)

    def test_inventory_requires_collections_anchors_and_resource_resolution(self):
        inventory = {"assets": {"cup": {
            "collection": "CUP | Export asset", "nodes": ["cup_anchor_base"],
            "anchors": {"cup_anchor_base": {"matrix": copy.deepcopy(IDENTITY)}},
            "bounds": {"min": [-.05, -.05, 0], "max": [.05, .05, .08]},
        }}, "missingResources": []}
        required = {"cup": {"collection": "CUP | Export asset", "anchors": ["cup_anchor_base"]}}
        validate_inventory(inventory, required)
        for mutate in (
            lambda x: x["assets"].clear(),
            lambda x: x["assets"]["cup"].update(collection="wrong"),
            lambda x: x["assets"]["cup"].update(nodes=[]),
            lambda x: x.update(missingResources=["wood.png"]),
        ):
            data = copy.deepcopy(inventory)
            mutate(data)
            with self.assertRaises(StudyError):
                validate_inventory(data, required)

    def test_inventory_rejects_unusable_bounds_and_anchor_transforms(self):
        required = {"cup": {"collection": "CUP", "anchors": ["base"]}}
        inventory = {"assets": {"cup": {
            "collection": "CUP", "nodes": ["base"],
            "anchors": {"base": {"matrix": copy.deepcopy(IDENTITY)}},
            "bounds": {"min": [-.05, -.05, 0], "max": [.05, .05, .08]},
        }}, "missingResources": []}
        validate_inventory(inventory, required)
        for changes, message in (
            ({"bounds": None}, "cup.*bounds"),
            ({"bounds": {"min": [0, 0], "max": [1, 1, 1]}}, "cup.*bounds"),
            ({"bounds": {"min": [0, 0, 0], "max": [1, float('nan'), 1]}}, "cup.*bounds"),
            ({"bounds": {"min": [0, 0, 0], "max": [1, -1, 1]}}, "cup.*bounds"),
            ({"bounds": {"min": [0, 0, 0], "max": [1, 1, 0]}}, "cup.*bounds"),
            ({"anchors": {}}, "cup.*base"),
            ({"anchors": {"base": {"matrix": [[1]]}}}, "cup.*base"),
        ):
            data = copy.deepcopy(inventory)
            data["assets"]["cup"].update(changes)
            with self.subTest(changes=changes), self.assertRaisesRegex(StudyError, message):
                validate_inventory(data, required)


if __name__ == "__main__":
    unittest.main()

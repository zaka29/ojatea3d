"""Pure, dependency-free checks shared by study authoring and consumers.

Matrices use row-major storage and column-vector multiplication. All errors at
the interchange boundary carry a field/path so invalid input fails explicitly.
"""

import hashlib
import math
from pathlib import Path


class StudyError(ValueError):
    """The study cannot safely be authored or exchanged with these inputs."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise StudyError(message)


def finite(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def rigid_matrix(matrix, label: str) -> None:
    require(isinstance(matrix, list) and len(matrix) == 4, f"{label}: expected 4x4 matrix")
    require(all(isinstance(row, list) and len(row) == 4 for row in matrix), f"{label}: expected 4x4 matrix")
    require(all(finite(v) for row in matrix for v in row), f"{label}: nonfinite matrix")
    require(all(abs(matrix[3][i] - (1 if i == 3 else 0)) < 1e-6 for i in range(4)), f"{label}: nonaffine matrix")
    for i in range(3):
        for j in range(3):
            dot = sum(matrix[k][i] * matrix[k][j] for k in range(3))
            require(abs(dot - (1 if i == j else 0)) < 1e-6, f"{label}: scaling/shear is forbidden")
    a, b, c = [row[:3] for row in matrix[:3]]
    determinant = (a[0] * (b[1] * c[2] - b[2] * c[1])
                   - a[1] * (b[0] * c[2] - b[2] * c[0])
                   + a[2] * (b[0] * c[1] - b[1] * c[0]))
    require(abs(determinant - 1) < 1e-6, f"{label}: reflection is forbidden")


def validate_contract(data: dict) -> None:
    """Validate the physical/camera foundation; geometry checks are separate."""
    require(isinstance(data, dict), "contract: expected object")
    version = data.get("schemaVersion")
    require(type(version) is int and version == 1, "schemaVersion: expected integer 1")
    revision = data.get("layoutRevision")
    require(type(revision) is int and revision > 0, "layoutRevision: expected positive integer")
    coordinates = data.get("coordinates", {})
    require(isinstance(coordinates, dict), "coordinates: expected object")
    for key, expected in {
        "units": "metres", "handedness": "right", "up": "+Z", "right": "+X",
        "rear": "+Y", "origin": "floor-below-table-centre",
        "runtimeCalibration": "not-calibrated",
    }.items():
        require(coordinates.get(key) == expected, f"coordinates.{key}: expected {expected}")
    for key, expected in {"tableSurface": .720, "serviceSurface": .756, "supportTolerance": .002}.items():
        value = coordinates.get(key)
        require(finite(value) and abs(value - expected) < 1e-6, f"coordinates.{key}: expected {expected} m")
    objects = data.get("objects", {})
    require(isinstance(objects, dict), "objects: expected object")
    for name in ("table", "tray", "kettle", "caddy", "kyusu", "cup", "scoop"):
        obj = objects.get(name)
        require(isinstance(obj, dict), f"objects.{name}: missing object")
        require(obj.get("frame") == "world", f"objects.{name}.frame: expected world")
        rigid_matrix(obj.get("matrix"), f"objects.{name}")
    profiles = data.get("profiles", {})
    require(isinstance(profiles, dict), "profiles: expected object")
    for name, size in {"desktop": [1440, 900], "portrait": [390, 844]}.items():
        camera = profiles.get(name)
        require(isinstance(camera, dict), f"profiles.{name}: missing profile")
        require(camera.get("size") == size, f"profiles.{name}.size: expected {size}")
        require(camera.get("projection") == "perspective", f"profiles.{name}: expected perspective")
        fov, near, far = (camera.get(key) for key in ("verticalFovDegrees", "near", "far"))
        require(finite(fov) and 0 < fov < 179, f"profiles.{name}: invalid FOV")
        require(finite(near) and finite(far) and 0 < near < far, f"profiles.{name}: invalid clipping planes")
        rigid_matrix(camera.get("matrix"), f"profiles.{name}")
        q = camera.get("quaternion")
        require(isinstance(q, list) and len(q) == 4 and all(finite(v) for v in q), f"profiles.{name}: invalid quaternion")
        require(abs(sum(v * v for v in q) - 1) < 1e-6, f"profiles.{name}: quaternion must be normalized")
        x, y, z, w = q
        rotation = [
            [1 - 2 * (y*y + z*z), 2 * (x*y - z*w), 2 * (x*z + y*w)],
            [2 * (x*y + z*w), 1 - 2 * (x*x + z*z), 2 * (y*z - x*w)],
            [2 * (x*z - y*w), 2 * (y*z + x*w), 1 - 2 * (x*x + y*y)],
        ]
        require(all(abs(rotation[i][j] - camera["matrix"][i][j]) < 1e-6 for i in range(3) for j in range(3)), f"profiles.{name}: quaternion/matrix disagree")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_inputs(root: Path, relative_paths: list) -> dict:
    root = root.resolve()
    result = {}
    for relative in sorted(relative_paths):
        path = (root / relative).resolve()
        require(path.is_relative_to(root), f"input escapes root: {relative}")
        require(path.is_file(), f"missing input: {relative}")
        result[relative] = {"sha256": sha256(path), "bytes": path.stat().st_size}
    return result


def verify_inputs(root: Path, manifest: dict) -> None:
    actual = collect_inputs(root, list(manifest))
    for relative, expected in manifest.items():
        require(actual[relative] == expected, f"source changed: {relative}")


def guard_output(output: Path, workspace: Path, sources: list, *, background: bool) -> None:
    require(background, "authoring requires isolated background Blender, not live UI")
    target = output.resolve()
    require(target.is_relative_to(workspace.resolve()), "output must remain inside this workspace")
    require(target not in {Path(source).resolve() for source in sources}, "output would overwrite a source")
    require(not target.exists(), f"output exists; choose a new version: {target}")


def validate_inventory(inventory: dict, required: dict) -> None:
    require(not inventory.get("missingResources"), f"missing resources: {inventory.get('missingResources')}")
    for name, expected in required.items():
        asset = inventory.get("assets", {}).get(name)
        require(isinstance(asset, dict), f"missing asset collection: {name}")
        require(asset.get("collection") == expected["collection"], f"{name}: wrong source collection")
        bounds = asset.get("bounds")
        require(isinstance(bounds, dict), f"{name}.bounds: expected evaluated bounds")
        for limit in ("min", "max"):
            vector = bounds.get(limit)
            require(isinstance(vector, list) and len(vector) == 3
                    and all(finite(value) for value in vector),
                    f"{name}.bounds.{limit}: expected three finite coordinates")
        require(all(low < high for low, high in zip(bounds["min"], bounds["max"])),
                f"{name}.bounds: expected positive physical dimensions")
        for anchor in expected["anchors"]:
            require(anchor in asset.get("nodes", []), f"{name}: missing semantic node {anchor}")
            record = asset.get("anchors", {}).get(anchor)
            require(isinstance(record, dict), f"{name}.{anchor}: missing anchor transform")
            rigid_matrix(record.get("matrix"), f"{name}.{anchor}")

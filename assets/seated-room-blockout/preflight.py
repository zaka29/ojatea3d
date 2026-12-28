"""Pin read-only sources and inspect them without authoring a scene.

Usage and phase boundary: see README.md. Refuses existing outputs. The Blender
adapter runs in a fresh background process and writes no source files.
"""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from study_contract import (
    StudyError, collect_inputs, guard_output, require, sha256,
    validate_inventory, verify_inputs,
)


HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[1]


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    require(result.returncode == 0, f"source Git check failed: {result.stderr.strip()}")
    return result.stdout.strip()


def preflight(asset_root: Path, output: Path, blender: Path) -> dict:
    spec = json.loads((HERE / "input-spec.json").read_text())
    paths = set(spec["references"])
    for source in spec["assets"].values():
        paths.update([source["file"], str(Path(source["file"]).parent / "README.md"),
                      str(Path(source["file"]).parent / "asset-metadata.json")])
    inputs = collect_inputs(asset_root, list(paths))
    require(git(asset_root, "rev-parse", "HEAD") == spec["commit"], "furnishing source commit drift")
    require(git(asset_root, "branch", "--show-current") == spec["branch"], "furnishing source branch drift")
    for relative in inputs:
        git(asset_root, "ls-files", "--error-unmatch", relative)
    git(asset_root, "diff", "--quiet", spec["commit"], "--", *sorted(inputs))
    require(blender.is_file(), f"missing Blender executable: {blender}")
    destinations = [output / name for name in ("input-manifest.json", "preflight-report.json")]
    for path in destinations:
        guard_output(path, WORKSPACE, [asset_root / p for p in inputs], background=True)
    with tempfile.TemporaryDirectory(prefix="ojatea-preflight-") as temporary:
        inventory_path = Path(temporary) / "inventory.json"
        process = subprocess.run([
            str(blender), "--background", "--factory-startup", "--python-exit-code", "1",
            "--python", str(HERE / "inspect_sources.py"), "--",
            "--asset-root", str(asset_root), "--spec", str(HERE / "input-spec.json"),
            "--output", str(inventory_path),
        ], capture_output=True, text=True)
        require(process.returncode == 0, f"Blender source inspection failed:\n{process.stdout}\n{process.stderr}")
        require(inventory_path.is_file(), "Blender produced no inventory")
        inventory = json.loads(inventory_path.read_text())
    validate_inventory(inventory, spec["assets"])
    verify_inputs(asset_root, inputs)
    app_inputs = collect_inputs(WORKSPACE, ["src/App.tsx", "src/sceneLayout.ts"])
    manifest = {
        "schemaVersion": 1, "branch": spec["branch"], "commit": spec["commit"],
        "resolver": "Pass --asset-root pointing to the pinned furnishing checkout; paths are relative to that root.",
        "files": inputs, "appReference": {"commit": git(WORKSPACE, "rev-parse", "HEAD"), "files": app_inputs},
        "inputSpecSha256": sha256(HERE / "input-spec.json"),
        "blenderVersion": inventory["blenderVersion"],
    }
    report = {
        "status": "passed", "scope": "source preflight only; no room or previews authored",
        "sourceIntegrityBeforeAfter": "passed", "sourceFilesChecked": len(inputs),
        "inventory": inventory,
        "knownLimits": ["No runtime calibration", "No motion-clearance or lighting acceptance",
                        "No authored layout or preview yet", "Blender adapter coverage is not measured by pure-Python tests"],
    }
    output.mkdir(parents=True, exist_ok=True)
    for path, data in zip(destinations, (manifest, report)):
        with path.open("x") as stream:
            json.dump(data, stream, indent=2, allow_nan=False)
            stream.write("\n")
    return {"status": report["status"], "sourceFilesChecked": len(inputs),
            "assets": sorted(inventory["assets"]), "blenderVersion": inventory["blenderVersion"],
            "output": str(output)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset-root", required=True, type=Path)
    parser.add_argument("--output-dir", type=Path, default=HERE)
    parser.add_argument("--blender", type=Path, default=Path("/Applications/Blender.app/Contents/MacOS/blender"))
    args = parser.parse_args()
    try:
        print(json.dumps(preflight(args.asset_root.resolve(), args.output_dir.resolve(), args.blender.resolve()), indent=2))
        return 0
    except (StudyError, OSError, json.JSONDecodeError) as error:
        print(f"preflight: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

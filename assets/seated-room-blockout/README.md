# Seated room blockout

Phase 1 foundation, fresh host-terminal Blender preflight and user manual
verification have passed; remote checkpoint publication is pending. No room
scene, scoop, final camera/layout contract or previews have been authored yet.
The app and original furnishing files are unchanged.

## Prerequisites and inputs

Use Python 3.10 or later and background Blender. The verified environment uses
Python 3.10 and Blender 5.2.3 LTS. Tests and line-coverage measurement use only
standard-library `unittest` and `trace`; no installation is required.

The read-only asset root must be a checkout of `feat/room-furnishing-studies` at
`bd66a700f2cfa20dc25d859081aeae13276a4974`, including its original `assets/` and
`public/environment/` files. [input-spec.json](input-spec.json) names required
collections, semantic nodes and reference documents. Required source files must
be tracked and unchanged. Unrelated dirty files are not read or incorporated.

The path `/Users/hamster1/projects/ojatea3d` was used for the recorded preflight;
pass your own checkout with `--asset-root`. No absolute asset-root dependency is
stored in the manifest. Sources are linked read-only; no binaries are copied.

## Tests and coverage

From this directory:

```sh
python3 -m unittest discover -s tests -v
python3 -m trace --count --summary --missing --coverdir evidence/coverage --ignore-dir /Library/Frameworks/Python.framework/Versions/3.10/lib/python3.10 --module unittest discover -s tests
```

On another Python installation, replace the ignored standard-library directory
with that interpreter's standard-library path. The ignore filter keeps library
coverage out of the report. Generated `.cover` annotations are ignored by Git.

Current evidence: 20 tests pass, with 100% statement-line coverage across the
114 counted lines of `study_contract.py` and 84% across the 77 counted lines of
`preflight.py`. Orchestration tests use real fixture files and a controlled
Blender subprocess boundary, including source mutation and failed inspection.
This is not branch coverage or Blender integration coverage.
`inspect_sources.py` Blender API paths remain uninstrumented. No Python
linter is configured. See [Phase 1 evidence](evidence/phase-1.md).

## Read-only source preflight

From the worktree root:

```sh
python3 assets/seated-room-blockout/preflight.py --asset-root /Users/hamster1/projects/ojatea3d
```

This initial command refuses the recorded outputs now present in this directory.
For independent manual verification, choose a fresh output directory inside this
worktree, for example:

```sh
python3 assets/seated-room-blockout/preflight.py --asset-root /Users/hamster1/projects/ojatea3d --output-dir assets/seated-room-blockout/evidence/manual-preflight
```

Add `--blender /absolute/path/to/blender` on other installations. Blender must be
allowed to launch a background process. The earlier recorded run succeeded;
the restricted-agent resume attempt crashed during Blender startup with
`Arch_ValidateAssumptions`, before producing an inventory. The subsequent
host-terminal run succeeded; its reports are retained in
`evidence/manual-preflight/`. User manual verification passed. No live UI is touched.
Existing output files, outputs outside this worktree, source overwrites, missing
files, branch/commit drift and changed pinned inputs fail with exit status 2.

The process verifies source hashes before and after Blender inspection, resolves
all six export collections and required semantic nodes, records local bounds and
anchor matrices, and checks linked image resolution. It emits:

- [input-manifest.json](input-manifest.json): 22 furnishing input hashes, source
  branch/commit, app-reference file hashes and Blender version.
- [preflight-report.json](preflight-report.json): actual collection/node/anchor
  inventory, evaluated local bounds, packed-image status and limits.
- [camera-reference.json](camera-reference.json): source-derived initialized and
  settled idle desktop/portrait camera intent; no browser capture is claimed.
  This reference is maintained separately from the preflight's two generated
  JSON files.

## Coordinate boundary and next work

Source studies use metres and +Z up; table surface is 0.720 m and service surface
is 0.756 m above the floor. The app uses procedural +Y-up coordinates with tray
surface Y=-0.561. The basis mapping `(x,y,z) → (x,z,-y)` establishes axes only;
there is no calibrated scale/origin or valid runtime pose conversion.

The foundation validates a versioned camera/layout skeleton with all seven
required object IDs, explicit world matrices and both native-size profiles. Its
tests use synthetic data, not an authored layout. Later phases add geometry,
reservations, projection/overlay checks, editable `.blend`, exact-size previews
and save/reopen evidence. Static support is not motion clearance. Production
GLBs, application changes, final plants and calibrated animation remain outside
this study.

The [track design](../../.cooper/active/seated-room-blockout/design.md) defines
handoff artifacts. Pose work follows the layout contract; lighting review follows
stabilized layout and pose evidence. No downstream-ready handoff is claimed yet.

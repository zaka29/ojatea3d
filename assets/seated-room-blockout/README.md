# Seated room blockout

Review-fix publication: [verification record](evidence/review-fixes/publication.md).
The current validator requires a hash-bound `render-state.json` alongside its
study and contract. The accepted revision 3 bundle includes this sidecar; fresh
builds generate it automatically. Historical Phase 2/revision 2 bundles retain
their original artifacts and are not migrated by this change. Their earlier
verification commands describe the historical tool version.

Phase 3 review candidate: [layout revision 3 handoff](revisions/layout-3-review/handoff.md).
It contains the new desktop/portrait previews, exact contract identity and
manual review steps. The user retained revision 3 for the current static study
and authorized continuation; its [acceptance record](revisions/layout-3-review/handoff-acceptance.json)
freezes the exact baseline for pose validation. The root
`.blend` and contract described below remain the approved Phase 2 artifacts.

Phase 3 uses standard-library projection/PNG/annotation tooling. All 44 tests
pass; new modules measure 99% responsive, 98% raster and 100% annotation
statement-line coverage. Blender API paths remain unmeasured. Exact commands
and limitations are in [Phase 3 evidence](evidence/phase-3.md).

Revision 3 responds to the user's distant-seating feedback with closer cameras
aimed at the tea service. Table edges/legs may crop as context; the complete tray
and tea ware retain their margins. Revision 2 is preserved for comparison and
has not been approved. Its reproduction commands refer to its historical source
hashes; the current builder produces revision 3.

Phase 1 foundation and user manual verification passed; its checkpoint and Git
Notes are published. Phase 2 now supplies an editable linked room, scoop and
static layout contract, with passing save/reopen checks and inspection renders.
Phase 2 user verification passed on 13 December 2026. The app and original furnishing files are
unchanged. Responsive preview acceptance and the downstream handoff remain in
Phase 3.

The user confirmed “manual check passed. check point Phase 2”. This approval
covers the Phase 2 physical/static checks. The contract and fresh-reopen report
retain their original authoring-time status and digests; current approval is
recorded in the Phase 2 execution evidence and aggregate validation report.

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

Current evidence: 29 tests pass, with 100% statement-line coverage across the
114 counted lines of `study_contract.py`, 100% across the 126 counted lines of
`validate_study.py`, and 84% across the 77 counted lines of `preflight.py`.
Orchestration tests use real fixture files and a controlled
Blender subprocess boundary, including source mutation and failed inspection.
This is not branch coverage or Blender integration coverage.
`inspect_sources.py`, `build_study.py` and `verify_study.py` Blender API paths
remain uninstrumented. No Python linter is configured. See
[Phase 1 evidence](evidence/phase-1.md) and [Phase 2 evidence](evidence/phase-2.md).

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

## Phase 2 authoring and saved-file verification

The reviewable [editable study](seated-room-study.blend) uses six independent
collections: Furnishings, Room shell, Scoop blockout, Reservation guides, Study
cameras and Provisional lights. Furnishings are linked from the read-only root;
the room shell and scoop are local editable meshes. The authoritative physical
data is [layout-contract.json](layout-contract.json). Its status explicitly
remains provisional. The first local trial is retained under the ignored
`evidence/phase-2-study/`; the root study is the review artifact.

From the worktree root, rebuild into a **new directory** (the script refuses
existing study/contract/report files):

```sh
/Applications/Blender.app/Contents/MacOS/blender --background --factory-startup --python-exit-code 1 --python assets/seated-room-blockout/build_study.py -- --asset-root /Users/hamster1/projects/ojatea3d --output-dir assets/seated-room-blockout/evidence/my-phase-2-build
```

Use your own Blender executable and pinned furnishing checkout. The resolver
is an explicit argument at build time. Saved library paths are relative to the
study file; keep the source checkout at that relative location when reopening.
To use another directory structure, rebuild with that asset root and reopen the
new output. No original assets are copied or saved.

Reopen the published study in a **fresh process**, compare actual dependency-graph
instance bounds, matrices, anchors, local room geometry and cameras to the
contract, and optionally produce the three inspection renders:

```sh
/Applications/Blender.app/Contents/MacOS/blender --background assets/seated-room-blockout/seated-room-study.blend --python-exit-code 1 --python assets/seated-room-blockout/verify_study.py -- --asset-root /Users/hamster1/projects/ojatea3d --output-dir assets/seated-room-blockout/evidence/my-phase-2-verification --render
```

The verifier never saves the opened file. It checks source hashes again and
requires the saved links to resolve to the requested asset root. Numerical
agreement is within 0.000001 for spatial/matrix values and 0.00001 degrees for
vertical FOV, accommodating Blender's stored lens precision. Recorded evidence:
[reopen report](evidence/phase-2-reopen/reopen-report.json),
[seated inspection](evidence/phase-2-reopen/inspection-seated.png),
[top inspection](evidence/phase-2-reopen/inspection-top.png), and
[room inspection](evidence/phase-2-reopen/inspection-room.png).
These 1200×750 inspections are separate from the Phase 3 native-size profiles.

The static validator uses conservative evaluated XY bounds, rectangular
reservations and a 2 mm maximum resting-base error. All polygons and anchor
positions in the layout contract are world-space metres. Full caddy and kyūsu
lid bounds are measured from their source lid subtrees. Blue outlines in the
top inspection show the two lid reservations, green the scoop home and red the
drainage channel. Guides remain separate and hidden from normal renders.
Lid margins are 4 mm; scoop-home margin is 2 mm; channel exclusion expands by
5 mm. These are study assumptions. Scoop-travel and vessel-movement envelopes
are labelled unvalidated candidates and are excluded from contact claims.

For Phase 2 manual verification, open the root `.blend` without saving changes:

1. Confirm Metric units and scale 1. Inspect the six collections; expand the
   linked instances and confirm that shell/scoop meshes are independently editable.
2. Compare the table top (0.720 m) and service plane (0.756 m) with the contract;
   inspect vessel bases for floating/sinking and unchanged source scale.
3. Compare the seated and room inspections: kettle left/rear, kyūsu central,
   cup right, caddy available near centre-left; warm wall/paper, dark timber and
   a large diffuse window on the viewer's left/front. Confirm no framing member
   blocks a required tea-ware silhouette.
4. Compare the top inspection with Reservation guides: independent blue lid
   rests, green scoop home and the red channel are separate from vessel bounds.
   Check scoop base/grip/bowl/deposit anchors. Its 24 mm bowl width is below both
   measured opening diameters (82 mm caddy, 72 mm kyūsu).
5. Inspect the reopen report: passed static layout and save/reopen agreement,
   seven objects, 22 unchanged pinned files and no missing resources. Report
   any physical/static issue. Reach ergonomics, motion, final lighting and
   responsive framing are still pending downstream work.

## Coordinate boundary and next work

Source studies use metres and +Z up; table surface is 0.720 m and service surface
is 0.756 m above the floor. The app uses procedural +Y-up coordinates with tray
surface Y=-0.561. The basis mapping `(x,y,z) → (x,z,-y)` establishes axes only;
there is no calibrated scale/origin or valid runtime pose conversion.

The contract now records all seven authored objects, explicit world matrices,
evaluated bounds, anchors, support, room/window geometry, scoop sizing and
reservations. Both physical perspective cameras remain provisional; Phase 3
adds projection/overlay checks, exact-size previews and reproducible handoff
evidence. Static support is not motion clearance. Production
GLBs, application changes, final plants and calibrated animation remain outside
this study.

The [track design](../../.cooper/active/seated-room-blockout/design.md) defines
handoff artifacts. Pose work follows the layout contract; lighting review follows
stabilized layout and pose evidence. No downstream-ready handoff is claimed yet.

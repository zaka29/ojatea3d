# Layout revision 2 review handoff

Status: reproducible review candidate. User verification and explicit layout
stabilization are pending. Phase 2 approval is retained separately; it does not
approve these responsive cameras. No downstream consumption is claimed.

## Artifacts and identity

Use this directory, not the preserved Phase 2 files at the study root:

- [Editable study](seated-room-study.blend)
- [Authoritative contract](layout-contract.json)
- [Pinned input manifest](input-manifest.json)
- [Validation summary](validation-report.json)
- [Desktop 1440×900](previews/desktop-1440x900.png) and [clean desktop](previews/desktop-1440x900-clean.png)
- [Portrait 390×844](previews/portrait-390x844.png) and [clean portrait](previews/portrait-390x844-clean.png)
- [Paired sheet at native panel sizes](previews/composition-contact-sheet.png)
- [Fresh saved-scene/rebuild verification](../../evidence/phase-3-verification/responsive-report.json)
- [Independent rebuild reopen](../../evidence/phase-3-fresh-reopen/reopen-report.json)
- [Execution and coverage evidence](../../evidence/phase-3.md)

| Identity | SHA-256 |
| --- | --- |
| Contract bytes | `a7fb123357f6eae12a95d7ed2101015c9f19c0f434b57dd04bfe8c97d3165400` |
| Editable study | `6f93779c5cbfd3f5ab9f3e0a389b5c37d50bf4ec388a7116a478a3da2611c94e` |
| Input manifest | `bba759ded0b9f7b69dcc7fb0a373c2527e10c9a98cf1ccecd56b99ac6fc67288` |
| Canonical physical contract | `42d8d0cd49091eba4ad5e020c0c6c8f6282eb6f1a617f8be673125adc4b2ed52` |

The contract records preview byte digests and authoring source hashes. The
physical digest covers schema/revision, coordinates, objects, profiles, room,
reservations, support regions, scoop sizing and overlays. It excludes render
pixel evidence. The independent rebuild has identical physical data; rendered
PNG bytes are not required to be identical across runs or machines.

## Physical and camera decisions

Both profiles use one shared metre-scale layout with no instance overrides or
rescaling. Every Phase 2 furnishing/scoop object, matrix, bounds and anchor was
compared unchanged. The table/service heights remain 0.720/0.756 m. The local
room shell extends to fill the wider cameras: rear/floor width 6 m, upper wall
and posts 3.4 m, floor front Y=-4 m. The window and focal framing stay fixed.

| Profile | Eye height | Distance along negative Y | Vertical FOV | Lens with vertical 24 mm sensor |
| --- | --- | --- | --- | --- |
| Desktop | 1.23 m | 2.475 m | approximately 43° | 30.4638 mm |
| Portrait | 1.23 m | 4.750 m | approximately 48° | 26.9524 mm |

The physical target is (0,0,0.48). Camera local -Z is forward and +Y up; matrix
and quaternion storage follow the original contract. The chosen seated eye
height is an authoring assumption, not calibrated anthropometry. App camera
intent informs FOV and responsive distance, while runtime scale/origin remains
uncalibrated. Both profiles use square pixels, near/far 0.01/30 m and a declared
16 px minimum framing margin. The tightest measured object is the portrait
table at about 20.8 px. Conservative projected bounds for all seven objects
remain within frame and clear of every UI reservation.

Holding the full table in portrait makes the tea ware small: cup approximately
16×13 px, scoop approximately 24×3 px. The scoop is visible as a pale blockout;
its bowl shape is difficult to judge at that size. Native-size recognizability,
seated feel and whether this tradeoff is acceptable must be judged in the user
review. Full-table framing has not been silently replaced by a table crop.

Annotations show entry and active UI reservations together for review, with
their state applicability explicitly labelled. They are static study graphics,
not implemented application UI. The source bitmap glyphs are 14 px high;
runtime system-font fallback, final typography, focus and contrast acceptance
remain downstream. Cyan marks independent lid rests, green scoop home, red
drainage and purple the upper plane of the unvalidated travel candidate.
Window-light direction derives from the recorded provisional key light.

## Rebuild and verify

From the worktree root, choose fresh output directories:

```sh
/Applications/Blender.app/Contents/MacOS/blender --background --factory-startup --python-exit-code 1 --python assets/seated-room-blockout/build_responsive.py -- --asset-root /Users/hamster1/projects/ojatea3d --output-dir assets/seated-room-blockout/evidence/my-phase-3-build
/Applications/Blender.app/Contents/MacOS/blender --background assets/seated-room-blockout/revisions/layout-2-review/seated-room-study.blend --python-exit-code 1 --python assets/seated-room-blockout/verify_responsive.py -- --asset-root /Users/hamster1/projects/ojatea3d --output-dir assets/seated-room-blockout/evidence/my-phase-3-verification --compare-build assets/seated-room-blockout/evidence/my-phase-3-build
```

Use your own pinned furnishing checkout via `--asset-root`; it must retain source
commit `bd66a700f2cfa20dc25d859081aeae13276a4974` and all recorded file hashes.
Saved linked library paths are relative; retain that topology when reopening,
or rebuild with the new root/directory structure. Rebuilds reject existing
output directories. Original sources and the live Blender UI are never saved.
The rebuild's `foundation/` contains a freshly authored static scene; the final
revision study and contract are one directory above it.

Automated validation checks support/reservations, independent evaluated saved
instance bounds, local architecture, semantic anchors, linked resources,
camera/render metadata, dimensions and all preview digests. Blender's own
projection API was compared against 112 projected bounds corners, with maximum
error 0.000369 px under a 0.002 px tolerance. Spatial/matrix tolerance remains
0.000001, FOV tolerance 0.00001 degrees. All 22 pinned source files are unchanged.

## Manual verification and downstream revision rules

1. Open each annotated and clean preview at its actual pixel dimensions.
   Confirm table, tray, kettle, caddy, kyūsu, cup and scoop are visible and
   recognizable, without essential silhouette occlusion; judge the small
   portrait cup/scoop explicitly.
2. Check seated feel, left/front window light direction and room framing.
   Compare the full-size images with the paired sheet, whose panels are not
   resampled. Confirm UI reservations avoid required silhouettes in both views.
3. Open the study without saving changes. Confirm both recorded cameras,
   unchanged linked asset scale/arrangement, independent editable room/scoop,
   separate lid rests, scoop home and drainage exclusion. Travel and vessel
   movement envelopes remain candidates, not validated motion paths.
4. Check the verification reports and identity digests above. State whether
   this exact revision can be stabilized for pose work, or describe changes.

After explicit stabilization, `ritual-pose-clearance` must record **revision 2
and the exact contract SHA-256** before using the bundle. It owns six-state
paired sheets, scoop/cancellation paths, lid handling, bail/handle sweeps,
pour/held-cup visibility and reduced-motion comparisons. Any camera, layout or
shell change requires a new monotonic revision and invalidates affected pose
evidence; revalidate both profiles. No silent camera edits are permitted.

`room-lighting-review` remains dependent on the stabilized layout **and** pose
evidence. Current Cycles/HDR/light settings are provisional. No final material,
UI/focus contrast, runtime calibration, reach or continuous-motion clearance
is accepted here. No production GLB was made; export checks are not applicable.

# Seated room study design

Status: proposed implementation contract; artifacts named below do not yet exist.

## Inputs and preservation

Read the furnishing references described in [proposal.md](proposal.md) from `feat/room-furnishing-studies`. At execution, record branch, full commit, file SHA-256 values and Blender version in an input manifest. Resolve linked source collections through an explicit read-only asset-root argument; do not depend on an undocumented absolute path. Do not merge/cherry-pick the asset branch. Do not overwrite sources or copy source binaries as a substitute for documenting dependencies.

Use linked instances of the existing table, tray, kettle, teabox, kyūsu and cup collections named in `assets/room-setting/assemble_setting.py`. Keep their source geometry, material assignments, local part transforms and metre scale. Permit recorded instance translation/rotation to improve composition; prohibit nonuniform scaling and resizing to fit portrait. Capture source bounds and semantic anchor names, including separate lid nodes, without assuming all assets use the same naming scheme. Missing collections, files or anchors fail preflight with an actionable error.

## Coordinate contract

Phase 3 visual review correction: the user found the full-table view too far
from the service. Frame the tea service from a closer seated camera. The table
is supporting context: its outer edges/legs may crop, while the full tray and
all tea ware retain positive margins and clear UI reservations. Record the
exception explicitly; never apply it to vessels, tray or scoop. Preserve the
original revision 2 candidate for comparison and issue a new layout revision.

The study is right-handed, metres, Blender +Z up. Origin is the floor beneath the table centre. +X is seated viewer right, +Y is away from the seated viewer toward the rear of the table, and +Z is up. The viewer starts on negative Y looking toward the tabletop. Record any source orientation corrections as instance matrices; do not silently rotate source meshes.

The table surface is Z=0.720 m and the tray service surface is Z=0.756 m. Initial tray translation is (0, -0.025, 0.720). Use evaluated contact bounds/anchors and a 0.002 m maximum resting-base error. Treat source floating point precision as equivalent to these nominal heights, not grounds for rescaling. Channel geometry and keep-out polygons must be extracted/documented before assigning new contact footprints.

Reference world positions, as starting values only: kettle (-0.245, 0.055, 0.756), teabox (-0.030, 0.105, 0.756), kyūsu (0.120, 0.040, 0.756), cup (0.310, 0.085, 0.756). Source suggested lid-rest centres (-0.110, -0.025) and (0.320, -0.025) are labelled tray-local XY in metadata. Resolve that local frame against the source transform before use; serialize both frame and full world transforms. Never treat them as approved rest poses.

Keep table/tray and required objects at the same physical scale in both profiles. Start with one shared world layout; prefer camera distance/aim adjustments for portrait. If portrait still needs changed instance placements, serialize a named profile override with a reason, preserve handed arrangement and scale, and require the pose consumer to validate both layouts independently.

Application baseline: `src/App.tsx` CameraRig initializes at (0, 1.45, 3.8), looking at (0, -0.1, -1.3), then adapts with vertical FOV 43° desktop/48° portrait and aspect threshold 0.9. Its settled orientation differs between entry and entered states. Capture both initialization and settled framing as reference, rather than copying only the initialization look-at. `src/sceneLayout.ts` has procedural tray surface Y=-0.561, not the physical service height.

Use the app's seated perspective and framing intent as the starting point, then solve a physical eye position, orientation and lens against this study's dimensions. Record the chosen eye height and rationale. The axis-only mapping Blender (x,y,z) → Y-up (x,z,-y) is a basis reference, not a physical-to-runtime transform: procedural unit scale, origin and animation anchors remain uncalibrated. Set `runtimeCalibration` to `not-calibrated` and provide no invented runtime pose endpoints.

## Authoring architecture

Proposed output directory: `assets/seated-room-blockout/` in this worktree only.

| Artifact | Purpose |
| --- | --- |
| `README.md` | Exact prerequisites, input resolution, rebuild/render/validate commands and limits |
| `input-manifest.json` | Pinned reference commits, hashes, paths, collection names and missing-resource status |
| `build_study.py` | Isolated-background construction; rejects live UI and accidental source/output overwrite |
| `validate_study.py` | Contract, support, footprint, projection, resource and preview checks |
| `tests/` | Focused tests and fixtures for executable contract/validation behavior |
| `seated-room-study.blend` | Editable linked furnishings, room shell, scoop, reservations and cameras |
| `layout-contract.json` | Authoritative versioned layout/camera handoff |
| `previews/desktop-1440x900.png` | Native desktop static seated composition |
| `previews/portrait-390x844.png` | Native portrait static seated composition |
| `previews/composition-contact-sheet.png` | Paired annotated views; full-size PNGs remain authoritative |
| `validation-report.json` | Actual automated results, tool versions, failures and coverage measurement/gaps |
| `handoff.md` | Contract digest, evidence inventory, unresolved risks and downstream revision rules |

Use separate collections for linked furnishings, editable shell, scoop blockout, reservation guides, cameras and provisional lights. Provide warm plaster/paper surfaces, dark timber framing and one diffuse window located upper-left/front relative to each seated camera. Record shell/window bounds. Keep framing outside focal silhouettes and reserved envelopes. Use gentle fill and contact shadows; record any bundled HDR as provisional. Keep decoration absent or a labelled reservation only.

The scoop is a dimensioned, pale bamboo-like shallow bowl/handle blockout with base, grip and bowl/deposit reference points. Size it against measured caddy opening and kyūsu receiving opening; do not invent a finished scoop or moving leaf effect. Two independent lid-rest footprints include full lid bounds, contact normals and positive declared clearance margins. Reserve a scoop home area and candidate travel corridor away from the drainage channel, with margin values recorded as study assumptions for downstream validation.

## Layout metadata schema

Use schema version 1 plus a separate monotonic `layoutRevision`. JSON must contain finite numeric values, explicit units/frames and these fields:

- `inputs`: manifest digest, source commit/hash per input, Blender/tool versions and resolver instructions.
- `coordinates`: handedness, axes, origin, nominal surface heights, tolerance and `runtimeCalibration`.
- `objects`: stable semantic IDs `table`, `tray`, `kettle`, `caddy`, `kyusu`, `cup`, `scoop`; source collection/node mapping, parent frame, world 4×4 matrix (row-major storage, column-vector multiplication), evaluated world bounds, support/contact plane, and local semantic anchors where available. Use `caddy` as the handoff ID and map it explicitly to source `teabox`.
- `room`: shell/window transforms and bounds, material-family names and provisional key-light direction.
- `reservations`: world-space polygons/volumes for scoop home/travel candidate, separate caddy/kyūsu lid rests, drainage keep-out and tentative vessel movement space. Identify candidate envelopes as unvalidated; no continuous-motion proof is implied.
- `profiles`: `desktop` 1440×900 and `portrait` 390×844, square pixels, perspective camera world matrix and quaternion (x,y,z,w), vertical FOV degrees, near/far metres, target, eye height, profile overrides, and render/color-management settings including exposure, engine, samples and HDR reference. Camera local -Z points forward, +Y up. Matrices are authoritative; redundant fields must agree within declared tolerance.
- `overlays`: normalized top-left-origin rectangles [x,y,width,height] for entry copy, lower guidance/progress and controls per profile; representative copy, font/fallback, sizes and focus sample description. Pixel rectangles are derived using native preview dimensions. Record per-state applicability instead of assuming entry and active panels coexist.
- `visibility`: projected bounds and measured in-frame margins for required objects per profile, with manual occlusion observations. Declare a positive pixel margin before checking; reject clipped objects and required silhouettes hidden by overlays.
- `evidence`: preview paths/dimensions/digests, verification report and known limits; no fabricated approval fields.

Store all camera and profile data needed to rerender without manual viewport adjustment. Render overlay annotations from the same metadata used by validation. Show entry-copy reservation, lower guidance/progress and controls, light direction, lid rests and tentative envelopes. Start guidance at 14–16 px and secondary labels at 12 px, but leave final typography/contrast acceptance to the downstream review. Reservation overlays are static study graphics, not new app UI.

## Verification and exchange

Review remediation records render-relevant visibility, provisional lights,
world nodes/HDR and local materials in a separate verification-state manifest
bound to the study and contract hashes. Creating this record does not change
the accepted physical layout, camera or scene bytes. Verification requires the
record and rejects actual-state drift; fresh builds generate their own record.
Redundant target, sensor fit/height, lens and matrix data must agree.

Automated checks cover schema/finite transforms, unit scale, surface heights, required IDs, support tolerance, source integrity, independent nonoverlapping contact footprints, channel exclusion, camera projection and clipping, overlay intersections, missing linked resources, exact preview sizes and metadata round-trip agreement. Negative fixtures must reject an absent cup, bad service height, intersecting lid rests, clipped portrait object, invalid frame, missing source and overlay collision. Bounds checks are conservative; visually inspect both native previews for occlusion, recognizability, seated feel and window/UI placement.

Save/reopen the `.blend` in a fresh background process using the documented resolver and compare evaluated transforms, camera matrices, resources and preview settings to the contract. Repeat the rebuild from pinned inputs into a fresh output directory. Compare contract values with documented numeric tolerances; do not require bit-identical render pixels across machines. No GLB is needed. Record export checks as not applicable to this study; any later review-only interchange export must exclude cameras/lights/guides, preserve independent roots/units/anchors and pass a fresh-import bounds/resource check. Production exports remain excluded.

Handoff to `ritual-pose-clearance`: the editable study, input manifest, versioned contract, both native previews, validation report and handoff digest. The consumer records the exact revision/digest before authoring poses; it owns six-state paired sheets, scoop/cancellation paths, lid handling, kettle bail/kyūsu handle sweeps, pour and held-cup visibility, and reduced-motion comparison. Layout revisions invalidate affected pose evidence. No camera edits may silently bypass this contract.

Handoff to `room-lighting-review`: this same revision plus the downstream pose evidence and unresolved clearance findings. It starts only after layout and pose stabilization, then judges material readability, tray sheen, light direction and UI/focus contrast. A reviewer must explicitly record stabilization; no review/approval is inferred from file existence. This track claims neither runtime clearance nor finished lighting.

## Tooling limits

Baseline has Vitest/Playwright/build commands but no coverage instrumentation/enforcement, Python test configuration or Python lint tooling. Plan minimal standard-library unit tests and measured Python coverage for new authoring/validation logic; update the stack definition before adopting new tooling. Record failing-test evidence then passing/refactored results and target >80% measured executable coverage. Report Blender-dependent integration paths separately; visual checks do not count as code coverage. If tooling or Blender is unavailable, record the precise blocker and keep completion pending rather than claiming the target.

# Layout revision 3: closer seated framing

Current static-study baseline responding to: “seated feel is a bit too far from
the table”. The user retained revision 3 with “ok lets keep this for now”, then
authorized continuation with “you can continue”. The exact baseline is frozen
for pose validation; this is provisional study acceptance, not final product or
lighting approval. See [the acceptance record](handoff-acceptance.json).
The physical layout, source scale, furnishing/scoop geometry and reservations
are unchanged. Only the cameras and declared table framing policy changed from
revision 2. The approved Phase 2 artifacts are also preserved.

The [original review report](../../../../.cooper/active/seated-room-blockout/review.md)
requested render visibility, saved lighting-state and redundant camera metadata
validation fixes. Those fixes and a hash-bound [render-state sidecar](render-state.json)
are now implemented; [publication checks](../../evidence/review-fixes/publication.md)
pass. Subsequent review remains pending. The accepted scene/contract bytes remain
unchanged.

## Review images

- [Desktop 1440×900, clean](previews/desktop-1440x900-clean.png) and [annotated](previews/desktop-1440x900.png)
- [Portrait 390×844, clean](previews/portrait-390x844-clean.png) and [annotated](previews/portrait-390x844.png)
- [Paired sheet with native-size panels](previews/composition-contact-sheet.png)
- [Previous revision 2 sheet](../layout-2-review/previews/composition-contact-sheet.png)

The desktop camera moved from 2.475 m to 1.600 m along negative Y; portrait from
4.750 m to 2.475 m. Eye height remains 1.23 m; the aim point moves from Z=0.48 m
to service height Z=0.79 m. FOV remains approximately 43° desktop and 48° portrait.
Vessels occupy substantially more of the image, without moving or rescaling them.

Portrait cup bounds grow from approximately 16×13 px to 32×26 px; scoop from
24×3 px to 47×6 px. Desktop cup is about 62×51 px; scoop about 88×14 px. The
tray, all vessels and scoop retain at least 16 px margins and avoid UI
reservations. The closest non-table margin is about 20.3 px in portrait.

The table remains visible as supporting context, with outer edges and legs
allowed to crop. This exception is explicit in each profile's `framingPolicy`
and in its visibility record; its raw bounds margin may therefore be negative.
The validator still rejects an invisible table, undeclared crop policy, clipped
tray/tea ware, and UI collisions with tray/tea ware. UI rectangles may cover
background table context. The active Spec Delta was clarified before code to
make this composition tradeoff reviewable.

## Exact identity and evidence

- [Editable linked study](seated-room-study.blend)
- [Authoritative contract](layout-contract.json)
- [Input manifest](input-manifest.json)
- [Validation summary](validation-report.json)
- [Saved-scene and independent-rebuild verification](../../evidence/phase-3-revision-3-verification/responsive-report.json)
- [Execution and measured coverage](../../evidence/phase-3.md)

| Identity | SHA-256 |
| --- | --- |
| Contract bytes | `728117fb76b1d63a2383472a4624dcd13518f17c0a71fce535a73e2616dd336a` |
| Editable study | `1926f40c579fa9374454fb362063ccb05531e642bc84c536ef9761aecc66fbc4` |
| Physical digest | `7c2f44a2343b1a639131554d63884c09265ef427aa721d7e6ddf1f037de57af4` |

The contract stores native preview byte digests, input hashes, actual camera
matrices/quaternions, render settings and state-specific overlay rectangles.
The physical digest excludes render pixel evidence. Rebuild comparison does
not require bit-identical render bytes. Runtime remains uncalibrated.

## Reproduce

From the worktree root, use fresh output directories:

```sh
/Applications/Blender.app/Contents/MacOS/blender --background --factory-startup --python-exit-code 1 --python assets/seated-room-blockout/build_responsive.py -- --asset-root /Users/hamster1/projects/ojatea3d --output-dir assets/seated-room-blockout/evidence/my-revision-3-build
/Applications/Blender.app/Contents/MacOS/blender --background assets/seated-room-blockout/revisions/layout-3-review/seated-room-study.blend --python-exit-code 1 --python assets/seated-room-blockout/verify_responsive.py -- --asset-root /Users/hamster1/projects/ojatea3d --output-dir assets/seated-room-blockout/evidence/my-revision-3-verification --compare-build assets/seated-room-blockout/evidence/my-revision-3-build
```

Use the pinned furnishing checkout through `--asset-root`; preserve the linked
relative path topology on reopen or rebuild in the intended topology. No source
binaries are copied or saved. Both geometry/resource and camera/PNG checks run
in isolated background Blender. No production GLB is exported.

## Manual review and downstream gate

Compare the new clean images with revision 2 at native size. Judge the closer
seated feel, service prominence, essential silhouettes and acceptable table crop.
Check the annotated images for UI clearance, independent lid rests, scoop home,
channel and candidate movement space. Open the saved study without changes and
confirm physical scale and cameras match the contract. The window stays
physically left/front; it is outside the narrow portrait crop. Lighting and
state overlays remain provisional static study graphics.

**Revision 3 and the exact contract digest above** are the current baseline for
pose validation. The pose consumer must record this revision/digest before
authoring; actual downstream consumption is not yet recorded. Any later
camera/layout change requires a new revision and revalidation of both views and
affected pose evidence. Lighting review still depends on this layout baseline
plus pose evidence. The immutable authored contract and original verification
reports keep their generation-time pending fields; the acceptance record
documents the subsequent user response without changing reviewed digests.
No reach/motion, runtime, final material/light or UI contrast acceptance is claimed.

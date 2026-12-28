# Phase 3 execution evidence

Phase 3 continues in the original session at the user's explicit request. The
separate session was inspected and found interrupted/not loaded, without
production changes. Existing staged plan start markers were preserved and
committed in `8a8bccc`. Approved Phase 2 checkpoint `dafb4e6` and all root study
artifacts remain unchanged. No asset branch was merged and no app code changed.

## TDD and measurements

New responsive tests first failed against no-op boundaries: seven failure
subcases and three expected missing-behavior errors, covering clipped cup and
kettle, depth clipping, bad camera data, serialization, overlay generation and
PNG checking. The initial raster tests produced two failures and one error
before PNG/filter/annotation implementation. The metadata annotation test also
failed before implementation. A new physical-digest test then failed before
implementing rebuild identity independent of pixel evidence. Negative checks
are retained for object/overlay collision, missing profiles, nonfinite data,
FOV/quaternion/eye mismatch, wrong PNG dimensions/checksums and transform drift.

The completed suite has **42 passing tests, zero failures**. A test verifies
that native sheet panels preserve source pixels without resampling. PNG RGB and
RGBA filters are checked with hand-calculated, nonblack scanlines. Tests use
only standard-library tooling and synthetic/recorded data; no dependency was
installed. Commands from the study directory:

```sh
python3 -m unittest discover -s tests -v
python3 -m trace --count --summary --missing --coverdir evidence/coverage --ignore-dir /Library/Frameworks/Python.framework/Versions/3.10/lib/python3.10 --module unittest discover -s tests
```

| Production module | Counted statement lines | Measured coverage |
| --- | --- | --- |
| annotate.py | 55 | 100% |
| raster.py | 118 | 98% |
| responsive.py | 113 | 99% |
| study_contract.py | 114 | 100% |
| preflight.py | 77 | 84% |
| validate_study.py | 126 | 100% |

Every measured production module exceeds 80%. These are statement-line
measurements, not branch coverage. Blender adapter paths in `inspect_sources.py`,
`build_study.py`, `verify_study.py`, `build_responsive.py` and
`verify_responsive.py` remain uninstrumented. No whole-authoring-program coverage
claim is made. Python lint tooling remains unconfigured.

## Authored output and visual iteration

The first local responsive render is preserved in ignored `revisions/layout-2/`.
It exposed the provisional shell edges around the wider camera framing. The
published review candidate is [layout-2-review](../revisions/layout-2-review/handoff.md),
with extended local architecture to fill both frames; furnishings and scoop are
unchanged. Both profiles use 1.23 m eye height and shared physical layout,
without profile placement overrides. Desktop distance is 2.475 m, portrait
4.750 m; app-inspired FOVs remain approximately 43°/48°.

Agent inspection reviewed native annotated desktop/portrait previews and the
paired sheet. Observed all seven objects, clear focal silhouettes and UI
reservations, separate lid-rest guides and a supported pale scoop. The portrait
cup is approximately 16×13 px and scoop 24×3 px: bowl details are weak at native
size, and this tradeoff is explicitly reserved for user recognizability review.
The visible window remains at the desktop left edge; in portrait it is outside
the narrow crop, still left/front in physical space. Its light direction is
annotated from metadata. Final window/composition acceptance is pending.

## Fresh build, independent projection and saved geometry

Blender 5.2.3 LTS produced a complete separate rebuild under ignored
`evidence/phase-3-fresh-build/`. The saved review candidate was reopened in a
fresh background process, verified against actual evaluated dependency-graph
instances, resource paths, cameras and editable shell geometry, and compared to
the new build. The independent rebuild was also reopened separately. Both
saved-scene validations passed, with seven objects and no missing resources.
All 22 pinned files were unchanged before/after; Phase 2 byte digests match the
approved evidence. No live UI/source file was saved.

Reports: [review/rebuild verification](phase-3-verification/responsive-report.json),
[review geometry](phase-3-verification/geometry/reopen-report.json),
[rebuilt geometry](phase-3-fresh-reopen/reopen-report.json).
Blender's native world-to-camera API agrees with the pure projection for all
112 corners within 0.000369 px (tolerance 0.002 px). Saved Cycles settings,
pixel aspect, default camera, native PNG sizes and digests passed. Physical
matrices, room, profiles, reservations, UI overlays and source metadata compare
within declared tolerances; the canonical physical digest is identical:
`42d8d0cd49091eba4ad5e020c0c6c8f6282eb6f1a617f8be673125adc4b2ed52`.
Pixel byte identity was deliberately not required. Source/contract/artifact
digests and exact reproduction commands are in the handoff.

Origin/main was fetched before the phase and again before review preparation;
no incoming workflow/spec/skill drift was found. User manual verification,
explicit stabilization, the Phase 3 checkpoint and downstream consumption are
pending. No pose/motion, reach, runtime, final UI or lighting approval is inferred.
No GLB export is applicable to this study.

## Revision 3: closer seated framing after manual feedback

The user reported: “seated feel is a bit too far from the table”. Revision 2
was not approved or checkpointed. Before code changes, commit `0c08302` recorded
the feedback and clarified the active Spec Delta/design: table edges and legs
may crop as supporting context, while the entire tray, vessels and scoop retain
their positive margins and UI clearance. Source geometry/scale/layout remains
unchanged. Revision 2 files and approved Phase 2 artifacts are preserved.

Two new regression tests failed before the camera/policy implementation: the
old desktop distance exceeded the closer framing target, and missing explicit
table-crop policy was not rejected. The new checks require a nearer service
view, reject table completely out of view or undeclared policy, and preserve
clipping failures for tray, scoop and cup. All **44 tests pass** after the change.
Measured statement-line coverage: responsive 99% of 124 lines, annotate 100%/55,
raster 98%/118, contract 100%/114, preflight 84%/77, validation 100%/126. Blender
API coverage remains unmeasured. No new dependencies.

Desktop camera distance is now 1.600 m (previously 2.475 m); portrait 2.475 m
(previously 4.750 m). Eye height stays 1.23 m; target Z changes from 0.48 m to
0.79 m. The complete shared tray/tea layout is unchanged. Portrait cup bounds
are now approximately 32×26 px and scoop 47×6 px, versus 16×13 and 24×3 px.
The minimum full-object margin is about 20.3 px. The table's context crop is
explicit in profile and visibility records and is excluded from the full-object
UI/margin predicate; it must still occupy at least 5% of the frame's bounding
area. The exception never applies to tray, vessels or scoop.

Agent inspected the new clean desktop and portrait images: service is larger,
table legs/edges crop, and the scoop remains supported on the tray. Native
annotations and paired sheet were generated from the same metadata. Current
review bundle and identity: [revision 3 handoff](../revisions/layout-3-review/handoff.md).
User seated-feel approval remains pending; no approval from revision 2 carries
over. The latest review must use revision 3 and its new contract digest.

Revision 3 saved-scene verification and a separate fresh-build reopen both
passed in Blender 5.2.3 LTS. All seven objects/resources resolved and all 22
pinned source files remained unchanged. The independent build has identical
physical digest `7c2f44a2343b1a639131554d63884c09265ef427aa721d7e6ddf1f037de57af4`.
Blender projection and the pure validator agree for 112 corners within
0.000136 px (tolerance 0.002 px). Native preview dimensions/digests and saved
camera/render settings passed. Reports:
[review/rebuild](phase-3-revision-3-verification/responsive-report.json) and
[fresh-build reopen](phase-3-revision-3-fresh-reopen/reopen-report.json).
Agent inspected both clean previews and the native paired annotated sheet.
Python compilation, JSON parsing, 32 study-document links and `git diff --check`
passed before the interruption. No code changed during resume; no repeated
Blender run or test rerun is claimed. Phase 2 byte digests are unchanged.

## Phase 3 acceptance and continuation

After the closer revision 3 previews and exact handoff identity were presented,
the user responded “ok lets keep this for now”, then “you can continue”. These
responses retain the current closer composition for the static study and
authorize continuation. The exact revision/digest is frozen as the input
baseline for downstream pose validation; final product and lighting acceptance
are not inferred. The [acceptance record](../revisions/layout-3-review/handoff-acceptance.json)
records the actual wording and scope. It supersedes generation-time pending
fields in the immutable contract/reopen snapshots without altering their digests.

At Phase 3 close, origin/main was fetched again and no incoming workflow/spec/
skill drift was found. Reviewed study, contract and canonical physical digests,
all native preview sizes/digests and 22 pinned source inputs were checked again
against recorded evidence. Existing independent Blender rebuild/reopen results
are retained; no new Blender run is claimed for this documentation checkpoint.
The handoff is available through the repository bundle. The pose consumer must
record revision 3 and its exact contract digest before work; actual consumption
has not yet been recorded. Lighting review remains dependent on pose evidence.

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

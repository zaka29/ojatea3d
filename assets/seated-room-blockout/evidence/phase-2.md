# Phase 2 execution evidence

Phase 1 checkpoint `06e96a3` and plan HEAD `f7bd945` were preserved. Remote
branch and notes were published and verified before Phase 2 started in
`2126444`. Remote notes existed, were fetched into `refs/notes/cooper-remote`
and merged before the non-force notes push. Phase 1 approval was retained;
no Phase 2 user approval or checkpoint is recorded.

## Red, Green and Refactor

Added six focused static-layout tests. After the initial missing-module failure,
a no-op layout-validator boundary produced **23 expected failing subcases**:
floating/sunken bases, source scaling, missing semantics/bounds, contact in the
channel, outside-support contact, overlapping/undersized lid rests, missing or
invalid reservations, normals, heights and margins. Implemented validation;
all 26 then-existing regression tests passed.

Added geometry-dimension, vessel-overlap and scoop-home containment tests:
**three expected failures** before implementing those checks; 27 tests passed.
Added saved-scene drift checks: **nine expected failures** before implementation
for unit scale, resources, collection editability, missing object, matrix,
bounds, anchor and camera changes. Refactored rectangle/frame comparisons and
recursive numeric agreement; all **29 tests passed**.

Commands from `assets/seated-room-blockout`:

```sh
python3 -m unittest discover -s tests -v
python3 -m trace --count --summary --missing --coverdir evidence/coverage --ignore-dir /Library/Frameworks/Python.framework/Versions/3.10/lib/python3.10 --module unittest discover -s tests
```

Measured statement-line coverage: `study_contract.py` 100% of 114 counted
lines; `preflight.py` 84% of 77; `validate_study.py` 100% of 126. Blender API
adapters remain uninstrumented. No branch-coverage or whole-authoring-program
coverage claim is made. Python lint tooling is not configured.

## Authored scene and source preservation

Blender 5.2.3 LTS built a new linked study from the pinned source checkout at
`bd66a700f2cfa20dc25d859081aeae13276a4974`. The first sandbox invocation crashed
in `Arch_ValidateAssumptions` during Blender startup. The approved background
invocation succeeded. No live Blender session was touched. The initial trial
is preserved locally under the ignored `phase-2-study/`; root artifacts are the
review version.

The source files remain linked; before/after checks passed for all 22 pinned
inputs. No binaries were copied from the source checkout and no asset branch
was merged. Table top remains 0.720 m; service surface remains 0.756 m. Vessel
instances have rigid transforms with unit scale. Static support tolerance is
2 mm. Room floor mesh ends 2 mm below nominal floor zero for shadow separation;
the source table base stays at nominal zero.

Independent local shell, scoop, guides, cameras and lights collections accompany
the furnishing collection. Room bounds/window nodes and provisional HDR,
key/fill, Cycles samples, exposure and AgX settings are in the contract. The
window is on the left/front side; dark framing stays outside the focal tea-ware
silhouettes. No decoration or production GLB was added.

The pale trough scoop is 120×24×12 mm, with named base/grip/bowl/deposit anchors.
Its 24 mm bowl fits below the source opening diameters: 82 mm caddy and 72 mm
kyūsu. This is a dimensioned placeholder, not a leaf/motion implementation.
Measured lid XY sizes: caddy approximately 90×90 mm, kyūsu approximately
70.887×70.887 mm. Each reservation includes the full lid and a 4 mm margin.

Drainage keep-out derives from tray channel anchor Y=-0.102 plus instance
Y=-0.025, and the source's 735×10 mm channel cutter. The read-only source
`assets/table-tray/build_table_tray.py` was confirmed unchanged against the
pinned source commit; SHA-256:
`f546a2bfd376c74ac72220f0db0544d140dae1c0dda8bcf7f07aa28ed6828659`.
The validator expands the channel by 5 mm. Lid footprints and scoop home are
separate, inside the support region and clear of occupied vessel bounds.

## Fresh reopen and inspection

The final root study was reopened in a separate background process. Actual
dependency-graph instance bounds, object matrices, linked hierarchy anchors,
source mapping, unit scale, editable collections, room nodes and cameras match
the contract. An initial angular check exposed stored lens precision; the
declared FOV tolerance is 0.00001 degrees. Spatial/matrix tolerance stays
0.000001. The corrected check passed. No source file or opened study was saved
during verification. All resources resolved.

See the [reopen report](phase-2-reopen/reopen-report.json) and three 1200×750
inspection renders: [seated](phase-2-reopen/inspection-seated.png),
[top](phase-2-reopen/inspection-top.png), [room](phase-2-reopen/inspection-room.png).
Agent visual inspection observed preserved vessel/table silhouettes, an editable
warm shell and dark framing, left/front window, a supported pale scoop, and
independent blue lid-rest outlines clear of the red channel and green scoop
home. Camera framing is provisional and the source table notch remains visible.

Root study SHA-256:
`455ea00209282aa0ed3bbcc66d8783f171eff5be42c81ba3741714ee58b5e987`.
Contract SHA-256:
`6faad412f9b6c50278d0e1dad87317957425a3d0e50051d3b663990c88177536`.
The report also records these digests. The report's source-integrity outcome
applies to the pinned inputs checked during verification.

## Manual verification and checkpoint approval

Exact Phase 2 manual steps are in the [README](../README.md), heading
**Phase 2 authoring and saved-file verification**. On 13 December 2026, the user
responded: “manual check passed. check point Phase 2”. Phase 2 physical/static
manual verification is approved. Before checkpointing, origin/main was fetched;
no incoming workflow/spec/skill drift was found. All 29 tests passed again;
measured statement-line coverage remained contract 100%/114, preflight 84%/77,
validation 100%/126. All 22 pinned source hashes were rechecked and unchanged.
Study and contract digests still match the recorded fresh-reopen report. The
earlier Blender results are retained; no fresh Blender run is claimed for this
documentation/checkpoint update. The original contract and reopen report retain
their authoring-time pending approval fields and digests; this record and the
aggregate validation report record the subsequent user response.

Phase 3 owns final desktop and
portrait framing, native-size annotated previews, projection/overlay checks and
the stabilized revision/digest handoff. No runtime calibration, continuous-motion
clearance, reach ergonomics, final lighting acceptance or downstream-ready
handoff is claimed. GLB export checks are not applicable.

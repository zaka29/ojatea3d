# Phase 1 evidence — manual verification passed; publication pending

## Authorization and source synchronization

The user authorized implementation with “start implementation” on 22 November
2026. Work stayed in the existing seated-room-blockout worktree. The local start
commit is `bdc915468215d098aa3dd653a10d77d2b58af013`, with an execution Git Note.
`git fetch origin main` succeeded; comparison of definitions, living specs and
local skills against origin/main showed no changes requiring reconciliation.

Read the exact furnishing-branch heading **Resolve the seated room composition
and lighting**, its asset brief and room-setting documentation. Reference HEAD
remains `bd66a700f2cfa20dc25d859081aeae13276a4974`. Existing unrelated dirty files
in that workspace were neither changed nor incorporated.

## Red, Green, Refactor

Red: the initial focused test run failed with `ModuleNotFoundError` for the absent
`study_contract` module. Tests described required rejection of missing objects,
invalid coordinates/heights, malformed/nonfinite/scaled/reflected transforms,
invalid cameras, changed or missing source files, unsafe outputs, missing
collections/anchors and unresolved resources.

Green: implemented the pure validation boundary; 12 tests passed. A separate CLI
test then failed because `preflight.py` was absent and the required actionable
missing-input error was not emitted. Implemented preflight and Blender adapter;
all 13 tests passed.

Refactor: shared finite-value, rigid-matrix, source-hash and inventory checks
across the boundary. Retained exact matrix/quaternion consistency and explicit
field errors. Reran all 13 tests and measured standard-library trace coverage:
102 counted statement lines in `study_contract.py`, 100% executed. This is line
coverage, not branch coverage. Orchestration and Blender API coverage are not
measured by this number and remain a tooling limitation. A further regression
fixture exposed Python's boolean/integer equality accepting `true` as schema
version 1; the observed failing test was fixed with explicit integer typing and
all 13 tests were rerun.

## Actual integration evidence

Command from worktree root:

```sh
python3 assets/seated-room-blockout/preflight.py --asset-root /Users/hamster1/projects/ojatea3d
```

Sandboxed Blender startup crashed with its USD architecture-assumption warning;
the permitted background run completed in Blender 5.2.3 LTS. Result: `passed`,
22 pinned input files checked before/after, six export collections found, all
required semantic nodes found, 12 packed image resources resolved and no missing
resources. Original files were not saved or modified. Exact hashes and inventory
are in the manifest and preflight report.

Camera reference records initialization separately from settled entry/entered
orientations, FOV 43°/48°, native desktop/portrait sizes and derived portrait
distance 11.580732944908128 procedural units. These are source-derived values,
not an authored physical camera or a runtime calibration.

## Resume verification — 28 November 2026

Preserved all existing uncommitted authoring files and the stack-definition
change. Read the existing start commit and note, workflow, living specs, delta,
source roadmap and camera implementation. Source HEAD still matches the pinned
commit. Rechecked all manifest source and app hashes successfully without
modifying the furnishing checkout. The recorded Blender inventory passes the
strengthened validator; this does not substitute for a fresh Blender run.

Red: added a regression test for unusable inventory bounds and missing anchor
transforms. Observed seven failing subcases (`StudyError not raised`): absent,
malformed, nonfinite, reversed or flat bounds, absent anchor transform and
malformed anchor matrix. Green: require finite positive 3D bounds and rigid
serialized transforms for every required semantic anchor. All 14 tests passed.
Refactor: reused existing finite-number and rigid-matrix validation. Added six
orchestration regression tests covering successful pinning, overwrite refusal,
source mutation during inspection, Blender failure, missing inventory and Git
success/failure. Real temporary files are used; Blender is a controlled test
boundary, not an actual integration run.

Actual commands from `assets/seated-room-blockout/`:

```sh
python3 -m unittest discover -s tests -v
python3 -m trace --count --summary --missing --coverdir evidence/coverage --ignore-dir /Library/Frameworks/Python.framework/Versions/3.10/lib/python3.10 --module unittest discover -s tests
```

Result: 20 tests pass. Measured statement-line coverage: `study_contract.py`
114 lines / 100%; `preflight.py` 77 lines / 84%. Blender adapter coverage remains
unmeasured. The initial test command from the worktree root could not import
`study_contract`; rerunning from the documented authoring directory succeeded.

Fresh source preflight from the worktree root:

```sh
python3 assets/seated-room-blockout/preflight.py --asset-root /Users/hamster1/projects/ojatea3d --output-dir assets/seated-room-blockout/evidence/resume-preflight
```

Result: exit 2, Blender 5.2.3 LTS startup crashed with
`ARCH_CACHE_LINE_SIZE != Arch_ObtainCacheLineSize()` / `Arch_ValidateAssumptions`.
No new report or manifest was emitted; existing outputs remain intact.
`git fetch origin main` failed because `github.com` could not resolve. Cached
origin/main has no definition/spec/skill differences from HEAD, but this is not
a successful remote synchronization. Phase closure and downstream handoff remain
blocked until those checks succeed and actual manual verification is recorded.

## Phase exit history

### Host-terminal retry succeeded; manual verification pending

The user ran the requested fetch and fresh preflight in the normal host terminal
and supplied successful output. Inspected `FETCH_HEAD` at
`3045ae384e239ba8d41d537d3347496d6128960e` (the existing track base): no incoming
workflow, living-spec or skill changes require reconciliation. The tech-stack
difference against that revision is this track's own Python tooling change.

Inspected the actual files in `evidence/manual-preflight/`. The report says
`passed`, 22 input files checked, before/after source integrity passed, Blender
5.2.3 LTS and no missing resources. The inventory passes current strengthened
bounds/anchor validation. Fresh furnishing and app-reference file hashes match
both current files and the original pinned manifest. This resolves the fresh
source-preflight blocker through the successful host-terminal run; restricted
agent execution itself has not been reconfigured.

Manual inspection of reports and source-derived camera references still awaits
the user's actual response. Successful CLI output is automated evidence, not
manual checkpoint approval. Phase checkpoint and remote publication remain
pending; Phase 2 has not started.

### Environment diagnosis on retry

On the subsequent authorized retry, `git fetch origin main` and
`git ls-remote --exit-code origin refs/notes/commits` again failed with
`Could not resolve host: github.com`. `/usr/sbin/scutil --dns` reported
`No DNS configuration available`; the host lookup returned no result.

`/usr/sbin/sysctl hw.cachelinesize` failed with `Operation not permitted`.
Launching Blender with only `--background --factory-startup --python-expr`
and a version-print expression reproduced the same USD
`Arch_ValidateAssumptions` crash (exit 139), before any study script or source
file was loaded. This supports an execution-environment restriction as the
cause rather than study input corruption. No source, Blender installation,
system DNS configuration or safety guard was changed to work around it.
Retry in a session permitting network access and the required macOS system
query. Remote reconciliation and a fresh successful preflight remain pending;
manual verification has not been requested as if those prerequisites passed.

## Actual manual verification and checkpoint

After being asked to inspect the fresh preflight report, input manifest and
camera references, the user explicitly replied: “Yes, inspected and passed”.
Record this as Phase 1 manual verification passed. It approves those foundation
checks; it does not approve a room/layout artifact or downstream handoff.

Automated verification passed: 20 tests, statement-line coverage 100% of 114
contract lines and 84% of 77 preflight lines, fresh host-terminal Blender
preflight passed with 22 unchanged inputs and no missing resources, current
inventory and source/app hash checks passed, documentation links and diff checks
passed. Blender adapter coverage remains unmeasured. The host-terminal fetch
and inspection of its fetched revision found no incoming workflow/spec/skill
changes requiring reconciliation. No application changes were made, so
application tests/build are not applicable to this checkpoint.

Local checkpoint records the actual response and fresh preflight artifacts.
Remote branch and notes publication still require network access. Phase 2 must
wait for required phase synchronization. There is no study `.blend`, layout
contract, scoop or preview yet, and no layout stabilization is claimed.

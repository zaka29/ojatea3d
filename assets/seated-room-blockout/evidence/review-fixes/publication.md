# Review-fix publication verification

On 28 December 2026 the user requested committing and pushing the outstanding
seated-room changes and opening a pull request to main.

The fixes validate required-object render visibility, collection/view-layer
visibility, saved lights/world/material state, and consistent camera
sensor/lens/FOV/target metadata. A render-state sidecar binds those checks to
the accepted study and contract SHA-256 values. Fresh builders emit this file;
the accepted baseline recorder requires the existing acceptance hashes and
never saves the study. Explicit authoring-update acknowledgement allows fresh
rebuild comparison across verifier upgrades while retaining pinned source and
physical identity checks.

## Verification

- `python3 -m unittest discover -s tests -v` from the study directory:
  51 tests passed.
- Repeated under standard-library `trace`: 51 tests passed; counted-line
  coverage is responsive 99%, render contract 100%, annotation 100%, raster 98%,
  study contract 100%, preflight 84% and layout validation 100%.
- Fresh background Blender 5.2.3 LTS regressions:
  [15/15 passed](pr-verification-20261228/regression-summary.json). The unchanged
  baseline passes; hidden geometry/collections, camera invisibility, modified
  lighting/HDR, emission and material assignments are rejected. The accepted
  study remained byte-identical.
- Blender trace measured 100% statement-line coverage of `render_contract.py`
  (21 counted lines) and 91% of `render_state.py` (137 lines). This is scoped
  executed-line coverage, not a whole-project or branch coverage claim. Other
  Blender adapter paths remain partially covered.
- Fetched main: no incoming Cooper definition/spec/skill changes from the track
  base. Diff whitespace checks passed.

Reproduce with a fresh output directory from the worktree root:

```sh
/Applications/Blender.app/Contents/MacOS/blender --background assets/seated-room-blockout/revisions/layout-3-review/seated-room-study.blend --python-exit-code 1 --python assets/seated-room-blockout/tests/blender_regressions.py -- --asset-root /Users/hamster1/projects/ojatea3d --output-dir assets/seated-room-blockout/evidence/review-fixes/another-check --coverage
```

The earlier `red-*` outputs preserve intentionally failing pre-fix probes;
`green-*` and `final-*` preserve subsequent verification. `fresh-build`,
`fresh-reopen` and `rebuild-comparison` retain the earlier independent rebuild
evidence. A newly generated scene can have different binary/contract digests;
its physical digest is compared independently. Accepted revision 3 artifacts
are preserved.

## Remaining scope

This publication records passing implementation checks, not a new passing
Cooper review or merge approval. The prior review report remains historical;
subsequent review and track finalization are pending. Runtime integration,
continuous pose clearance and final lighting acceptance remain downstream.
Historical Phase 2/revision 2 scenes lack the new sidecar and require their
historical verifier or an explicit separately reviewed migration.

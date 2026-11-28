# Seated room blockout implementation plan

Implementation authorized by the user on 22 November 2026. Phase 1 automated and manual verification passed; checkpoint publication is pending. No room/layout artifact approval is recorded.

Implementation order: this layout study → `ritual-pose-clearance` → `room-lighting-review`. Parallel planning does not relax these dependencies. References and proposed output paths are specified in [design.md](design.md); requirements are in the [scene-geometry delta](spec-deltas/scene-geometry/spec.md).

## Phase 1: Input contract and reproducible authoring foundation

- [x] Confirm implementation authorization and refresh the workflow, living scene-geometry/presentation specs and source section **Resolve the seated room composition and lighting** from the furnishing branch. Reconcile drift before code. User: “start implementation”; fetched origin/main with no definition/spec/skill drift; furnishing reference remains unchanged.
- [x] Pin read-only asset inputs and the baseline camera. (`b2bc037`)
  - [x] Record source commit/file hashes, collection/anchor maps, resource resolver, physical dimensions and source preservation checks. Recorded inventory retained; all pinned source/app hashes rechecked on 28 November. Fresh host-terminal Blender rerun passed.
  - [x] Capture initialized and settled app desktop/portrait camera intent as a reference only; document why runtime coordinates cannot be copied into metres. Source-derived reference checked against CameraRig; no physical-camera or browser-capture claim.
- [x] Build the contract/preflight validator with strict TDD. (`b2bc037`)
  - [x] Red: fail focused tests for missing assets/required objects, incorrect height or units, invalid/nonfinite matrices, ambiguous frames, malformed camera/profile data and unsafe output overwrite. Record expected failures. Prior evidence preserved; resume observed seven failing inventory-bounds/anchor-transform subcases.
  - [x] Green: implement minimum schema, input resolver, manifest and isolated-process authoring guard; report actionable failures without altering sources. Resume closes evaluated-bounds and required-anchor serialization gap.
  - [x] Refactor: simplify frame/transform handling, rerun tests and measure coverage of new executable logic, targeting >80%. 20 tests pass; shared matrix/finite checks; trace: contract 100% of 114 lines, preflight 84% of 77 lines. Blender adapter unmeasured.
  - [x] Establish minimal Python unit/coverage tooling, updating the stack definition before adopting dependencies. Standard-library unittest/trace; preserved prior stack change. No new dependencies. Blender-only integration remains separate.
- [~] Phase 1 verification and checkpoint.
  - [x] Run `git fetch origin main`; inspect workflow and living-spec changes and integrate relevant updates before continuing. User's host-terminal fetch succeeded; FETCH_HEAD is `3045ae3` (track base). No incoming workflow/spec/skill changes; retain this track's stack update.
  - [x] Run focused automated tests, measured coverage, input hash/resource checks, documentation link/content checks and `git diff --check`; fix failures and report tooling gaps honestly. 20 tests pass; contract 100%, preflight 84% statement-line coverage. Blender API coverage remains unmeasured; fresh host-terminal source preflight passed.
  - [x] Manually inspect preflight reports and baseline camera references. Presented exact steps through interactive question tool; actual user response: “Yes, inspected and passed”. Foundation verification only; no room/layout approval inferred.
  - [x] Commit task/checkpoint work; attach actual changed paths, Red/Green/Refactor outcomes, automated/manual evidence and unresolved gaps using Git Notes; record real commit hashes in this plan. Task `b2bc037`; [checkpoint: 06e96a3]. Actual manual response, automated results and remaining publication/coverage limits recorded in Git Notes.
  - [ ] Push `git push origin seated-room-blockout`. Check remote notes with `git ls-remote --exit-code origin refs/notes/commits`; only exit 2 means absent. If present, fetch `+refs/notes/commits:refs/notes/cooper-remote` and run `git notes --ref=commits merge refs/notes/cooper-remote`; resolve conflicts. Push `git push origin refs/notes/commits` without force; fetch/merge/retry races. Resolve other remote errors rather than assuming absence.

Resume evidence: [Phase 1 execution record](../../../assets/seated-room-blockout/evidence/phase-1.md), task commit `b2bc037` with Git Note. Restricted-agent fetch and Blender startup failures were resolved for verification through a successful host-terminal fetch and fresh preflight in `assets/seated-room-blockout/evidence/manual-preflight/`. Inspected actual reports and fetched revision: no incoming rule/spec drift, 22 unchanged files, Blender 5.2.3 LTS, no missing resources. User explicitly confirmed “Yes, inspected and passed”. Local checkpoint and required remote publication are tracked above; no stabilized layout handoff is available.

## Phase 2: Room, scoop and static layout

- [ ] Author the physical-scale editable scene from linked furnishing collections in an isolated background Blender process.
  - [ ] Preserve vessel/table/tray sources and dimensions; set room floor/origin, nominal table/service heights and named independent collections.
  - [ ] Block warm plaster/paper walls, dark timber and an upper-left/front diffuse window; use provisional key/fill/contact shadows and record provisional HDR/settings.
  - [ ] Add a simple dimensioned scoop, measured against the caddy and kyūsu openings; record base/grip/bowl reference points.
  - [ ] Retain kettle left/rear, kyūsu central, cup right, reachable caddy; reserve scoop home/travel candidate and two independent lid-rest footprints, with declared margins and drainage keep-out.
- [ ] Implement meaningful layout validation with strict TDD.
  - [ ] Red: fail fixtures with floating/sunken bases, resized source instances, overlapping lid rests, contact inside drainage keep-out and missing semantic mapping; observe expected failures.
  - [ ] Green: implement evaluated support/bounds and reservation checks; serialize authoritative transforms, dimensions and margins to the contract.
  - [ ] Refactor: consolidate geometry/frame conversions, rerun regression checks and measure >80% coverage for executable logic; separately record Blender-dependent gaps.
- [ ] Inspect the study in Blender: physical scale, source preservation, editable shell/scoop, clear required silhouettes, distinct lid rests, accessible service areas and tentative room clearance. Record observations; do not claim reach ergonomics or motion acceptance from static checks.
- [ ] Phase 2 verification and checkpoint.
  - [ ] Run `git fetch origin main`; inspect workflow/spec changes and integrate relevant updates.
  - [ ] Run all relevant authoring/validation tests and measured coverage, Blender geometry/resource checks, source-integrity checks and `git diff --check`. Save/reopen the study and check unit scale, hierarchy, contact and cameras. No production GLB export is performed; record that export checks are not applicable unless a review-only interchange is explicitly added, then round-trip its roots/bounds/resources.
  - [ ] Present exact Blender/manual verification steps and expected physical/layout outcomes through the interactive question tool; await and record the actual functional-phase response, preserving unresolved findings.
  - [ ] Commit the checkpoint, attach accurate task/phase Git Notes and record hashes. Push `git push origin seated-room-blockout`.
  - [ ] Before `git push origin refs/notes/commits`, check remote notes existence, fetch to `refs/notes/cooper-remote`, merge into commits notes if present and resolve conflicts; only exit 2 means absent. Never force notes; fetch/merge/retry concurrent updates.

## Phase 3: Responsive previews and downstream contract

- [ ] Solve physical seated desktop and portrait perspective cameras from app framing intent; record eye height, lens, orientation and near/far planes. Prefer one shared layout; document any portrait instance overrides without rescaling assets.
- [ ] Implement projection and preview reproducibility with strict TDD.
  - [ ] Red: fail fixtures for clipped portrait cup/kettle, overlay/object collision, missing profile, wrong PNG dimensions, camera/metadata disagreement and nonreproducible transform serialization. Record expected failures.
  - [ ] Green: implement per-profile projection/margin checks, overlay rectangles/annotation generation and exact-dimension render output.
  - [ ] Refactor: remove duplicated camera/overlay sources, rerun tests and measure >80% executable coverage; document integration exclusions and any blocker.
- [ ] Deliver both native-size previews and the paired annotated static sheet.
  - [ ] Show all seven required objects at 1440×900 and 390×844; mark entry copy, lower guidance/progress, controls, light direction, independent lid rests and candidate movement space.
  - [ ] Manually check required silhouettes, occlusion, seated feel, window placement and UI reservations at native size. Label static/pose placeholders; six-state pose sheets and final UI/light acceptance belong downstream.
- [ ] Freeze a reviewable layout revision and handoff bundle.
  - [ ] Rebuild into a fresh output directory from pinned inputs, reopen the editable study with the documented resolver, and compare transforms/camera/settings within declared tolerances. Check resources and PNG dimensions; do not assume bit-identical renders.
  - [ ] Write actual reports, measured coverage/gaps, full-size preview references and contract/manifest digests. Document reproduction commands and uncalibrated-runtime status.
  - [ ] Supply the contract and editable study to ritual-pose-clearance; require exact revision/digest consumption and revalidation for layout changes. Keep room-lighting-review dependent on the stabilized layout plus downstream pose evidence.
- [ ] Phase 3 verification and checkpoint.
  - [ ] Run `git fetch origin main`; inspect and reconcile workflow and living-spec changes before finalizing the handoff.
  - [ ] Run relevant complete authoring/validation tests, measured coverage, Blender save/reopen and fresh-build checks, resource/preview/link checks and `git diff --check`. Record actual outcomes. Application code is outside scope; if scope changes to app behavior, stop and replan, including required unit/build/Playwright checks.
  - [ ] Present exact desktop/portrait and handoff manual steps and expected outcomes through the interactive question tool; await the actual functional-phase response. Record gaps and distinguish stabilization from artifact approval.
  - [ ] Commit the checkpoint; attach accurate task/phase Git Notes and real hashes. Push `git push origin seated-room-blockout`.
  - [ ] Check remote notes existence; if present fetch `+refs/notes/commits:refs/notes/cooper-remote` and merge with `git notes --ref=commits merge refs/notes/cooper-remote`, resolving conflicts. Only exit 2 means absent. Publish `git push origin refs/notes/commits` without force and fetch/merge/retry races.

## Subsequent review and finalization

- [ ] Review implementation against standalone deltas and evidence using cooper-review. Do not mark complete while required evidence/tooling gaps remain.
- [ ] In separately authorized finalization, promote approved deltas into living specs, archive completed artifacts, update only the relevant registry entry and follow workflow review/merge/teardown. These actions are outside this draft-only request.

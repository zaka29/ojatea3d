# Seated room blockout implementation plan

Implementation authorized by the user on 22 November 2026. Phase 1 automated and manual verification passed; branch and Git Notes published on 28 November 2026. Phase 2 physical/static manual verification passed on 13 December 2026; [checkpoint: dafb4e6] and its Git Note are published. Phase 3 stabilization and downstream acceptance remain pending.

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
- [x] Phase 1 verification and checkpoint.
  - [x] Run `git fetch origin main`; inspect workflow and living-spec changes and integrate relevant updates before continuing. User's host-terminal fetch succeeded; FETCH_HEAD is `3045ae3` (track base). No incoming workflow/spec/skill changes; retain this track's stack update.
  - [x] Run focused automated tests, measured coverage, input hash/resource checks, documentation link/content checks and `git diff --check`; fix failures and report tooling gaps honestly. 20 tests pass; contract 100%, preflight 84% statement-line coverage. Blender API coverage remains unmeasured; fresh host-terminal source preflight passed.
  - [x] Manually inspect preflight reports and baseline camera references. Presented exact steps through interactive question tool; actual user response: “Yes, inspected and passed”. Foundation verification only; no room/layout approval inferred.
  - [x] Commit task/checkpoint work; attach actual changed paths, Red/Green/Refactor outcomes, automated/manual evidence and unresolved gaps using Git Notes; record real commit hashes in this plan. Task `b2bc037`; [checkpoint: 06e96a3]. Actual manual response, automated results and remaining publication/coverage limits recorded in Git Notes.
  - [x] Push `git push origin seated-room-blockout`. Remote notes existed; fetched `+refs/notes/commits:refs/notes/cooper-remote`, merged (already up to date), and pushed without force. Verified remote branch `f7bd945` and notes `09c7699`. Fetched origin/main; no upstream definition/spec/skill drift.

Resume evidence: [Phase 1 execution record](../../../assets/seated-room-blockout/evidence/phase-1.md), task commit `b2bc037` with Git Note. Restricted-agent fetch and Blender startup failures were resolved for verification through a successful host-terminal fetch and fresh preflight in `assets/seated-room-blockout/evidence/manual-preflight/`. Inspected actual reports and fetched revision: no incoming rule/spec drift, 22 unchanged files, Blender 5.2.3 LTS, no missing resources. User explicitly confirmed “Yes, inspected and passed”. Local checkpoint and required remote publication are tracked above; no stabilized layout handoff is available.

## Phase 2: Room, scoop and static layout

- [x] Author the physical-scale editable scene from linked furnishing collections in an isolated background Blender process. (`30b1b90`)
  - [x] Preserve vessel/table/tray sources and dimensions; set room floor/origin, nominal table/service heights and named independent collections. Six independent collections; unit scale 1; table 0.720 m and service 0.756 m. All 22 pinned inputs unchanged.
  - [x] Block warm plaster/paper walls, dark timber and an upper-left/front diffuse window; use provisional key/fill/contact shadows and record provisional HDR/settings. Editable shell and window nodes/bounds; packed provisional HDR, Cycles/AgX and key/fill settings recorded.
  - [x] Add a simple dimensioned scoop, measured against the caddy and kyūsu openings; record base/grip/bowl reference points. 120×24×12 mm trough placeholder with base/grip/bowl/deposit anchors; opening diameters 82/72 mm.
  - [x] Retain kettle left/rear, kyūsu central, cup right, reachable caddy; reserve scoop home/travel candidate and two independent lid-rest footprints, with declared margins and drainage keep-out. Static service arrangement only; actual reach remains unvalidated. Full measured lid subtrees plus 4 mm margins; scoop home 2 mm; channel exclusion 5 mm. Travel/movement candidates explicitly unvalidated.
- [x] Implement meaningful layout validation with strict TDD. (`30b1b90`)
  - [x] Red: fail fixtures with floating/sunken bases, resized source instances, overlapping lid rests, contact inside drainage keep-out and missing semantic mapping; observe expected failures. Observed 23 layout, three dimension/overlap/home and nine saved-scene drift failures before implementation.
  - [x] Green: implement evaluated support/bounds and reservation checks; serialize authoritative transforms, dimensions and margins to the contract. Seven authored IDs, world matrices/bounds/anchors, source mapping, support regions, room/scoop geometry and independent reservations serialized.
  - [x] Refactor: consolidate geometry/frame conversions, rerun regression checks and measure >80% coverage for executable logic; separately record Blender-dependent gaps. 29 tests pass; trace statement-line coverage: contract 100%/114 lines, preflight 84%/77, static/snapshot validation 100%/126. Blender adapters remain uninstrumented; no whole-authoring coverage claim.
- [x] Inspect the study in Blender: physical scale, source preservation, editable shell/scoop, clear required silhouettes, distinct lid rests, accessible service areas and tentative room clearance. Record observations; do not claim reach ergonomics or motion acceptance from static checks. Fresh background reopen and three rendered inspection views reviewed; see [Phase 2 evidence](../../../assets/seated-room-blockout/evidence/phase-2.md). Static arrangement and provisional cameras only; no downstream handoff.
- [x] Phase 2 verification and checkpoint. [checkpoint: dafb4e6]
  - [x] Run `git fetch origin main`; inspect workflow/spec changes and integrate relevant updates. Fetch succeeded after shared-Git metadata escalation; no incoming definition/spec/skill drift.
  - [x] Run all relevant authoring/validation tests and measured coverage, Blender geometry/resource checks, source-integrity checks and `git diff --check`. Save/reopen the study and check unit scale, hierarchy, contact and cameras. 29 tests pass; measured coverage above. Blender 5.2.3 LTS fresh reopen matches actual evaluated instances, local room nodes, anchors, cameras and units; 22 unchanged pinned files, no missing resources. Spatial/matrix tolerance 1e-6, FOV tolerance 1e-5 degrees. Three inspection PNGs reviewed. Export checks not applicable; no GLB added.
  - [x] Present exact Blender/manual verification steps and expected physical/layout outcomes through the interactive question tool; await and record the actual functional-phase response, preserving unresolved findings. Actual user response on 13 December 2026: “manual check passed. check point Phase 2”. Approval covers physical/static checks only.
  - [x] Commit the checkpoint, attach accurate task/phase Git Notes and record hashes. Checkpoint `dafb4e6` published with `git push origin seated-room-blockout`. At checkpoint, all 29 tests passed again; statement-line coverage contract 100%, preflight 84%, validation 100%. All 22 pinned source hashes and reviewed study/contract digests rechecked unchanged. No new Blender run claimed; prior fresh-reopen evidence retained. Blender adapter coverage remains unmeasured.
  - [x] Before `git push origin refs/notes/commits`, remote notes existed at `4de0818`; fetched to `refs/notes/cooper-remote` and merged (already up to date), then published without force as `f4625c7`. No conflicts or overwrites.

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

# Seated room blockout

Status: planning draft for review. No implementation or artifact approval is recorded.

## Purpose

Establish a physical-scale seated room and responsive composition around the existing tea ware, table and tray. A warm plaster/paper shell, dark timber framing, a diffused upper-left/front window and an accessible scoop blockout provide a concrete setting for subsequent pose and lighting studies.

## Source and baseline

- Assigned source: `plan.md`, heading **Resolve the seated room composition and lighting**, read from `/Users/hamster1/projects/ojatea3d` on `feat/room-furnishing-studies`, not this worktree's older roadmap.
- Read-only references on that branch: `docs/asset-brief.md`, `assets/room-setting/README.md`, `assets/room-setting/setting-metadata.json`, and `assets/room-setting/assemble_setting.py`.
- Furnishing reference HEAD observed: `bd66a700f2cfa20dc25d859081aeae13276a4974`. The primary workspace has unrelated dirty/untracked workflow files; do not incorporate them. Snapshot reference file hashes when implementation begins and stop on unexplained reference drift.
- This existing Troop branch/worktree is `seated-room-blockout`, based at `3045ae384e239ba8d41d537d3347496d6128960e`, including merged setup PR #5. No new worktree is needed.
- Living grounding: [scene geometry](../../specs/scene-geometry/spec.md) preserves resting surfaces and requires later model calibration; [presentation](../../specs/presentation/spec.md) preserves responsive guidance. Existing ceremony and guided-interaction behavior is unchanged.

## Deliverables after implementation authorization

An editable, rebuildable study; reproducible camera/layout metadata; native-size 1440×900 and 390×844 previews with annotated UI reservations; static support, framing and resource checks; and a versioned layout handoff. Exact proposed paths and contract fields are in [design.md](design.md).

Preserve the four existing vessels and table/tray geometry, materials and physical scale. Keep the service surface at 0.756 m above the floor. Retain kettle left/rear, kyūsu near centre, cup right and reachable caddy; add a simple scoop and reserve separate caddy/kyūsu lid rests clear of the drainage channel. Room proportions, camera framing and layout instance transforms are study variables.

## Boundaries and dependencies

This is the first implementation dependency: seated-room-blockout → ritual-pose-clearance → room-lighting-review. Parallel planning does not authorize parallel implementation against unstable contracts. The pose track consumes the camera/layout contract; lighting consumes the stabilized layout plus the pose track's evidence. Any downstream camera/layout adjustment requires an explicit versioned return to the layout owner and revalidation of both viewports.

This track supplies static composition and reserved space. The six-state paired contact sheets, path sweeps, held-cup/pour clearance and reduced-motion pose comparisons belong to ritual-pose-clearance. Material/light acceptance and scene-backed UI/focus/contrast review belong to room-lighting-review. These assignments divide the source study's acceptance work; this blockout alone does not complete or approve it.

Exclude production GLB integration, binary copying or merging/cherry-picking asset branches during planning, final plant/decoration assets, animation calibration, input or application behavior changes, and production performance claims. Provisional lighting is sufficient; preserve source materials pending later renderer review.

## Risks and unresolved evidence

Room dimensions, final lens/eye placement, portrait framing and scoop dimensions must be determined in the study. Static support and projected bounds cannot prove reach ergonomics, path clearance, runtime material appearance or touch support. Source lid-rest centres are suggestions. Asset inputs live outside this branch and require an explicitly recorded read-only resolver at implementation time. Coverage tooling is absent and requires measured setup for new executable authoring/validation work; successful checks alone do not establish coverage.

## Draft review exit

Review the scope, standalone deltas, handoff contract and phased plan. Keep metadata `new` and tasks unchecked until implementation is authorized. This planning pass does not commit, publish, merge, implement, or record approval.

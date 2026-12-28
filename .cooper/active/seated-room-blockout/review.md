# Review Report: seated-room-blockout

## Summary

**Changes requested.** Reviewed implementation at
`f9cf7e48afab3e15ea9061f833fdbd7e02e61d7f` against `origin/main`, the active
scene-geometry Spec Delta, design, style guides, tests, execution notes and
accepted revision 3 bundle. Production code and accepted scene/contract/preview
bytes are unchanged by this review.

The current scene passes normal verification, but two isolated Blender probes
demonstrate false passes and pure-Python probes expose contradictory camera
metadata being accepted. These are verifier defects; they do not establish that
the accepted scene itself currently contains those corruptions. Resolve them
before relying on the verifier as a handoff gate or finalizing the track.

## Verification Matrix

| Check | Result | Evidence |
| --- | --- | --- |
| Spec Delta compliance | Partial | Authored composition/source preservation pass; render visibility and saved-lighting verification have false passes. |
| Styleguide compliance | Pass with limits | Isolated background authoring, explicit frames/units/collections, read-only linked sources. No configured Python linter; no lint pass claimed. |
| Test coverage >80% | Pass for measured pure modules; whole boundary partial | annotate 100%/55 lines, raster 98%/118, responsive 99%/124, contract 100%/114, preflight 84%/77, layout validation 100%/126. Blender adapters uninstrumented. |
| Existing test suite | Pass | 44 tests, zero failures under CI=true trace/unittest. |
| Blender adversarial probes | Fail | Baseline passes; hidden cup and disabled key/fill/HDR also pass unexpectedly. Accepted study unchanged. |
| Living files stand alone | Pass | Changed stack definition and Spec Delta have no embedded decision/ticket identifiers or positional requirement references. |
| TDD evidence | Documented | Git Notes and phase evidence record Red/Green/Refactor; edit-time ordering is supported by execution records rather than separate red commits. |

## Findings

### [High / P1] A render-hidden required vessel still passes verification

- **File:** [verify_study.py](../../../assets/seated-room-blockout/verify_study.py), lines 50–94;
  [verify_responsive.py](../../../assets/seated-room-blockout/verify_responsive.py), lines 45–64.
- **Context:** Verification extracts viewport dependency-graph bounds/anchors
  and projects them, without checking required object/collection/view-layer
  render visibility. Preview checks only rehash existing PNGs. They do not
  establish that the currently opened scene still renders those objects.
- **Reproduction:** Reopen the accepted study in isolated Blender, set
  `bpy.data.objects['STUDY_cup'].hide_render = True`, then call
  `verify_responsive(...)`. Geometry and responsive reports still return
  `passed`, with unchanged projected cup bounds and old preview digests. A
  later saved layout/pose edit can therefore omit the cup without the verifier
  detecting the violation of required visibility/reproducibility.
- **Suggestion:** Inspect render-relevant visibility for required instance
  roots, local scoop meshes, collections and view layers, including camera
  visibility where applicable. Add Blender integration regressions for a hidden
  cup and hidden furnishing collection. Viewport bounds and old PNG hashes are
  insufficient substitutes.

  Illustrative snapshot change:

  ```diff
  -snapshot = {'unitScale': ..., 'objects': objects, 'profiles': profiles}
  +snapshot = {'unitScale': ..., 'objects': objects, 'profiles': profiles,
  +            'renderVisibility': inspect_required_render_visibility(scene)}
  +require_required_render_visibility(snapshot['renderVisibility'])
  ```

### [Medium / P2] Saved provisional lights and HDR can drift without detection

- **File:** [verify_responsive.py](../../../assets/seated-room-blockout/verify_responsive.py), lines 34–44;
  [build_study.py](../../../assets/seated-room-blockout/build_study.py), provisional light/HDR serialization.
- **Context:** Cycles/color-management settings are compared, but actual saved
  light energies, transforms, colors/sizes and world/HDR node state are not
  compared with `room.lights`/`room.hdr`. The builder records only part of this
  light state. Comparing two generated JSON contracts does not inspect it in
  the opened scene either.
- **Reproduction:** Reopen the accepted study, set both `window_key` and
  `gentle_fill` energies to zero and world Background Strength to zero. The
  verifier still returns `passed`, permitting materially different illumination
  while claiming saved settings agree.
- **Suggestion:** Serialize the complete provisional light/world state needed
  for reproduction and compare it against actual saved values in the fresh
  process. Add negative integration cases for key energy and HDR strength.
  This checks reproducibility, not final lighting acceptance.

  Illustrative change:

  ```diff
   compare_values(expected, actual, 'saved render settings')
  +compare_values(data['room']['lights'], inspect_lights(scene), 'saved lights')
  +compare_values(data['room']['hdr'], inspect_world(scene.world), 'saved HDR')
  ```

### [Medium / P2] Redundant camera fields can contradict matrix and FOV

- **File:** [responsive.py](../../../assets/seated-room-blockout/responsive.py), lines 94–105;
  [build_responsive.py](../../../assets/seated-room-blockout/build_responsive.py), lines 27–34.
- **Context:** Lens agreement uses a hard-coded 24 mm sensor, without checking
  the serialized `sensorHeight`, `sensorFit` or `target`. `apply_profile` then
  uses the serialized sensor height to construct the actual camera.
- **Reproduction:** Deep-copy the accepted contract and set desktop
  `sensorHeight` to 48 with lens/FOV unchanged: `validate_views` passes, but
  applying that profile gives a different actual FOV. Desktop target `[0,0,-100]`
  or `[0,0,NaN]` is also accepted by `validate_views`, violating redundant-field
  agreement or finite schema data.
- **Suggestion:** Validate finite positive sensor dimensions and supported
  sensor fit; derive lens/FOV agreement from the declared sensor height. Require
  a finite target in front of and aligned with camera -Z within a declared
  tolerance. Add focused negative tests for sensor drift, target/matrix
  disagreement and nonfinite target values.

  Illustrative change:

  ```diff
  -expected_lens = 12 / tan(radians(fov) / 2)
  +expected_lens = sensor_height / (2 * tan(radians(fov) / 2))
  +validate_target_against_camera_matrix(target, matrix)
  ```

## Commands and reproducible evidence

From `assets/seated-room-blockout`:

```sh
CI=true python3 -m trace --count --summary --missing --coverdir evidence/coverage --ignore-dir /Library/Frameworks/Python.framework/Versions/3.10/lib/python3.10 --module unittest discover -s tests
```

Result: 44 passing tests; coverage figures are in the matrix. Application code
is unchanged, so npm/build/Playwright application checks are outside the changed
surface. The disclosed Blender coverage gap is a limit of the measured scope;
passing pure tests do not cover the adapter failures reproduced here.

The [Blender probe script](../../../assets/seated-room-blockout/evidence/cooper-review-f9cf7e4/probe_verifier.py)
reopens the source study before each case and never saves it. Use a fresh output:

```sh
/Applications/Blender.app/Contents/MacOS/blender --background assets/seated-room-blockout/revisions/layout-3-review/seated-room-study.blend --python-exit-code 1 --python assets/seated-room-blockout/evidence/cooper-review-f9cf7e4/probe_verifier.py -- --asset-root /Users/hamster1/projects/ojatea3d --output-dir assets/seated-room-blockout/evidence/cooper-review-f9cf7e4/new-probe-output
```

[Observed summary](../../../assets/seated-room-blockout/evidence/cooper-review-f9cf7e4/probe-output/probe-summary.json):
baseline expected/pass; hidden cup expected/rejected but actual/pass; changed
lighting expected/rejected but actual/pass. Blender 5.2.3 LTS. Accepted study
remained byte-identical at SHA-256
`1926f40c579fa9374454fb362063ccb05531e642bc84c536ef9761aecc66fbc4`.
Raw reports are retained locally and can be regenerated; accepted bundle
evidence was not overwritten. No rerendered pixels were needed for these probes.

Camera probes deep-copied accepted JSON, changed one desktop field at a time and
called `validate_views`, without writing the contract. The sensor-height and
two target corruptions above were all accepted.

## Disposition

Remediation pending. Preserve the accepted composition and revision 3 identity
while hardening validation. If fixes change serialized physical/render metadata,
follow the revision/digest policy and regenerate affected handoff evidence.
Keep review open until findings are resolved. No passing PR, finalization,
archive or merge is approved by this report.

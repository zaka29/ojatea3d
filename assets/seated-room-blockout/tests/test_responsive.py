"""Physical camera projection, UI reservations and reproducible interchange."""

import copy
import json
from pathlib import Path
import tempfile
import unittest

from study_contract import StudyError
from responsive import solve_profiles, project_bounds, validate_views, canonical_digest, png_size, physical_digest, compare_rebuild_inputs


def study():
    data = json.loads((Path(__file__).resolve().parents[1] / 'layout-contract.json').read_text())
    solve_profiles(data)
    return data


class ResponsiveTests(unittest.TestCase):
    def test_shared_layout_fits_both_profiles_without_source_rescaling(self):
        data = study()
        before = copy.deepcopy(data['objects'])
        report = validate_views(data)
        self.assertEqual(set(report), {'desktop', 'portrait'})
        self.assertEqual(data['objects'], before)
        for profile in report.values():
            self.assertEqual(len(profile), 7)
            self.assertTrue(all(item['marginPixels'] >= 12 for name, item in profile.items() if name != 'table'))
        self.assertEqual(data['profiles']['portrait']['overrides'], {})

    def test_close_seated_service_framing_allows_only_declared_table_context_crop(self):
        data = study()
        self.assertLess(-data['profiles']['desktop']['matrix'][1][3], 1.9)
        self.assertLess(-data['profiles']['portrait']['matrix'][1][3], 3)
        result = validate_views(data)
        for name, records in result.items():
            self.assertEqual(records['table']['framingPolicy'], 'context-crop-allowed')
            self.assertGreater(records['table']['visibleAreaPixels'], 0)
            self.assertTrue(all(v['marginPixels'] >= 16 for k, v in records.items() if k != 'table'))
        for semantic in ('tray', 'scoop', 'cup'):
            broken = copy.deepcopy(data)
            broken['objects'][semantic]['bounds']['max'][0] = 9
            with self.subTest(semantic=semantic), self.assertRaisesRegex(StudyError, semantic):
                validate_views(broken)

    def test_table_cannot_be_moved_out_of_view_or_have_undeclared_crop(self):
        data = study()
        data['objects']['table']['bounds']['min'][0] = 50
        data['objects']['table']['bounds']['max'][0] = 51
        with self.assertRaisesRegex(StudyError, 'table'):
            validate_views(data)
        data = study()
        data['profiles']['portrait'].pop('framingPolicy', None)
        with self.assertRaisesRegex(StudyError, 'framingPolicy'):
            validate_views(data)

    def test_clipped_portrait_cup_and_kettle_are_rejected(self):
        for name in ('cup', 'kettle'):
            data = study()
            data['objects'][name]['bounds']['max'][0] = 9
            with self.subTest(name=name), self.assertRaisesRegex(StudyError, name):
                validate_views(data)

    def test_depth_clipping_and_invalid_projection_fail(self):
        for near, far in ((8, 20), (.01, .02)):
            data = study()
            data['profiles']['portrait'].update(near=near, far=far)
            with self.subTest(near=near), self.assertRaisesRegex(StudyError, 'depth'):
                validate_views(data)
        data = study()
        data['profiles']['portrait']['matrix'][0][0] *= 2
        with self.assertRaises(StudyError):
            validate_views(data)

    def test_sensor_and_target_metadata_must_agree_with_camera(self):
        for key, value in (
            ('sensorHeight', 48), ('sensorHeight', 0), ('sensorHeight', float('nan')),
            ('sensorFit', 'HORIZONTAL'), ('target', [0, 0, -100]),
            ('target', [0, 0, float('nan')]), ('target', [0, 0]),
            ('target', [0, -9, 3]),
        ):
            data = study()
            data['profiles']['desktop'][key] = value
            with self.subTest(key=key, value=value), self.assertRaisesRegex(StudyError, key):
                validate_views(data)

    def test_overlays_cannot_cover_required_objects_or_escape_view(self):
        for rect in ([0, 0, 1, 1], [-.1, 0, .2, .1], [0, 0, .2, float('nan')]):
            data = study()
            data['overlays']['portrait']['entry']['rect'] = rect
            with self.subTest(rect=rect), self.assertRaisesRegex(StudyError, 'overlay'):
                validate_views(data)

    def test_missing_profile_and_camera_metadata_disagreement_fail(self):
        data = study()
        del data['profiles']['portrait']
        with self.assertRaisesRegex(StudyError, 'portrait'):
            validate_views(data)
        data = study()
        data['profiles']['desktop']['quaternion'] = [0, 0, 0, 1]
        with self.assertRaisesRegex(StudyError, 'disagree'):
            validate_views(data)
        data = study()
        data['profiles']['desktop']['eyeHeight'] += .1
        with self.assertRaisesRegex(StudyError, 'eyeHeight'):
            validate_views(data)

    def test_canonical_digest_and_json_roundtrip_are_deterministic(self):
        data = study()
        encoded = json.loads(json.dumps(data, allow_nan=False))
        self.assertEqual(canonical_digest(data), canonical_digest(encoded))
        reordered = dict(reversed(list(encoded.items())))
        self.assertEqual(canonical_digest(data), canonical_digest(reordered))
        encoded['objects']['cup']['matrix'][0][3] += .001
        self.assertNotEqual(canonical_digest(data), canonical_digest(encoded))
        encoded['objects']['cup']['matrix'][0][3] = float('inf')
        with self.assertRaises(StudyError):
            canonical_digest(encoded)

    def test_png_dimensions_missing_wrong_and_truncated_are_rejected(self):
        from raster import write_png
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'preview.png'
            write_png(path, 3, 2, bytes([255, 0, 0, 255] * 6))
            self.assertEqual(png_size(path, [3, 2]), [3, 2])
            with self.assertRaisesRegex(StudyError, 'dimensions'):
                png_size(path, [4, 2])
            path.write_bytes(b'not PNG')
            with self.assertRaisesRegex(StudyError, 'PNG'):
                png_size(path, [3, 2])

    def test_rebuild_digest_tracks_physical_data_without_render_noise(self):
        data = study()
        changed = copy.deepcopy(data)
        changed['evidence']['newRenderHash'] = 'different hardware render'
        self.assertEqual(physical_digest(data), physical_digest(changed))
        changed['profiles']['portrait']['matrix'][1][3] -= .01
        self.assertNotEqual(physical_digest(data), physical_digest(changed))

    def test_verifier_upgrade_requires_explicit_provenance_acknowledgement(self):
        before = {'sourceCommit': 'pinned', 'files': {'cup': 'pinned-hash'},
                  'authoringHashes': {'builder.py': 'old-code'}}
        after = copy.deepcopy(before)
        compare_rebuild_inputs(before, after)
        after['authoringHashes']['builder.py'] = 'new-code'
        with self.assertRaisesRegex(StudyError, 'authoringHashes'):
            compare_rebuild_inputs(before, after)
        self.assertTrue(compare_rebuild_inputs(before, after, allow_authoring_update=True)['authoringChanged'])
        after['files']['cup'] = 'changed-source'
        with self.assertRaisesRegex(StudyError, 'files'):
            compare_rebuild_inputs(before, after, allow_authoring_update=True)

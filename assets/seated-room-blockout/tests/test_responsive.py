"""Physical camera projection, UI reservations and reproducible interchange."""

import copy
import json
from pathlib import Path
import tempfile
import unittest

from study_contract import StudyError
from responsive import solve_profiles, project_bounds, validate_views, canonical_digest, png_size, physical_digest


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
            self.assertTrue(all(item['marginPixels'] >= 12 for item in profile.values()))
        self.assertEqual(data['profiles']['portrait']['overrides'], {})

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

"""Saved scene drift must fail before a verification report can pass."""

import copy
import unittest

from study_contract import StudyError
from test_layout import fixture
from validate_study import validate_snapshot


class ReopenTests(unittest.TestCase):
    def test_snapshot_matches_with_declared_float_tolerance(self):
        data = fixture()
        snapshot = {'unitScale': 1, 'missingResources': [], 'collectionsEditable': True,
                    'objects': copy.deepcopy(data['objects']), 'profiles': copy.deepcopy(data['profiles'])}
        snapshot['objects']['cup']['bounds']['min'][0] += 1e-8
        validate_snapshot(data, snapshot)

    def test_reopened_geometry_camera_resources_and_units_cannot_drift(self):
        data = fixture()
        baseline = {'unitScale': 1, 'missingResources': [], 'collectionsEditable': True,
                    'objects': copy.deepcopy(data['objects']), 'profiles': copy.deepcopy(data['profiles'])}
        for mutate in (
            lambda s: s.update(unitScale=.01),
            lambda s: s.update(missingResources=['missing.blend']),
            lambda s: s.update(collectionsEditable=False),
            lambda s: s['objects'].pop('cup'),
            lambda s: s['objects']['cup']['matrix'][0].__setitem__(3, .1),
            lambda s: s['objects']['cup']['bounds']['min'].__setitem__(2, .75),
            lambda s: s['objects']['cup']['anchors']['base'].__setitem__(0, 99),
            lambda s: s['profiles']['desktop'].update(verticalFovDegrees=44),
            lambda s: s['profiles']['portrait']['matrix'][0].__setitem__(3, 99),
        ):
            snapshot = copy.deepcopy(baseline)
            mutate(snapshot)
            with self.subTest(mutation=mutate), self.assertRaises(StudyError):
                validate_snapshot(data, snapshot)

"""Static support and reserved-space behavior, independent of Blender."""

import copy
import unittest

from study_contract import StudyError
from validate_study import validate_layout, transformed_bounds, rectangle


def fixture():
    from test_study_contract import contract
    data = contract()
    for i, (name, obj) in enumerate(data['objects'].items()):
        z = 0 if name == 'table' else .720 if name == 'tray' else .756
        x = i * .2 - .6
        obj.update(source={'collection': name, 'file': name + '.blend'},
                   bounds={'min': [x, 0, z], 'max': [x + .05, .05, z + .05]},
                   dimensions=[.05, .05, .05], support={'height': z, 'normal': [0, 0, 1]},
                   anchors={'base': [x, 0, z]})
    data['reservations'] = {
        'drainage': {'polygon': rectangle(-1, -.14, 1, -.12), 'margin': .005},
        'caddyLid': {'polygon': rectangle(-.2, .1, -.1, .2), 'margin': .005,
                     'lidDimensions': [.09, .09], 'normal': [0, 0, 1], 'height': .756},
        'kyusuLid': {'polygon': rectangle(.1, .1, .2, .2), 'margin': .005,
                     'lidDimensions': [.07, .07], 'normal': [0, 0, 1], 'height': .756},
        'scoopHome': {'polygon': rectangle(.59, -.01, .66, .06), 'margin': .005},
        'scoopTravel': {'polygon': rectangle(-.1, 0, .15, .09), 'margin': .005,
                        'status': 'candidate-unvalidated'},
    }
    data['supportRegions'] = {'table': rectangle(-1, -.5, 1, .5),
                              'tray': rectangle(-1, -.2, 1, .3)}
    return data


class LayoutTests(unittest.TestCase):
    def test_valid_layout_and_transformed_bounds(self):
        validate_layout(fixture())
        matrix = [[0, -1, 0, 1], [1, 0, 0, 2], [0, 0, 1, .756], [0, 0, 0, 1]]
        bounds = transformed_bounds({'min': [0, 0, 0], 'max': [.1, .2, .3]}, matrix)
        self.assertEqual(bounds['min'], [.8, 2, .756])
        self.assertAlmostEqual(bounds['max'][2], 1.056)

    def test_floating_sunken_and_resized_sources_fail(self):
        for offset in (-.003, .003):
            data = fixture()
            data['objects']['cup']['bounds']['min'][2] += offset
            with self.subTest(offset=offset), self.assertRaisesRegex(StudyError, 'cup.*support'):
                validate_layout(data)
        data = fixture()
        data['objects']['cup']['matrix'][0][0] = .9
        with self.assertRaisesRegex(StudyError, 'cup.*scal'):
            validate_layout(data)

    def test_missing_semantics_and_bad_bounds_fail(self):
        for key in ('source', 'anchors', 'bounds', 'support', 'dimensions'):
            data = fixture()
            del data['objects']['caddy'][key]
            with self.subTest(key=key), self.assertRaisesRegex(StudyError, 'caddy'):
                validate_layout(data)
        data = fixture()
        data['objects']['cup']['bounds']['max'][0] = float('nan')
        with self.assertRaisesRegex(StudyError, 'cup.*bounds'):
            validate_layout(data)

    def test_contact_in_channel_and_outside_support_fail(self):
        data = fixture()
        data['reservations']['drainage']['polygon'] = rectangle(.37, -.01, .47, .06)
        with self.assertRaisesRegex(StudyError, 'cup.*drainage'):
            validate_layout(data)
        data = fixture()
        data['supportRegions']['tray'] = rectangle(-1, -.2, .3, .3)
        with self.assertRaisesRegex(StudyError, 'cup.*support region'):
            validate_layout(data)

    def test_independent_lids_margins_and_full_lid_size(self):
        for mutate, message in (
            (lambda d: d['reservations']['kyusuLid'].update(polygon=rectangle(-.15, .1, -.05, .2)), 'lid.*overlap'),
            (lambda d: d['reservations']['caddyLid'].update(margin=0), 'margin'),
            (lambda d: d['reservations']['caddyLid'].update(lidDimensions=[.11, .09]), 'lid.*size'),
            (lambda d: d['reservations']['caddyLid'].update(normal=[0, 1, 0]), 'normal'),
            (lambda d: d['reservations']['caddyLid'].update(height=.76), 'height'),
            (lambda d: d['reservations']['caddyLid'].update(polygon=rectangle(-.2, -.14, -.1, -.04)), 'drainage'),
            (lambda d: d['reservations']['caddyLid'].update(polygon=rectangle(.2, 0, .3, .1)), 'occupied'),
        ):
            data = fixture()
            mutate(data)
            with self.subTest(message=message), self.assertRaisesRegex(StudyError, message):
                validate_layout(data)

    def test_reservations_missing_nonfinite_or_ambiguous_fail(self):
        for name in fixture()['reservations']:
            data = fixture()
            del data['reservations'][name]
            with self.subTest(name=name), self.assertRaisesRegex(StudyError, name):
                validate_layout(data)
        data = fixture()
        data['reservations']['scoopHome']['polygon'][0][0] = float('inf')
        with self.assertRaisesRegex(StudyError, 'polygon'):
            validate_layout(data)

    def test_geometry_dimension_drift_vessel_overlap_and_scoop_home_fail(self):
        for mutate, message in (
            (lambda d: d['objects']['cup'].update(dimensions=[.06, .05, .05]), 'cup.*dimensions'),
            (lambda d: d['objects']['cup'].update(bounds=copy.deepcopy(d['objects']['kyusu']['bounds'])), 'overlap'),
            (lambda d: d['reservations']['scoopHome'].update(polygon=rectangle(.7, 0, .8, .1)), 'scoop.*home'),
        ):
            data = fixture()
            mutate(data)
            with self.subTest(message=message), self.assertRaisesRegex(StudyError, message):
                validate_layout(data)

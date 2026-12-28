"""A render-state record is mandatory, hash-bound, and rejects scene drift."""

import copy
import unittest

from render_contract import validate_render_snapshot
from study_contract import StudyError


def manifest():
    return {'schemaVersion': 1, 'studySha256': 'a'*64, 'contractSha256': 'b'*64,
            'state': {
                'visibility': {name: {'renderable': True, 'blockers': []} for name in
                               ('table', 'tray', 'kettle', 'caddy', 'kyusu', 'cup', 'scoop')},
                'lights': {'key': {'energy': 160, 'color': [1, .9, .76]}},
                'world': {'strength': .08, 'imageSha256': 'c'*64},
                'materials': {'paper': {'emission': .35}},
                'cameras': {'desktop': {'dof': False}},
                'viewLayers': {'ViewLayer': True}}}


class RenderContractTests(unittest.TestCase):
    def test_valid_baseline(self):
        expected = manifest()
        validate_render_snapshot(expected, copy.deepcopy(expected['state']), 'a'*64, 'b'*64)

    def test_scene_and_contract_binding_is_required(self):
        for study, contract in (('c'*64, 'b'*64), ('a'*64, 'c'*64)):
            with self.subTest(study=study), self.assertRaisesRegex(StudyError, 'binding'):
                validate_render_snapshot(manifest(), manifest()['state'], study, contract)

    def test_all_required_render_visibility_is_enforced(self):
        for name in manifest()['state']['visibility']:
            expected = manifest()
            actual = copy.deepcopy(expected['state'])
            actual['visibility'][name] = {'renderable': False, 'blockers': ['hidden collection']}
            with self.subTest(name=name), self.assertRaisesRegex(StudyError, name):
                validate_render_snapshot(expected, actual, 'a'*64, 'b'*64)

    def test_lighting_world_material_camera_or_layer_drift_is_rejected(self):
        for group in ('lights', 'world', 'materials', 'cameras', 'viewLayers'):
            expected = manifest()
            actual = copy.deepcopy(expected['state'])
            actual[group] = {}
            with self.subTest(group=group), self.assertRaisesRegex(StudyError, group):
                validate_render_snapshot(expected, actual, 'a'*64, 'b'*64)

    def test_missing_manifest_schema_or_visibility_is_rejected(self):
        for expected in ({}, dict(manifest(), schemaVersion=2), dict(manifest(), state={})):
            with self.subTest(expected=expected), self.assertRaises(StudyError):
                validate_render_snapshot(expected, manifest()['state'], 'a'*64, 'b'*64)
        expected = manifest()
        del expected['state']['visibility']['cup']
        with self.assertRaisesRegex(StudyError, 'cup'):
            validate_render_snapshot(expected, manifest()['state'], 'a'*64, 'b'*64)

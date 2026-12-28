"""Real Blender negative regressions. Run separately from pure unittest tests.

Never saves the opened study. Every case starts from a fresh reopen.
"""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import bpy

coverage_tracer = None
if '--coverage' in sys.argv:
    import sysconfig
    import trace
    coverage_tracer = trace.Trace(count=True, trace=False, ignoredirs=[
        sysconfig.get_path('stdlib'), str(Path(bpy.__file__).resolve().parents[2])])
    # Include project module initialization as well as executed function bodies.
    sys.settrace(coverage_tracer.globaltrace)

from study_contract import StudyError, sha256
from verify_responsive import verify_responsive


def run(asset_root, output):
    study = Path(bpy.data.filepath).resolve()
    digest = sha256(study)
    cases = {
        'baseline': lambda: None,
        'hidden-cup': lambda: setattr(bpy.data.objects['STUDY_cup'], 'hide_render', True),
        'hidden-scoop-bowl': lambda: setattr(bpy.data.objects['scoop_bowl'], 'hide_render', True),
        'hidden-furnishings': lambda: setattr(bpy.data.collections['Furnishings'], 'hide_render', True),
        'excluded-furnishings': lambda: setattr(bpy.context.view_layer.layer_collection.children['Furnishings'], 'exclude', True),
        'holdout-furnishings': lambda: setattr(bpy.context.view_layer.layer_collection.children['Furnishings'], 'holdout', True),
        'cup-camera-invisible': lambda: setattr(bpy.data.objects['STUDY_cup'], 'visible_camera', False),
        'key-energy': lambda: setattr(bpy.data.objects['window_key'].data, 'energy', 0),
        'key-color': lambda: setattr(bpy.data.objects['window_key'].data, 'color', (0, 1, 0)),
        'key-transform': lambda: setattr(bpy.data.objects['window_key'], 'location', (0, 0, 5)),
        'hidden-lights-collection': lambda: setattr(bpy.data.collections['Provisional lights'], 'hide_render', True),
        'excluded-lights-collection': lambda: setattr(bpy.context.view_layer.layer_collection.children['Provisional lights'], 'exclude', True),
        'hdr-strength': lambda: setattr(bpy.context.scene.world.node_tree.nodes['Background'].inputs['Strength'], 'default_value', 0),
        'paper-emission': lambda: setattr(bpy.data.materials['Room | diffuse paper'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', 0),
        'room-material-assignment': lambda: bpy.data.objects['rear_plaster'].data.materials.__setitem__(0, bpy.data.materials['Room | warm floor']),
    }
    results = []
    for name, mutate in cases.items():
        bpy.ops.wm.open_mainfile(filepath=str(study))
        mutate()
        try:
            verify_responsive(asset_root, output / name, None)
            observed, error = 'passed', None
        except StudyError as failure:
            observed, error = 'rejected', str(failure)
        expected = 'passed' if name == 'baseline' else 'rejected'
        results.append({'case': name, 'expected': expected, 'observed': observed,
                        'ok': expected == observed, 'error': error})
    summary = {'blenderVersion': bpy.app.version_string, 'cases': results,
               'passed': sum(case['ok'] for case in results), 'total': len(results),
               'studyUnchanged': sha256(study) == digest}
    output.mkdir(parents=True, exist_ok=True)
    with (output / 'regression-summary.json').open('x') as stream:
        json.dump(summary, stream, indent=2)
        stream.write('\n')
    print(json.dumps(summary))
    if not all(case['ok'] for case in results) or not summary['studyUnchanged']:
        raise RuntimeError('Blender regressions failed; inspect regression-summary.json')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asset-root', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--coverage', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    if args.coverage:
        try:
            run(args.asset_root.resolve(), args.output_dir.resolve())
        finally:
            sys.settrace(None)
            coverage_tracer.results().write_results(show_missing=True, summary=True,
                                                    coverdir=str(Path(__file__).resolve().parents[1] / 'evidence/coverage'))
    else:
        run(args.asset_root.resolve(), args.output_dir.resolve())

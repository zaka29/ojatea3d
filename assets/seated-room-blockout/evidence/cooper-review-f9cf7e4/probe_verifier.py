"""Read-only review probes: change isolated in-memory state, never save study.

Open the revision 3 .blend in fresh background Blender, then run this script
with --asset-root and a new --output-dir. Expected review behavior: reject
hidden required objects and changed provisional illumination.
"""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import bpy

from study_contract import sha256
from verify_responsive import verify_responsive


def probe(asset_root, output):
    study = Path(bpy.data.filepath).resolve()
    before = sha256(study)
    results = []
    for case in ('baseline', 'hidden-cup', 'changed-lighting'):
        bpy.ops.wm.open_mainfile(filepath=str(study))
        if case == 'hidden-cup':
            bpy.data.objects['STUDY_cup'].hide_render = True
        elif case == 'changed-lighting':
            bpy.data.objects['window_key'].data.energy = 0
            bpy.data.objects['gentle_fill'].data.energy = 0
            bpy.context.scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
        try:
            verify_responsive(asset_root, output / case, None)
            status, detail = 'passed', None
        except Exception as error:
            status, detail = 'rejected', str(error)
        results.append({'case': case, 'expected': 'passed' if case == 'baseline' else 'rejected',
                        'actual': status, 'detail': detail})
    summary = {'reviewedHead': 'f9cf7e4', 'blenderVersion': bpy.app.version_string,
               'probeMethod': 'isolated in-memory changes; original study never saved',
               'originalStudyUnchanged': sha256(study) == before,
               'studySha256': before, 'results': results}
    output.mkdir(parents=True, exist_ok=True)
    with (output / 'probe-summary.json').open('x') as stream:
        json.dump(summary, stream, indent=2)
        stream.write('\n')
    print(json.dumps(summary))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asset-root', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    probe(args.asset_root.resolve(), args.output_dir.resolve())

"""Record the existing accepted baseline's state without saving the study.

Requires the local acceptance record to pin the exact scene and contract bytes.
Fresh builds generate this manifest directly and do not use this migration.
"""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy

from build_study import write_json
from preflight import WORKSPACE
from render_state import render_manifest
from study_contract import guard_output, require, sha256


def record():
    require(bpy.app.background, 'requires isolated background Blender')
    study = Path(bpy.data.filepath).resolve()
    contract = study.parent / 'layout-contract.json'
    acceptance = json.loads((study.parent / 'handoff-acceptance.json').read_text())
    require(sha256(study) == acceptance['studySha256'] and sha256(contract) == acceptance['contractSha256'],
            'acceptance binding mismatch; refusing to bless changed artifacts')
    output = study.parent / 'render-state.json'
    guard_output(output, WORKSPACE, [study, contract], background=True)
    write_json(output, render_manifest(bpy.context.scene, study, contract))
    print(json.dumps({'renderState': str(output), 'studyUnchanged': sha256(study) == acceptance['studySha256']}))


if __name__ == '__main__':
    record()

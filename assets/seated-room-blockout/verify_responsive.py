"""Fresh saved-scene verification of physical cameras, native PNGs and rebuild.

Run in background Blender with the revision's study file already opened.
"""

import argparse
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from build_study import write_json
from preflight import HERE, WORKSPACE
from responsive import compare_rebuild_inputs, physical_digest, png_size, project_point, validate_views
from study_contract import collect_inputs, guard_output, require, sha256
from validate_study import compare_values
from verify_study import verify


def verify_responsive(asset_root, output, comparison, allow_authoring_update=False):
    require(bpy.app.background, 'requires fresh background Blender')
    study = Path(bpy.data.filepath).resolve()
    root = study.parent
    data = json.loads((root / 'layout-contract.json').read_text())
    guard_output(output / 'responsive-report.json', WORKSPACE, [study], background=True)
    verify(asset_root, output / 'geometry', False)
    scene = bpy.context.scene
    expected = data['profiles']['desktop']['render']
    actual = {'engine': scene.render.engine, 'samples': scene.cycles.samples,
              'device': scene.cycles.device, 'denoise': scene.cycles.use_denoising,
              'viewTransform': scene.view_settings.view_transform, 'look': scene.view_settings.look,
              'exposure': scene.view_settings.exposure, 'gamma': scene.view_settings.gamma,
              'transparent': scene.render.film_transparent}
    compare_values(expected, actual, 'saved render settings')
    require(scene.camera.name == 'CAMERA_desktop', 'saved default camera drift')
    require(scene.render.pixel_aspect_x == scene.render.pixel_aspect_y == 1, 'pixel aspect drift')
    require([scene.render.resolution_x, scene.render.resolution_y] == [1440, 900]
            and scene.render.resolution_percentage == 100, 'saved native dimensions drift')
    differences = []
    for name, profile in data['profiles'].items():
        camera = bpy.data.objects['CAMERA_' + name]
        scene.render.resolution_x, scene.render.resolution_y = profile['size']
        for semantic, obj in data['objects'].items():
            for point in product(*zip(obj['bounds']['min'], obj['bounds']['max'])):
                native = world_to_camera_view(scene, camera, Vector(point))
                analytic = project_point(point, profile)
                error = max(abs(native.x * profile['size'][0] - analytic[0]),
                            abs((1-native.y) * profile['size'][1] - analytic[1]))
                require(error < .002, f'{name}.{semantic}: Blender/projection disagreement {error} px')
                differences.append(error)
    for evidence in data['evidence']['previews'].values():
        path = root / evidence['path']
        png_size(path, evidence['size'])
        require(sha256(path) == evidence['sha256'], f'preview digest changed: {path.name}')
        if 'cleanPath' in evidence:
            clean = root / evidence['cleanPath']
            png_size(clean, evidence['size'])
            require(sha256(clean) == evidence['cleanSha256'], f'clean preview digest changed: {clean.name}')
    rebuild = 'not-requested'
    if comparison:
        other = json.loads((comparison / 'layout-contract.json').read_text())
        for key in ('objects', 'profiles', 'room', 'reservations', 'overlays', 'coordinates'):
            compare_values(data[key], other[key], 'fresh build.' + key)
        provenance = compare_rebuild_inputs(data['inputs'], other['inputs'], allow_authoring_update=allow_authoring_update)
        if allow_authoring_update:
            hashes = other['inputs'].get('authoringHashes', {})
            require(bool(hashes), 'fresh build: missing current authoring hashes')
            actual_hashes = collect_inputs(HERE, list(hashes))
            for name, digest in hashes.items():
                require(actual_hashes[name]['sha256'] == digest, f'fresh build: current authoring hash differs for {name}')
        require(physical_digest(data) == physical_digest(other), 'fresh rebuild physical digest differs')
        for item in other['evidence']['previews'].values():
            png_size(comparison / item['path'], item['size'])
        rebuild = {'status': 'passed', 'physicalDigest': physical_digest(data),
                   'contractComparison': 'physical fields/source inputs agree; canonical physical digest identical',
                   'authoringProvenance': provenance,
                   'renderPixelIdentity': 'not-required'}
    report = {'status': 'passed', 'layoutRevision': data['layoutRevision'],
              'studySha256': sha256(study), 'contractSha256': sha256(root / 'layout-contract.json'),
              'physicalDigest': physical_digest(data), 'visibility': validate_views(data),
              'independentProjection': {'cornersCompared': len(differences), 'maximumPixelError': max(differences), 'tolerancePixels': .002},
              'savedRenderSettings': actual, 'nativePreviewDimensionsAndDigests': 'passed',
              'freshRebuild': rebuild, 'geometryReport': 'geometry/reopen-report.json',
              'manualApproval': 'pending', 'limits': ['No runtime calibration', 'No continuous motion/reach validation',
              'Small portrait vessels require native-size visual review', 'Blender API coverage unmeasured'],
              'blenderVersion': bpy.app.version_string, 'exportChecks': 'not-applicable; no GLB'}
    write_json(output / 'responsive-report.json', report)
    print(json.dumps({'status': 'passed', 'maximumPixelError': max(differences),
                      'freshRebuild': rebuild, 'output': str(output)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asset-root', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--compare-build', type=Path)
    parser.add_argument('--allow-authoring-update', action='store_true',
                        help='Explicitly allow newer authoring code while requiring identical physical data and pinned source inputs; verify rebuilt code hashes against current files.')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    verify_responsive(args.asset_root.resolve(), args.output_dir.resolve(),
                      args.compare_build.resolve() if args.compare_build else None, args.allow_authoring_update)

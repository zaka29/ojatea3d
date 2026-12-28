"""Fresh Phase 3 rebuild from pinned sources in isolated background Blender.

Never overwrites Phase 2. Specify a NEW --output-dir within this worktree.
"""

import argparse
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
from mathutils import Matrix

from annotate import annotate_profile, composition_sheet
from build_study import bounds_of, build, write_json
from preflight import HERE, WORKSPACE
from raster import read_png, write_png
from render_state import render_manifest
from responsive import canonical_digest, physical_digest, png_size, solve_profiles, validate_views
from study_contract import guard_output, require, sha256, verify_inputs
from validate_study import compare_values, validate_layout


def apply_profile(scene, name, profile):
    obj = bpy.data.objects['CAMERA_' + name]
    obj.matrix_world = Matrix(profile['matrix'])
    obj.data.type = 'PERSP'
    obj.data.sensor_fit = 'VERTICAL'
    obj.data.sensor_height = profile['sensorHeight']
    obj.data.lens = profile['lensMillimetres']
    obj.data.clip_start, obj.data.clip_end = profile['near'], profile['far']
    obj.data['nativeSize'] = profile['size']
    settings = profile['render']
    scene.camera = obj
    scene.render.engine = settings['engine']
    scene.cycles.device = settings['device']
    scene.cycles.samples = settings['samples']
    scene.cycles.use_denoising = settings['denoise']
    scene.view_settings.view_transform = settings['viewTransform']
    scene.view_settings.look = settings['look']
    scene.view_settings.exposure = settings['exposure']
    scene.view_settings.gamma = settings['gamma']
    scene.render.film_transparent = settings['transparent']
    scene.render.resolution_x, scene.render.resolution_y = profile['size']
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    bpy.context.view_layer.update()
    return obj


def author(asset_root, output):
    require(bpy.app.background, 'requires isolated background Blender')
    require(not output.exists(), 'output directory exists; choose a fresh revision')
    guard_output(output / 'seated-room-study.blend', WORKSPACE, [], background=True)
    build(asset_root, output / 'foundation')
    data = json.loads((output / 'foundation/layout-contract.json').read_text())
    previous = json.loads((HERE / 'layout-contract.json').read_text())
    compare_values(previous['objects'], data['objects'], 'Phase 2 source object preservation')
    data['layoutRevision'] = 3
    data['status'] = 'phase-3-review-candidate; stabilization-pending-user-review'
    solve_profiles(data)
    scene = bpy.context.scene
    # The wider cameras expose the old provisional shell edges. Extend only
    # local architecture; every source furnishing and physical placement stays fixed.
    for name in ('rear_plaster', 'left_wall_high', 'rear_post_-1.58', 'rear_post_1.58', 'room_floor'):
        obj = bpy.data.objects[name]
        for vertex in obj.data.vertices:
            if name in ('rear_plaster', 'room_floor') and abs(abs(vertex.co.x) - 2) < .001:
                vertex.co.x = 3 if vertex.co.x > 0 else -3
            if name != 'room_floor' and abs(vertex.co.z - 2.6) < .001:
                vertex.co.z = 3.4
            if name == 'room_floor' and abs(vertex.co.y + 2.5) < .001:
                vertex.co.y = -4
        obj.data.update()
    bpy.context.view_layer.update()
    shell = bpy.data.collections['Room shell']
    data['room']['bounds'] = bounds_of(shell.objects)
    data['room']['nodes'] = {obj.name: {'matrix': [list(row) for row in obj.matrix_world],
                                       'bounds': bounds_of([obj])} for obj in shell.objects}
    data['room']['revisionChanges'] = 'Extended rear wall/floor width, upper plaster/posts to 3.4 m and floor front to Y=-4 m for camera coverage. Window, timber focal framing and all furnishings unchanged.'
    for name, profile in data['profiles'].items():
        obj = apply_profile(scene, name, profile)
        # Serialize actual Blender-stored precision rather than nominal values.
        profile['matrix'] = [list(row) for row in obj.matrix_world]
        q = obj.matrix_world.to_quaternion()
        profile['quaternion'] = [q.x, q.y, q.z, q.w]
        profile['lensMillimetres'] = obj.data.lens
        profile['verticalFovDegrees'] = math.degrees(2 * math.atan(obj.data.sensor_height / (2 * obj.data.lens)))
    data['visibility'] = validate_views(data)
    for records in data['visibility'].values():
        for record in records.values():
            record['manualOcclusionObservation'] = 'pending native-size visual review'
    data['inputs']['files'] = json.loads((HERE / 'input-manifest.json').read_text())['files']
    data['inputs']['authoringHashes'] = {name: sha256(HERE / name) for name in (
        'build_study.py', 'inspect_sources.py', 'preflight.py', 'study_contract.py',
        'validate_study.py', 'responsive.py', 'raster.py', 'annotate.py', 'build_responsive.py',
        'render_contract.py', 'render_state.py')}
    data['inputs']['phase2ContractSha256'] = sha256(HERE / 'layout-contract.json')
    data['inputs']['cameraIntentSha256'] = sha256(HERE / 'camera-reference.json')
    data['room']['render'] = data['profiles']['desktop']['render']
    previews = output / 'previews'
    previews.mkdir()
    evidence = {}
    for name, profile in data['profiles'].items():
        apply_profile(scene, name, profile)
        width, height = profile['size']
        clean = previews / f'{name}-{width}x{height}-clean.png'
        scene.render.filepath = str(clean)
        bpy.ops.render.render(write_still=True)
        png_size(clean, profile['size'])
        _, _, pixels = read_png(clean)
        annotated = annotate_profile(data, name, pixels)
        target = previews / f'{name}-{width}x{height}.png'
        write_png(target, width, height, annotated.pixels)
        png_size(target, profile['size'])
        evidence[name] = {'path': str(target.relative_to(output)), 'size': profile['size'],
                           'sha256': sha256(target), 'cleanPath': str(clean.relative_to(output)),
                           'cleanSha256': sha256(clean)}
    composition_sheet(data, previews)
    evidence['contactSheet'] = {'path': 'previews/composition-contact-sheet.png',
                                'size': [1902, 1024], 'sha256': sha256(previews / 'composition-contact-sheet.png')}
    data['evidence'] = {'previews': evidence, 'verificationReport': 'validation-report.json',
                        'manualApproval': 'pending', 'motionClearance': 'not-validated',
                        'runtimeCalibration': 'not-calibrated', 'exportChecks': 'not-applicable; no GLB'}
    validate_layout(data)
    validate_views(data)
    apply_profile(scene, 'desktop', data['profiles']['desktop'])
    scene.render.filepath = '//previews/desktop-1440x900-clean.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(output / 'seated-room-study.blend'), relative_remap=True)
    write_json(output / 'layout-contract.json', data)
    write_json(output / 'render-state.json', render_manifest(scene, output / 'seated-room-study.blend', output / 'layout-contract.json'))
    write_json(output / 'input-manifest.json', json.loads((HERE / 'input-manifest.json').read_text()))
    report = {'staticLayout': validate_layout(data), 'visibility': validate_views(data),
              'contractSha256': sha256(output / 'layout-contract.json'),
              'canonicalContractDigest': canonical_digest(data),
              'physicalDigest': physical_digest(data),
              'studySha256': sha256(output / 'seated-room-study.blend'),
              'nativePreviews': evidence, 'sourceIntegrity': 'passed; 22 pinned files',
              'manualVerification': 'pending', 'freshReopen': 'pending',
              'coverage': 'measure pure modules separately; Blender API paths uninstrumented',
              'exportChecks': 'not-applicable; no GLB'}
    verify_inputs(asset_root, data['inputs']['files'])
    write_json(output / 'validation-report.json', report)
    print(json.dumps({'status': 'passed', 'layoutRevision': data['layoutRevision'], 'output': str(output),
                      'contractSha256': report['contractSha256']}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asset-root', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    author(args.asset_root.resolve(), args.output_dir.resolve())

"""Reopen a saved study in fresh background Blender; inspect without saving it.

Pass --asset-root CHECKOUT --output-dir NEW_DIRECTORY after Blender's --.
The opened file must be the study being verified. Optional --render writes
three inspection views, separate from Phase 3 responsive acceptance previews.
"""

import argparse
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
from mathutils import Vector

from build_study import COLLECTIONS, aim, bounds_of, material, write_json
from inspect_sources import source_matrix
from preflight import HERE, WORKSPACE
from render_state import verify_render_state
from study_contract import guard_output, require, sha256, verify_inputs
from validate_study import compare_values, validate_layout, validate_snapshot


def instance_bounds(name, graph):
    points = [entry.matrix_world @ Vector(corner) for entry in graph.object_instances
              if entry.is_instance and entry.parent and entry.parent.original.name == 'STUDY_' + name
              and entry.object.type == 'MESH' for corner in entry.object.bound_box]
    require(bool(points), f'{name}: no evaluated instance meshes')
    return {'min': [min(p[i] for p in points) for i in range(3)],
            'max': [max(p[i] for p in points) for i in range(3)]}


def verify(asset_root, output, render):
    require(bpy.app.background, 'Verification requires isolated background Blender')
    study = Path(bpy.data.filepath).resolve()
    contract_path = study.parent / 'layout-contract.json'
    data = json.loads(contract_path.read_text())
    render_check = verify_render_state(bpy.context.scene, study, contract_path)
    manifest = json.loads((HERE / 'input-manifest.json').read_text())
    spec = json.loads((HERE / 'input-spec.json').read_text())
    verify_inputs(asset_root, manifest['files'])
    destinations = ['reopen-report.json'] + (['inspection-seated.png', 'inspection-top.png', 'inspection-room.png'] if render else [])
    for name in destinations:
        guard_output(output / name, WORKSPACE, [study, contract_path], background=True)
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    objects = {}
    for name, expected in data['objects'].items():
        if name == 'scoop':
            root = bpy.data.objects['scoop_root']
            bounds = bounds_of(root.children)
            source = {'file': 'build_study.py', 'collection': 'Scoop blockout'}
            anchors = {o.name.removeprefix('scoop_anchor_'): list(o.matrix_world.translation)
                       for o in root.children if o.type == 'EMPTY'}
        else:
            root = bpy.data.objects['STUDY_' + name]
            collection = root.instance_collection
            require(collection and collection.library, f'{name}: source is no longer linked')
            require(Path(bpy.path.abspath(collection.library.filepath)).resolve() ==
                    (asset_root / spec['assets'][name]['file']).resolve(), f'{name}: wrong source library')
            source = dict(spec['assets'][name], semanticAlias='teabox' if name == 'caddy' else name)
            source['collection'] = collection.name
            bounds = instance_bounds(name, graph)
            # Compare the actual linked hierarchy anchor matrices, not only the pinned inventory.
            anchors = {node: list((root.matrix_world @ source_matrix(
                       next(o for o in collection.all_objects if o.name == node))).translation)
                       for node in expected['anchors']}
        objects[name] = {'matrix': [list(row) for row in root.matrix_world], 'bounds': bounds,
                         'dimensions': [b-a for a, b in zip(bounds['min'], bounds['max'])],
                         'source': source, 'anchors': anchors}
    missing = [lib.filepath for lib in bpy.data.libraries
               if not Path(bpy.path.abspath(lib.filepath)).is_file()]
    for image in bpy.data.images:
        if image.source == 'FILE' and not (image.packed_file or image.packed_files):
            if not Path(bpy.path.abspath(image.filepath, library=image.library)).is_file():
                missing.append(image.filepath)
    profiles = {}
    for name in data['profiles']:
        obj = bpy.data.objects['CAMERA_' + name]
        camera = obj.data
        q = obj.matrix_world.to_quaternion()
        require(camera.sensor_fit == 'VERTICAL', f'{name}: unsupported camera sensor fit')
        profiles[name] = {'matrix': [list(row) for row in obj.matrix_world],
                          'quaternion': [q.x, q.y, q.z, q.w],
                          'verticalFovDegrees': math.degrees(2 * math.atan(camera.sensor_height / (2 * camera.lens))),
                          'near': camera.clip_start, 'far': camera.clip_end,
                          'size': list(camera['nativeSize']), 'projection': 'perspective' if camera.type == 'PERSP' else camera.type}
    editable = all(bpy.data.collections.get(name) and bpy.data.collections[name].library is None
                   for name in COLLECTIONS)
    snapshot = {'unitScale': scene.unit_settings.scale_length, 'missingResources': missing,
                'collectionsEditable': editable, 'objects': objects, 'profiles': profiles}
    result = validate_snapshot(data, snapshot)
    static = validate_layout(data)
    shell = bpy.data.collections['Room shell']
    compare_values(data['room']['bounds'], bounds_of(shell.objects), 'reopen.room.bounds')
    for name, record in data['room']['nodes'].items():
        obj = bpy.data.objects[name]
        compare_values(record, {'matrix': [list(row) for row in obj.matrix_world],
                                'bounds': bounds_of([obj])}, 'reopen.room.' + name)
    verify_inputs(asset_root, manifest['files'])
    output.mkdir(parents=True, exist_ok=True)
    report = {'reopen': result, 'staticLayout': static, 'sourceIntegrity': 'passed',
              'sourceFilesChecked': len(manifest['files']), 'blenderVersion': bpy.app.version_string,
              'studySha256': sha256(study), 'contractSha256': sha256(contract_path),
              'snapshot': snapshot, 'renderState': render_check, 'exportChecks': 'not-applicable; no GLB',
              'renderedViews': destinations[1:], 'manualVerification': 'pending',
              'limits': ['Blender adapter coverage unmeasured', 'No motion or reach validation',
                         'Phase 3 responsive previews and overlay checks pending']}
    if render:
        scene.render.image_settings.file_format = 'PNG'
        scene.render.resolution_x, scene.render.resolution_y = 1200, 750
        scene.render.resolution_percentage = 100
        scene.render.filepath = str(output / 'inspection-seated.png')
        bpy.ops.render.render(write_still=True)
        camera_data = bpy.data.cameras.new('inspection_camera')
        camera = bpy.data.objects.new('inspection_camera', camera_data)
        scene.collection.objects.link(camera)
        scene.camera = camera
        camera.location = (0, -.025, 2.5)
        aim(camera, (0, -.025, .756))
        camera_data.type = 'ORTHO'
        camera_data.ortho_scale = 1.02
        guide_colors = {'drainage': (.65, .025, .015), 'caddyLid': (.025, .4, .6),
                        'kyusuLid': (.025, .4, .6), 'scoopHome': (.08, .5, .08)}
        for name, color in guide_colors.items():
            obj = bpy.data.objects['GUIDE_' + name]
            obj.hide_render = False
            obj.data.bevel_depth = .0007
            obj.data.materials.append(material('Guide | ' + name, color))
        scene.render.filepath = str(output / 'inspection-top.png')
        bpy.ops.render.render(write_still=True)
        for name in guide_colors:
            bpy.data.objects['GUIDE_' + name].hide_render = True
        camera_data.type = 'PERSP'
        camera_data.lens = 30
        camera.location = (1.5, -2.6, 1.7)
        aim(camera, (-.3, .15, 1.0))
        scene.render.filepath = str(output / 'inspection-room.png')
        bpy.ops.render.render(write_still=True)
    write_json(output / 'reopen-report.json', report)
    print(json.dumps({'reopen': result, 'staticLayout': static, 'missingResources': missing,
                      'output': str(output)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asset-root', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    parser.add_argument('--render', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    verify(args.asset_root.resolve(), args.output_dir.resolve(), args.render)

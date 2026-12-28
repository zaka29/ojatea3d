"""Author Phase 2 in fresh background Blender; never run against the live UI.

blender --background --factory-startup --python-exit-code 1 --python build_study.py
  -- --asset-root CHECKOUT --output-dir NEW_DIRECTORY
"""

import argparse
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy
from mathutils import Matrix, Vector

from inspect_sources import inspect, source_matrix
from preflight import HERE, WORKSPACE, git
from render_state import render_manifest
from study_contract import guard_output, require, sha256, validate_inventory, verify_inputs
from validate_study import rectangle, validate_layout


COLLECTIONS = ('Furnishings', 'Room shell', 'Scoop blockout', 'Reservation guides',
               'Study cameras', 'Provisional lights')


def bounds_of(objects, matrix=None):
    matrix = matrix if matrix is not None else Matrix.Identity(4)
    graph = bpy.context.evaluated_depsgraph_get()
    points = [matrix @ source_matrix(obj) @ Vector(corner)
              for obj in objects if obj.type == 'MESH'
              for corner in obj.evaluated_get(graph).bound_box]
    require(bool(points), 'No evaluated geometry for bounds')
    return {'min': [min(p[i] for p in points) for i in range(3)],
            'max': [max(p[i] for p in points) for i in range(3)]}


def material(name, color, roughness=.8):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes['Principled BSDF']
    node.inputs['Base Color'].default_value = (*color, 1)
    node.inputs['Roughness'].default_value = roughness
    return mat


def box(name, low, high, collection, mat):
    vertices = [(x, y, z) for z in (low[2], high[2])
                for y in (low[1], high[1]) for x in (low[0], high[0])]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4),
                                     (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    mesh.materials.append(mat)
    return obj


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def write_json(path, data):
    with path.open('x') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write('\n')


def make_scoop(collection):
    """A 120×24 mm shallow half-cylinder bowl with flat handle; editable meshes."""
    bamboo = material('Scoop | pale bamboo study', (.62, .44, .22), .6)
    root = bpy.data.objects.new('scoop_root', None)
    collection.objects.link(root)
    # Hollow curved trough: bowl X -60..-15 mm, handle X -15..60 mm.
    vertices = []
    segments = 16
    for x in (-.060, -.015):
        for radius in (.012, .0105):
            for i in range(segments + 1):
                angle = math.pi * i / segments
                vertices.append((x, radius * math.cos(angle), .012 - radius * math.sin(angle)))
    faces = []
    stride = segments + 1
    for side in range(2):
        for i in range(segments):
            a = side * stride + i
            faces.append((a, a + 1, a + 1 + 2 * stride, a + 2 * stride))
    for end in (0, 2 * stride):
        for i in range(segments):
            faces.append((end + i, end + i + 1, end + stride + i + 1, end + stride + i))
    for i in (0, segments):
        faces.append((i, i + stride, i + 3 * stride, i + 2 * stride))
    mesh = bpy.data.meshes.new('scoop_bowl_mesh')
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    bowl = bpy.data.objects.new('scoop_bowl', mesh)
    collection.objects.link(bowl)
    mesh.materials.append(bamboo)
    handle = box('scoop_handle', (-.015, -.006, .002), (.060, .006, .005), collection, bamboo)
    for obj in (bowl, handle):
        obj.parent = root
    root.location = (.0075, -.0975, .756)
    for name, point in {'base': [-.0375, 0, 0], 'grip': [.035, 0, .005],
                         'bowl': [-.0375, 0, .006], 'deposit': [-.060, 0, .012]}.items():
        anchor = bpy.data.objects.new('scoop_anchor_' + name, None)
        collection.objects.link(anchor)
        anchor.parent = root
        anchor.location = point
        anchor.empty_display_size = .006
    return root


def build(asset_root, output):
    require(bpy.app.background, 'Authoring requires isolated background Blender')
    manifest = json.loads((HERE / 'input-manifest.json').read_text())
    spec = json.loads((HERE / 'input-spec.json').read_text())
    require(git(asset_root, 'rev-parse', 'HEAD') == spec['commit'], 'furnishing source commit drift')
    require(git(asset_root, 'branch', '--show-current') == spec['branch'], 'furnishing source branch drift')
    verify_inputs(asset_root, manifest['files'])
    destinations = ['seated-room-study.blend', 'layout-contract.json', 'validation-report.json', 'render-state.json']
    for name in destinations:
        guard_output(output / name, WORKSPACE, [asset_root / p for p in manifest['files']], background=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'OjaTea | Seated room static blockout'
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1
    inventory = inspect(asset_root, spec)
    validate_inventory(inventory, spec['assets'])
    for obj in list(scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    collections = {}
    for name in COLLECTIONS:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
        collections[name] = col
    placements = {'table': (0, 0, 0), 'tray': (0, -.025, .720),
                  'kettle': (-.245, .085, .756), 'caddy': (-.025, .110, .756),
                  'kyusu': (.120, .055, .756), 'cup': (.310, .100, .756)}
    objects = {}
    lids = {}
    for name, source in spec['assets'].items():
        col = next(c for c in bpy.data.collections if c.name == source['collection'] and c.library)
        instance = bpy.data.objects.new('STUDY_' + name, None)
        instance.instance_type = 'COLLECTION'
        instance.instance_collection = col
        instance.location = placements[name]
        collections['Furnishings'].objects.link(instance)
        bpy.context.view_layer.update()
        matrix = instance.matrix_world.copy()
        bounds = bounds_of(col.all_objects, matrix)
        objects[name] = {'frame': 'world', 'matrix': [list(row) for row in matrix],
                         'source': dict(source, semanticAlias='teabox' if name == 'caddy' else name),
                         'bounds': bounds, 'dimensions': [b-a for a, b in zip(bounds['min'], bounds['max'])],
                         'support': {'height': placements[name][2], 'normal': [0, 0, 1]},
                         'anchors': {node: list((matrix @ Matrix(value['matrix'])).translation)
                                     for node, value in inventory['assets'][name]['anchors'].items()}}
        if name in ('caddy', 'kyusu'):
            lid = next(o for o in col.all_objects if o.name == ('teabox_lid' if name == 'caddy' else 'kyusu_lid'))
            bounds = bounds_of(lid.children_recursive)
            lids[name] = {'bounds': bounds, 'dimensions': [bounds['max'][i] - bounds['min'][i] for i in (0, 1)],
                          'sourceNode': lid.name}
    scoop = make_scoop(collections['Scoop blockout'])
    bpy.context.view_layer.update()
    bounds = bounds_of([o for o in scoop.children if o.type == 'MESH'])
    objects['scoop'] = {'frame': 'world', 'matrix': [list(row) for row in scoop.matrix_world],
                        'source': {'file': 'build_study.py', 'collection': 'Scoop blockout'},
                        'bounds': bounds, 'dimensions': [b-a for a, b in zip(bounds['min'], bounds['max'])],
                        'support': {'height': .756, 'normal': [0, 0, 1]},
                        'anchors': {o.name.removeprefix('scoop_anchor_'): list(o.matrix_world.translation)
                                    for o in scoop.children if o.type == 'EMPTY'}}
    opening_sizes = {}
    for name, anchor in (('caddy', 'teabox_anchor_opening'), ('kyusu', 'anchor_opening')):
        radius = inventory['assets'][name]['anchors'][anchor]['properties']['radius_m']
        require(.024 + .010 < 2 * radius, f'scoop bowl too wide for {name} opening')
        opening_sizes[name] = {'openingDiameter': 2 * radius, 'bowlWidth': .024,
                               'diametralMargin': 2 * radius - .024}
    reservations = {
        'drainage': {'polygon': rectangle(-.3675, -.132, .3675, -.122), 'margin': .005,
                     'source': 'tray_anchor_channel Y=-.102 + tray Y=-.025; source cutter 735x10 mm',
                     'sourceFrame': 'tray-local', 'worldMatrix': objects['tray']['matrix']},
        'scoopHome': {'polygon': rectangle(-.058, -.112, .073, -.083), 'margin': .002},
        'scoopTravel': {'polygon': rectangle(-.070, -.110, .170, .155), 'margin': .005,
                        'heightRange': [.91, 1.06], 'status': 'candidate-unvalidated'},
        'vesselMovement': {'polygon': rectangle(-.35, -.10, .37, .17), 'margin': .005,
                           'heightRange': [.756, 1.15], 'status': 'candidate-unvalidated'},
    }
    for name, centre in (('caddy', (-.128, -.052)), ('kyusu', (.310, -.030))):
        size = lids[name]['dimensions']
        margin = .004
        dx, dy = [v / 2 + margin for v in size]
        reservations[name + 'Lid'] = {'polygon': rectangle(centre[0]-dx, centre[1]-dy, centre[0]+dx, centre[1]+dy),
                                      'margin': margin, 'normal': [0, 0, 1], 'height': .756,
                                      'lidDimensions': size, 'measuredLid': lids[name],
                                      'frame': 'world', 'status': 'static-reservation-unvalidated-pose'}
    plaster = material('Room | warm plaster', (.58, .51, .40))
    paper = material('Room | diffuse paper', (.78, .71, .57))
    timber = material('Room | dark timber', (.052, .034, .022))
    floor = material('Room | warm floor', (.20, .15, .10))
    shell = collections['Room shell']
    box('room_floor', (-2, -2.5, -.06), (2, 2, -.002), shell, floor)
    box('rear_plaster', (-2, 1.45, 0), (2, 1.52, 2.6), shell, plaster)
    # Window on the seated viewer's left/front side; diffuse luminous paper.
    box('left_wall_low', (-1.65, -1.6, 0), (-1.58, 1.45, 1.0), shell, plaster)
    box('left_wall_high', (-1.65, -1.6, 2.2), (-1.58, 1.45, 2.6), shell, plaster)
    box('left_wall_rear', (-1.65, .35, 1), (-1.58, 1.45, 2.2), shell, plaster)
    window = box('diffuse_paper_window', (-1.635, -1.55, 1.0), (-1.625, .35, 2.2), shell, paper)
    paper.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (.8, .73, .6, 1)
    paper.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .35
    for y in (-1.55, -.92, -.28, .35):
        box(f'window_mullion_{y}', (-1.60, y-.018, .98), (-1.56, y+.018, 2.22), shell, timber)
    for z in (1, 1.6, 2.2):
        box(f'window_rail_{z}', (-1.60, -1.57, z-.018), (-1.56, .37, z+.018), shell, timber)
    for x in (-1.58, 1.58):
        box(f'rear_post_{x}', (x-.04, 1.39, 0), (x+.04, 1.46, 2.6), shell, timber)
    box('rear_crossbeam', (-1.62, 1.38, 2.15), (1.62, 1.46, 2.23), shell, timber)
    guides = collections['Reservation guides']
    for name, reservation in reservations.items():
        curve = bpy.data.curves.new(name, 'CURVE')
        curve.dimensions = '3D'
        spline = curve.splines.new('POLY')
        spline.points.add(3)
        for point, xy in zip(spline.points, reservation['polygon']):
            point.co = (*xy, .758, 1)
        spline.use_cyclic_u = True
        obj = bpy.data.objects.new('GUIDE_' + name, curve)
        guides.objects.link(obj)
        obj.hide_render = True
        obj['status'] = reservation.get('status', 'static footprint')
    lights = collections['Provisional lights']
    light_records = []
    for name, position, watts, size, color in (
        ('window_key', (-1.45, -.65, 1.75), 160, 1.4, (1, .9, .76)),
        ('gentle_fill', (.8, -.8, 1.8), 35, 1.2, (.82, .9, 1)),
    ):
        light = bpy.data.lights.new(name, 'AREA')
        light.energy, light.size, light.color = watts, size, color
        obj = bpy.data.objects.new(name, light)
        lights.objects.link(obj)
        obj.location = position
        aim(obj, (0, 0, .8))
        light_records.append({'name': name, 'location': list(position), 'watts': watts, 'size': size})
    world = bpy.data.worlds.new('Room | provisional HDR fill')
    world.use_nodes = True
    scene.world = world
    hdr = bpy.data.images.load(str(asset_root / 'public/environment/lebombo_1k.hdr'))
    hdr.pack()
    env = world.node_tree.nodes.new('ShaderNodeTexEnvironment')
    env.image = hdr
    world.node_tree.links.new(env.outputs['Color'], world.node_tree.nodes['Background'].inputs['Color'])
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = .08
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 8
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0
    profiles = {}
    for name, size, location, fov in (
        ('desktop', [1440, 900], (.05, -1.35, 1.23), 43),
        ('portrait', [390, 844], (.05, -2.55, 1.38), 48),
    ):
        camera = bpy.data.cameras.new(name)
        camera.type = 'PERSP'
        camera.sensor_fit = 'VERTICAL'
        camera.sensor_height = 24
        camera.lens = 12 / math.tan(math.radians(fov) / 2)
        camera.clip_start, camera.clip_end = .01, 20
        camera['nativeSize'] = size
        obj = bpy.data.objects.new('CAMERA_' + name, camera)
        collections['Study cameras'].objects.link(obj)
        obj.location = location
        target = (0, .015, .79)
        aim(obj, target)
        bpy.context.view_layer.update()
        q = obj.matrix_world.to_quaternion()
        profiles[name] = {'size': size, 'projection': 'perspective',
                           'matrix': [list(row) for row in obj.matrix_world],
                           'quaternion': [q.x, q.y, q.z, q.w], 'verticalFovDegrees': fov,
                           'near': .01, 'far': 20, 'target': list(target), 'eyeHeight': location[2],
                           'status': 'provisional-phase-2; responsive framing pending', 'overrides': {}}
    scene.camera = bpy.data.objects['CAMERA_desktop']
    scene.render.resolution_x, scene.render.resolution_y = 1440, 900
    scene.render.resolution_percentage = 100
    data = {'schemaVersion': 1, 'layoutRevision': 1, 'status': 'phase-2-static-study-not-stabilized',
            'coordinates': {'units': 'metres', 'handedness': 'right', 'up': '+Z', 'right': '+X', 'rear': '+Y',
                            'origin': 'floor-below-table-centre', 'runtimeCalibration': 'not-calibrated',
                            'tableSurface': .720, 'serviceSurface': .756, 'supportTolerance': .002},
            'inputs': {'manifestSha256': sha256(HERE / 'input-manifest.json'), 'sourceCommit': spec['commit'],
                       'resolver': 'Rebuild with --asset-root pinned checkout; linked paths saved relative to study.',
                       'blenderVersion': bpy.app.version_string},
            'objects': objects, 'profiles': profiles, 'reservations': reservations,
            'supportRegions': {'table': rectangle(-.79, -.40, .79, .40),
                               'tray': rectangle(-.40, -.225, .40, .175)},
            'scoopSizing': opening_sizes,
            'room': {'bounds': bounds_of(shell.objects), 'windowBounds': bounds_of([window]),
                     'nodes': {obj.name: {'matrix': [list(row) for row in obj.matrix_world],
                                          'bounds': bounds_of([obj])} for obj in shell.objects},
                     'materialFamilies': ['warm plaster', 'diffuse paper', 'dark timber'],
                     'lights': light_records, 'provisionalKeyDirection': list(Vector((0, 0, .8))-Vector((-1.45, -.65, 1.75))),
                     'hdr': {'file': 'public/environment/lebombo_1k.hdr', 'strength': .08, 'packed': True},
                     'render': {'engine': 'CYCLES', 'samples': 24, 'viewTransform': 'AgX', 'exposure': 0}},
            'evidence': {'exportChecks': 'not-applicable; no GLB', 'motionClearance': 'not-validated',
                         'responsiveFraming': 'Phase 3 pending', 'manualApproval': 'pending'}}
    validation = validate_layout(data)
    verify_inputs(asset_root, manifest['files'])
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / destinations[0]), relative_remap=True)
    write_json(output / destinations[1], data)
    write_json(output / 'render-state.json', render_manifest(scene, output / destinations[0], output / destinations[1]))
    write_json(output / destinations[2], {'staticLayout': validation, 'sourceIntegrity': 'passed',
                                         'blenderVersion': bpy.app.version_string,
                                         'knownLimits': data['evidence']})
    print(json.dumps({'status': 'passed', 'output': str(output), 'scoopSizing': opening_sizes,
                      'lidDimensions': {k: v['dimensions'] for k, v in lids.items()}}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asset-root', required=True, type=Path)
    parser.add_argument('--output-dir', required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    build(args.asset_root.resolve(), args.output_dir.resolve())

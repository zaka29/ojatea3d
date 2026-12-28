"""Blender adapter for render-state capture; never saves or mutates a scene."""

import hashlib
import json
from pathlib import Path

import bpy

from render_contract import REQUIRED, validate_render_snapshot
from study_contract import finite, require, sha256


def value_record(value):
    if value is None or type(value) in (str, bool, int):
        return value
    if isinstance(value, float):
        require(finite(value), 'render state: nonfinite node input')
        return value
    values = list(value)
    require(all(finite(v) for v in values), 'render state: unsupported node input')
    return values


def node_graph(tree):
    require(tree is not None, 'render state: missing node tree')
    supported = {'ShaderNodeBackground', 'ShaderNodeTexEnvironment', 'ShaderNodeOutputWorld',
                 'ShaderNodeBsdfPrincipled', 'ShaderNodeOutputMaterial',
                 'ShaderNodeEmission', 'ShaderNodeOutputLight'}
    nodes = {}
    for node in sorted(tree.nodes, key=lambda n: n.name):
        require(node.bl_idname in supported, f'render state: unsupported node {node.bl_idname}; extend the capture schema')
        record = {'type': node.bl_idname, 'mute': node.mute,
                  'inputs': {f'{i}:{socket.name}': value_record(socket.default_value)
                             for i, socket in enumerate(node.inputs) if hasattr(socket, 'default_value')}}
        for key in ('is_active_output', 'target', 'projection', 'interpolation', 'distribution', 'subsurface_method'):
            if hasattr(node, key):
                record[key] = getattr(node, key)
        if node.bl_idname == 'ShaderNodeTexEnvironment':
            require(node.image is not None, 'render state: missing HDR image')
            packed = node.image.packed_file
            if packed:
                digest = hashlib.sha256(bytes(packed.data)).hexdigest()
            else:
                digest = sha256(Path(bpy.path.abspath(node.image.filepath, library=node.image.library)))
            record['image'] = {'sha256': digest, 'colorSpace': node.image.colorspace_settings.name,
                               'alphaMode': node.image.alpha_mode, 'source': node.image.source}
        nodes[node.name] = record
    links = sorted([link.from_node.name, link.from_socket.identifier,
                    link.to_node.name, link.to_socket.identifier] for link in tree.links)
    return {'nodes': nodes, 'links': links}


def layer_paths(layer_collection, owner_names, blocked=False):
    blocked = (blocked or layer_collection.exclude or layer_collection.collection.hide_render
               or layer_collection.holdout or layer_collection.indirect_only)
    paths = []
    if layer_collection.collection.name in owner_names:
        paths.append(not blocked)
    for child in layer_collection.children:
        paths.extend(layer_paths(child, owner_names, blocked))
    return paths


def collection_paths(collection, obj, blocked=False):
    blocked = blocked or collection.hide_render
    paths = [not blocked] if obj.name in collection.objects else []
    for child in collection.children:
        paths.extend(collection_paths(child, obj, blocked))
    return paths


def visibility(scene):
    records = {}
    active_layers = [layer for layer in scene.view_layers if layer.use]
    for semantic in REQUIRED:
        root = bpy.data.objects.get('scoop_root' if semantic == 'scoop' else 'STUDY_' + semantic)
        blockers = []
        if root is None:
            records[semantic] = {'renderable': False, 'blockers': ['missing root']}
            continue
        source = root.instance_collection if semantic != 'scoop' else None
        meshes = [obj for obj in (source.all_objects if source else root.children_recursive) if obj.type == 'MESH']
        if not meshes:
            blockers.append('missing meshes')
        for obj in [root] + meshes:
            current = obj
            while current:
                if current.hide_render or not current.visible_camera or current.is_holdout:
                    blockers.append(f'{current.name}: hidden from render/camera or holdout')
                current = current.parent
            if source and obj is not root and not any(collection_paths(source, obj)):
                blockers.append(f'{obj.name}: hidden source collection')
        if not active_layers:
            blockers.append('no render-enabled view layer')
        owners = {col.name for col in root.users_collection}
        for layer in active_layers:
            if not any(layer_paths(layer.layer_collection, owners)):
                blockers.append(f'{layer.name}: excluded/hidden containing collection')
        records[semantic] = {'renderable': not blockers, 'blockers': sorted(set(blockers))}
    return records


def object_render_flags(scene, obj):
    owners = {col.name for col in obj.users_collection}
    return {'hideRender': obj.hide_render,
            'rayVisibility': {key: getattr(obj, key) for key in (
                'visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission',
                'visible_volume_scatter', 'visible_shadow', 'is_holdout', 'is_shadow_catcher')},
            'viewLayers': {layer.name: any(layer_paths(layer.layer_collection, owners))
                           for layer in scene.view_layers if layer.use}}


def capture_render_state(scene):
    require(bpy.app.background, 'render-state capture requires isolated background Blender')
    bpy.context.view_layer.update()
    lights = {}
    for obj in sorted((o for o in scene.objects if o.type == 'LIGHT'), key=lambda o: o.name):
        light = obj.data
        record = {'type': light.type, 'energy': light.energy, 'color': list(light.color),
                  'matrix': [list(row) for row in obj.matrix_world], 'hideRender': obj.hide_render,
                  'useNodes': light.use_nodes, 'visibility': object_render_flags(scene, obj)}
        for key in ('shape', 'size', 'size_y', 'use_shadow', 'spread', 'normalize'):
            if hasattr(light, key):
                record[key] = getattr(light, key)
        if light.use_nodes:
            record['nodes'] = node_graph(light.node_tree)
        lights[obj.name] = record
    materials = {}
    for mat in sorted(bpy.data.materials, key=lambda m: m.name):
        if mat.library is None and mat.users:
            materials[mat.name] = {'useNodes': mat.use_nodes, 'diffuseColor': list(mat.diffuse_color),
                                   'nodes': node_graph(mat.node_tree) if mat.use_nodes else None}
    assignments = {obj.name: {'materials': [slot.material.name if slot.material else None for slot in obj.material_slots],
                               'visibility': object_render_flags(scene, obj)}
                   for obj in sorted(scene.objects, key=lambda o: o.name)
                   if obj.type == 'MESH' and obj.library is None}
    cameras = {}
    for obj in sorted((o for o in scene.objects if o.type == 'CAMERA'), key=lambda o: o.name):
        camera = obj.data
        cameras[obj.name] = {'sensorFit': camera.sensor_fit, 'sensorHeight': camera.sensor_height,
                             'lens': camera.lens, 'shift': [camera.shift_x, camera.shift_y],
                             'dofEnabled': camera.dof.use_dof, 'focusDistance': camera.dof.focus_distance,
                             'focusObject': camera.dof.focus_object.name if camera.dof.focus_object else None,
                             'fstop': camera.dof.aperture_fstop, 'blades': camera.dof.aperture_blades,
                             'ratio': camera.dof.aperture_ratio, 'rotation': camera.dof.aperture_rotation}
    require(scene.world is not None and scene.world.use_nodes, 'render state: missing node-based world')
    return {'visibility': visibility(scene), 'lights': lights, 'world': node_graph(scene.world.node_tree),
            'materials': {'definitions': materials, 'assignments': assignments}, 'cameras': cameras,
            'viewLayers': {layer.name: layer.use for layer in scene.view_layers}}


def render_manifest(scene, study, contract):
    record = {'schemaVersion': 1, 'studySha256': sha256(study), 'contractSha256': sha256(contract),
              'state': capture_render_state(scene)}
    validate_render_snapshot(record, record['state'], record['studySha256'], record['contractSha256'])
    return record


def verify_render_state(scene, study, contract):
    path = study.parent / 'render-state.json'
    require(path.is_file(), f'missing render-state manifest: {path}; record the accepted baseline explicitly')
    expected = json.loads(path.read_text())
    return validate_render_snapshot(expected, capture_render_state(scene), sha256(study), sha256(contract))

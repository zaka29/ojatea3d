"""Read linked asset collections in isolated background Blender; never save them.

Run through preflight.py, which validates and pins inputs before invoking this
adapter. JSON output is written only to the caller's temporary directory.
"""

import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector


def source_matrix(obj):
    """Compose authored transforms for linked objects outside a scene view layer."""
    if obj.rotation_mode == "QUATERNION":
        rotation = obj.rotation_quaternion
    elif obj.rotation_mode == "AXIS_ANGLE":
        rotation = Quaternion(Vector(obj.rotation_axis_angle[1:]), obj.rotation_axis_angle[0])
    else:
        rotation = obj.rotation_euler.to_quaternion()
    local = Matrix.LocRotScale(obj.location, rotation, obj.scale)
    if obj.parent:
        return source_matrix(obj.parent) @ obj.matrix_parent_inverse @ local
    return local


def inspect(asset_root: Path, spec: dict) -> dict:
    if not bpy.app.background:
        raise RuntimeError("Source inspection requires isolated background Blender")
    assets = {}
    for name, source in spec["assets"].items():
        path = asset_root / source["file"]
        with bpy.data.libraries.load(str(path), link=True) as (available, loaded):
            if source["collection"] not in available.collections:
                raise RuntimeError(f"{path}: missing collection {source['collection']}")
            loaded.collections = [source["collection"]]
        collection = loaded.collections[0]
        instance = bpy.data.objects.new("PREFLIGHT_" + name, None)
        instance.instance_type = "COLLECTION"
        instance.instance_collection = collection
        bpy.context.scene.collection.objects.link(instance)
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        nodes = {obj.name: obj for obj in collection.all_objects}
        points = [source_matrix(obj) @ Vector(corner)
                  for obj in nodes.values() if obj.type == "MESH"
                  for corner in obj.evaluated_get(graph).bound_box]
        if not points:
            raise RuntimeError(f"{name}: no evaluated mesh bounds")
        assets[name] = {
            "file": source["file"], "collection": source["collection"],
            "nodes": sorted(nodes),
            "anchors": {
                node: {"matrix": [list(row) for row in source_matrix(nodes[node])],
                       "parent": nodes[node].parent.name if nodes[node].parent else None,
                       "properties": {key: value for key, value in nodes[node].items()
                                      if type(value) in (int, float, str, bool)}}
                for node in source["anchors"] if node in nodes
            },
            "bounds": {"min": [min(p[i] for p in points) for i in range(3)],
                       "max": [max(p[i] for p in points) for i in range(3)]},
            "meshCount": sum(obj.type == "MESH" for obj in nodes.values()),
        }
    resources = []
    for image in bpy.data.images:
        if image.source != "FILE":
            continue
        packed = bool(image.packed_file or image.packed_files)
        path = Path(bpy.path.abspath(image.filepath, library=image.library))
        resources.append({"name": image.name, "packed": packed,
                          "path": image.filepath, "resolved": packed or path.is_file()})
    return {
        "blenderVersion": bpy.app.version_string, "background": bpy.app.background,
        "assets": assets, "images": resources,
        "missingResources": [r["path"] for r in resources if not r["resolved"]],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asset-root", required=True, type=Path)
    parser.add_argument("--spec", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    result = inspect(args.asset_root, json.loads(args.spec.read_text()))
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")

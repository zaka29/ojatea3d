"""Physical perspective projection and preview contract; standard library only."""

import hashlib
from itertools import product
import json
import math

from study_contract import StudyError, finite, require, validate_contract
from validate_study import compare_values


def camera_profile(size, fov, distance):
    eye = 1.23
    target = [0, 0, .79]
    angle = math.atan2(eye - target[2], distance)
    sine, cosine = math.sin(angle), math.cos(angle)
    rotation = math.pi / 2 - angle
    return {'size': size, 'projection': 'perspective', 'pixelAspect': [1, 1],
            'matrix': [[1, 0, 0, 0], [0, sine, -cosine, -distance],
                       [0, cosine, sine, eye], [0, 0, 0, 1]],
            'quaternion': [math.sin(rotation / 2), 0, 0, math.cos(rotation / 2)],
            'verticalFovDegrees': fov, 'near': .01, 'far': 30,
            'sensorFit': 'VERTICAL', 'sensorHeight': 24,
            'lensMillimetres': 12 / math.tan(math.radians(fov) / 2),
            'target': target, 'eyeHeight': eye, 'overrides': {},
            'eyeRationale': '1.23 m seated eye, aimed at tea-service height. Closer response to visual review; full tray and tea ware retained while table edges/legs may crop.',
            'framingPolicy': {'table': 'context-crop-allowed', 'others': 'full-bounds-required'},
            'minimumMarginPixels': 16, 'render': {'engine': 'CYCLES', 'samples': 24,
            'device': 'CPU', 'denoise': True, 'viewTransform': 'AgX',
            'look': 'None', 'exposure': 0, 'gamma': 1, 'transparent': False}}


def solve_profiles(data):
    profiles, overlays = {}, {}
    for name, size, fov in (('desktop', [1440, 900], 43), ('portrait', [390, 844], 48)):
        for step in range(400):
            profile = camera_profile(size, fov, 1.6 + .025 * step)
            projected = [project_bounds(obj['bounds'], profile) for semantic, obj in data['objects'].items() if semantic != 'table']
            if all(min(p['rect'][0], size[0] - p['rect'][2]) >= 20
                   and p['rect'][1] >= size[1] * .25 and p['rect'][3] <= size[1] * .82
                   for p in projected):
                break
        else:
            raise StudyError(f'{name}: no physical camera solution')
        profiles[name] = profile
        overlays[name] = {
            'entry': {'rect': [.05, .045, .70, .16], 'states': ['entry'],
                      'copy': ['OJATEA', 'A QUIET MOMENT'], 'fontPixels': 14},
            'guidance': {'rect': [.05, .88, .70, .075], 'states': ['active'],
                         'copy': ['PREPARE THE TEA', 'PROGRESS 1 OF 6'], 'fontPixels': 14},
            'controls': {'rect': [.77, .88, .18, .075], 'states': ['entry', 'active'],
                         'copy': ['SOUND', 'RESET'], 'fontPixels': 14},
        }
        for overlay in overlays[name].values():
            overlay.update(font='Study bitmap sans; runtime system-ui fallback',
                           focusSample='2 px focus rectangle inside control reservation; downstream contrast review pending')
    data['profiles'], data['overlays'] = profiles, overlays
    return profiles


def project_point(point, profile):
    require(isinstance(point, (list, tuple)) and len(point) == 3 and all(finite(v) for v in point),
            'projection: nonfinite world point')
    matrix = profile['matrix']
    delta = [point[i] - matrix[i][3] for i in range(3)]
    local = [sum(matrix[j][i] * delta[j] for j in range(3)) for i in range(3)]
    depth = -local[2]
    require(profile['near'] <= depth <= profile['far'], 'projection: depth clipping')
    width, height = profile['size']
    tangent = math.tan(math.radians(profile['verticalFovDegrees']) / 2)
    return [(1 + local[0] / (depth * tangent * width / height)) * width / 2,
            (1 - local[1] / (depth * tangent)) * height / 2, depth]


def project_bounds(bounds, profile):
    require(isinstance(bounds, dict) and all(isinstance(bounds.get(k), list) and len(bounds[k]) == 3
            and all(finite(v) for v in bounds[k]) for k in ('min', 'max')), 'projection: invalid bounds')
    points = [project_point(p, profile) for p in product(*zip(bounds['min'], bounds['max']))]
    low = [min(p[i] for p in points) for i in range(2)]
    high = [max(p[i] for p in points) for i in range(2)]
    width, height = profile['size']
    return {'rect': low + high, 'depthRange': [min(p[2] for p in points), max(p[2] for p in points)],
            'marginPixels': min(*low, width - high[0], height - high[1])}


def overlay_pixels(item, size):
    rect = item.get('rect')
    require(isinstance(rect, list) and len(rect) == 4 and all(finite(v) for v in rect)
            and rect[0] >= 0 and rect[1] >= 0 and rect[2] > 0 and rect[3] > 0
            and rect[0] + rect[2] <= 1 and rect[1] + rect[3] <= 1, 'overlay: invalid normalized rectangle')
    x, y, w, h = rect
    return [x * size[0], y * size[1], (x + w) * size[0], (y + h) * size[1]]


def validate_views(data):
    validate_contract(data)
    result = {}
    for name, profile in data['profiles'].items():
        require(profile.get('pixelAspect') == [1, 1], f'{name}: non-square pixels')
        require(finite(profile.get('eyeHeight')) and abs(profile['eyeHeight'] - profile['matrix'][2][3]) < 1e-6,
                f'{name}: eyeHeight disagrees with matrix')
        sensor = profile.get('sensorHeight')
        require(finite(sensor) and sensor > 0, f'{name}: invalid sensorHeight')
        require(profile.get('sensorFit') == 'VERTICAL', f'{name}: unsupported sensorFit')
        require(finite(profile.get('lensMillimetres')) and abs(profile['lensMillimetres'] -
                sensor / (2 * math.tan(math.radians(profile['verticalFovDegrees']) / 2))) < 1e-5,
                f'{name}: sensorHeight/lens metadata disagrees with FOV')
        target = profile.get('target')
        require(isinstance(target, list) and len(target) == 3 and all(finite(v) for v in target),
                f'{name}: target must contain three finite coordinates')
        matrix = profile['matrix']
        delta = [target[i] - matrix[i][3] for i in range(3)]
        distance = math.sqrt(sum(v*v for v in delta))
        local = [sum(matrix[j][i] * delta[j] for j in range(3)) for i in range(3)]
        require(distance > 1e-6 and local[2] < 0 and math.hypot(local[0], local[1]) / distance < 1e-5,
                f'{name}: target disagrees with camera forward axis (angular tolerance 1e-5 radians)')
        minimum = profile.get('minimumMarginPixels')
        require(finite(minimum) and minimum > 0, f'{name}: positive pixel margin required')
        overlays = data.get('overlays', {}).get(name, {})
        require(set(overlays) == {'entry', 'guidance', 'controls'}, f'{name}: missing overlay mapping')
        overlay_rects = [overlay_pixels(item, profile['size']) for item in overlays.values()]
        result[name] = {}
        require(profile.get('framingPolicy') == {'table': 'context-crop-allowed', 'others': 'full-bounds-required'},
                f'{name}: invalid or missing framingPolicy')
        for semantic, obj in data['objects'].items():
            record = project_bounds(obj['bounds'], profile)
            if semantic == 'table':
                a, b, c, d = record['rect']
                width, height = profile['size']
                area = max(0, min(c, width)-max(a, 0)) * max(0, min(d, height)-max(b, 0))
                require(area >= width * height * .05, f'{name}.table: insufficient visible supporting context')
                record.update(framingPolicy='context-crop-allowed', visibleAreaPixels=area)
                result[name][semantic] = record
                continue
            require(record['marginPixels'] >= minimum, f'{name}.{semantic}: clipped or insufficient margin')
            a, b, c, d = record['rect']
            for x, y, z, w in overlay_rects:
                require(not (a < z and x < c and b < w and y < d), f'{name}.{semantic}: overlay collision')
            result[name][semantic] = record
    return result


def canonical_digest(data):
    try:
        encoded = json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    except (ValueError, TypeError) as error:
        raise StudyError(f'nonreproducible serialization: {error}') from error
    return hashlib.sha256(encoded).hexdigest()


def png_size(path, expected):
    from raster import read_png
    width, height, _ = read_png(path)
    require([width, height] == expected, f'{path}: PNG dimensions disagree: {[width, height]} vs {expected}')
    return [width, height]


def physical_digest(data):
    return canonical_digest({key: data[key] for key in (
        'schemaVersion', 'layoutRevision', 'coordinates', 'objects', 'profiles',
        'room', 'reservations', 'supportRegions', 'scoopSizing', 'overlays')})


def compare_rebuild_inputs(before, after, *, allow_authoring_update=False):
    if not allow_authoring_update:
        compare_values(before, after, 'rebuild inputs')
    else:
        compare_values({k: v for k, v in before.items() if k != 'authoringHashes'},
                       {k: v for k, v in after.items() if k != 'authoringHashes'}, 'rebuild inputs')
    return {'authoringChanged': before.get('authoringHashes') != after.get('authoringHashes'),
            'authoringUpdateExplicitlyAllowed': allow_authoring_update}

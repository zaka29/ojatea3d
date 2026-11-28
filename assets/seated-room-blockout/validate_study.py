"""Pure static geometry checks; no reach or continuous-motion claim."""

from itertools import product

from study_contract import finite, require, validate_contract


def rectangle(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def transformed_bounds(bounds, matrix):
    points = [[sum(matrix[i][j] * point[j] for j in range(3)) + matrix[i][3]
               for i in range(3)] for point in product(*zip(bounds['min'], bounds['max']))]
    return {'min': [min(p[i] for p in points) for i in range(3)],
            'max': [max(p[i] for p in points) for i in range(3)]}


def validate_layout(data):
    validate_contract(data)
    tolerance = data['coordinates']['supportTolerance']
    objects = data['objects']
    footprints = {}
    for name, obj in objects.items():
        label = f'objects.{name}'
        bounds = obj.get('bounds', {})
        low, high = bounds.get('min', []), bounds.get('max', [])
        require(len(low) == len(high) == 3 and all(finite(v) for v in low + high)
                and all(a < b for a, b in zip(low, high)), f'{label}.bounds: invalid bounds')
        support = obj.get('support', {})
        expected = 0 if name == 'table' else .720 if name == 'tray' else .756
        require(finite(support.get('height')) and abs(support['height'] - expected) < 1e-6
                and abs(low[2] - expected) <= tolerance, f'{label}.support: resting base off plane')
        require(support.get('normal') == [0, 0, 1], f'{label}.support: invalid normal')
        source = obj.get('source', {})
        require(source.get('collection') and source.get('file'), f'{label}.source: missing semantic mapping')
        anchors = obj.get('anchors', {})
        require(anchors and all(isinstance(p, list) and len(p) == 3 and all(finite(v) for v in p)
                                for p in anchors.values()), f'{label}.anchors: missing semantic mapping')
        dimensions = obj.get('dimensions', [])
        require(len(dimensions) == 3 and all(finite(v) and v > 0 for v in dimensions),
                f'{label}.dimensions: invalid dimensions')
        require(all(abs(dimensions[i] - (high[i] - low[i])) < 1e-6 for i in range(3)),
                f'{label}.dimensions: disagree with evaluated bounds')
        footprints[name] = rectangle(low[0], low[1], high[0], high[1])
    reservations = data.get('reservations', {})
    for name in ('drainage', 'caddyLid', 'kyusuLid', 'scoopHome', 'scoopTravel'):
        item = reservations.get(name, {})
        polygon_bounds(item.get('polygon'), name)
        require(finite(item.get('margin')) and item['margin'] > 0, f'{name}: positive margin required')
    channel = reservations['drainage']
    regions = data.get('supportRegions', {})
    for name, footprint in footprints.items():
        if name == 'table':
            continue
        region = regions.get('table' if name == 'tray' else 'tray')
        require(contains(region, footprint), f'{name}: outside support region')
        if name != 'tray':
            require(not overlaps(footprint, channel['polygon'], channel['margin']),
                    f'{name}: contact inside drainage keep-out')
    for name in ('caddyLid', 'kyusuLid', 'scoopHome'):
        item = reservations[name]
        require(contains(regions['tray'], item['polygon'], item['margin']), f'{name}: outside support region')
        require(not overlaps(item['polygon'], channel['polygon'], item['margin'] + channel['margin']),
                f'{name}: intersects drainage keep-out')
        for other, footprint in footprints.items():
            if other not in ('table', 'tray', 'scoop'):
                require(not overlaps(item['polygon'], footprint, item['margin']), f'{name}: occupied by {other}')
        if name.endswith('Lid'):
            require(item.get('normal') == [0, 0, 1], f'{name}: invalid normal')
            require(finite(item.get('height')) and abs(item['height'] - .756) <= tolerance,
                    f'{name}: invalid height')
            low, high = polygon_bounds(item['polygon'], name)
            size = item.get('lidDimensions', [])
            require(len(size) == 2 and all(finite(v) and v > 0 for v in size)
                    and all(high[i] - low[i] + 1e-6 >= size[i] + 2 * item['margin'] for i in range(2)),
                    f'{name}: lid footprint size excludes full lid or margin')
    require(contains(reservations['scoopHome']['polygon'], footprints['scoop'], reservations['scoopHome']['margin']),
            'scoop: outside home reservation')
    vessels = ('kettle', 'caddy', 'kyusu', 'cup', 'scoop')
    for i, first in enumerate(vessels):
        for second in vessels[i + 1:]:
            require(not overlaps(footprints[first], footprints[second]), f'{first}/{second}: static bounds overlap')
    names = ('caddyLid', 'kyusuLid', 'scoopHome')
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            a, b = reservations[first], reservations[second]
            require(not overlaps(a['polygon'], b['polygon'], a['margin'] + b['margin']),
                    'lid/scoop reservations overlap')
    return {'status': 'passed', 'objectsChecked': len(objects),
            'method': 'evaluated conservative XY bounds; rectangular reservations',
            'motionClearance': 'not-validated'}


def polygon_bounds(polygon, label):
    require(isinstance(polygon, list) and len(polygon) == 4
            and all(isinstance(p, list) and len(p) == 2 and all(finite(v) for v in p) for p in polygon),
            f'{label}: expected finite rectangle polygon')
    low = [min(p[i] for p in polygon) for i in range(2)]
    high = [max(p[i] for p in polygon) for i in range(2)]
    require(all(a < b for a, b in zip(low, high)) and polygon == rectangle(*low, *high),
            f'{label}: expected ordered axis-aligned rectangle polygon')
    return low, high


def overlaps(first, second, margin=0):
    a, b = polygon_bounds(first, 'footprint')
    c, d = polygon_bounds(second, 'footprint')
    return all(a[i] < d[i] + margin and c[i] < b[i] + margin for i in range(2))


def contains(outer, inner, margin=0):
    a, b = polygon_bounds(outer, 'support region')
    c, d = polygon_bounds(inner, 'footprint')
    return all(a[i] <= c[i] - margin + 1e-6 and d[i] + margin <= b[i] + 1e-6 for i in range(2))


def validate_snapshot(contract, snapshot):
    require(snapshot.get('unitScale') == 1, 'reopen: metre unit scale changed')
    require(not snapshot.get('missingResources'), 'reopen: missing resources')
    require(snapshot.get('collectionsEditable') is True, 'reopen: independent editable collections missing')
    for group, fields in (
        ('objects', ('matrix', 'bounds', 'anchors', 'dimensions', 'source')),
        ('profiles', ('matrix', 'quaternion', 'verticalFovDegrees', 'near', 'far', 'size', 'projection')),
    ):
        for name, expected in contract[group].items():
            actual = snapshot.get(group, {}).get(name, {})
            for field in fields:
                compare_values(expected.get(field), actual.get(field), f'reopen.{group}.{name}.{field}',
                               tolerance=1e-5 if field == 'verticalFovDegrees' else 1e-6)
    return {'status': 'passed', 'numericTolerance': 1e-6, 'fovToleranceDegrees': 1e-5,
            'checks': ['units', 'resources', 'editable collections', 'matrices', 'bounds', 'anchors', 'cameras']}


def compare_values(expected, actual, label, tolerance=1e-6):
    if finite(expected):
        require(finite(actual) and abs(expected - actual) <= tolerance,
                f'{label}: numeric drift ({expected} vs {actual}; tolerance {tolerance})')
    elif isinstance(expected, dict):
        require(isinstance(actual, dict) and expected.keys() == actual.keys(), f'{label}: mapping drift')
        for key, value in expected.items():
            compare_values(value, actual[key], f'{label}.{key}', tolerance)
    elif isinstance(expected, list):
        require(isinstance(actual, list) and len(expected) == len(actual), f'{label}: shape drift')
        for i, value in enumerate(expected):
            compare_values(value, actual[i], f'{label}[{i}]', tolerance)
    else:
        require(expected == actual, f'{label}: value drift')

"""Pure validation of the hash-bound render state of an editable study."""

from study_contract import require
from validate_study import compare_values


REQUIRED = ('table', 'tray', 'kettle', 'caddy', 'kyusu', 'cup', 'scoop')


def validate_render_snapshot(expected, actual, study_digest, contract_digest):
    require(isinstance(expected, dict) and type(expected.get('schemaVersion')) is int
            and expected['schemaVersion'] == 1, 'render state: missing/unsupported manifest schema')
    require(expected.get('studySha256') == study_digest
            and expected.get('contractSha256') == contract_digest, 'render state: artifact binding mismatch')
    state = expected.get('state', {})
    require(isinstance(state, dict) and isinstance(actual, dict), 'render state: expected state object')
    for semantic in REQUIRED:
        for source in (state, actual):
            visibility = source.get('visibility', {}).get(semantic, {})
            require(visibility.get('renderable') is True and visibility.get('blockers') == [],
                    f'render visibility.{semantic}: missing or hidden required geometry: {visibility}')
    for group in ('visibility', 'lights', 'world', 'materials', 'cameras', 'viewLayers'):
        require(isinstance(state.get(group), dict) and bool(state[group]), f'render state.{group}: missing record')
        compare_values(state[group], actual.get(group), f'render state.{group}')
    return {'status': 'passed', 'artifactBindings': 'passed', 'requiredObjects': len(REQUIRED),
            'checks': ['render visibility', 'lights', 'world/HDR', 'local materials', 'camera render settings', 'view layers']}

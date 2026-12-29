"""Verify the versioned public source bindings and replay supported studies."""

import argparse
import hashlib
import importlib
import json
from collections import Counter
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = 'docs/results/2026/12-14/replay-dependencies-v1.json'
REPLAYS = ('dual-heating-v1', 'sensor-lag-identifiability-v1', 'excitation-obstruction-v1')


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON key: {key}')
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError(f'nonfinite JSON value: {value}')


def decode(data):
    return json.loads(data, object_pairs_hook=unique_fields, parse_constant=invalid_constant)


def confined(root, name):
    relative = Path(name)
    if relative.is_absolute() or not relative.parts or '..' in relative.parts:
        raise ValueError(f'unconfined source path: {name}')
    target = root / relative
    if target.resolve() != target:
        raise ValueError(f'linked source path: {name}')
    return target


def verified_bytes(root, name, expected):
    if not isinstance(expected, str) or not re.fullmatch(r'[0-9a-f]{64}', expected):
        raise ValueError(f'invalid source digest: {name}')
    data = confined(root, name).read_bytes()
    if sha256(data) != expected:
        raise ValueError(f'source digest differs: {name}')
    return data


def published_path(name):
    """Translate published paths only. Frozen manifests and owner receipts keep their original names."""
    if name == 'reports/thesis.md':
        return 'docs/provenance/thesis-original.md.txt'
    if name.startswith('docs/sources/'):
        return 'docs/provenance/' + name.removeprefix('docs/sources/')
    if name.startswith('docs/research/2026/2026-12-14/'):
        return 'docs/results/2026/12-14/' + name.removeprefix('docs/research/2026/2026-12-14/')
    return name


def projections(manifest):
    publication = manifest['publication']
    path = published_path(publication['path'])
    omissions = decode(verified_bytes(ROOT, path, publication['sha256']))['omissions']
    indexed = {}
    for name, digest in manifest['projection_groups'].items():
        for item in decode(verified_bytes(ROOT, published_path(name), digest)):
            source = item['source']
            confined(ROOT, source)
            if source in indexed or 'content' not in item:
                raise ValueError(f'duplicate or incomplete public projection: {source}')
            original = item['original_sha256']
            omission = omissions.get(source, {})
            if omission.get('sha256') != original or omission.get('reason') != 'host or secret pattern':
                raise ValueError(f'public projection differs from the publication record: {source}')
            indexed[source] = original
    expected = {name for name, item in omissions.items() if item['reason'] == 'host or secret pattern'}
    if indexed.keys() != expected:
        raise ValueError('incomplete public projection index')
    return indexed


def check_study(name, pins, projected, originals, cache):
    stage = confined(ROOT, f'successors/{name}')
    freeze = decode(verified_bytes(stage, 'freeze.json', pins['freeze_sha256']))
    binding = decode(verified_bytes(stage, 'source-binding.json', pins['source_binding_sha256']))
    frozen_files = freeze['files_sha256']
    for path, digest in frozen_files.items():
        verified_bytes(stage, path, digest)
    verified_bytes(stage, 'results/study.json', pins['study_sha256'])
    verified_bytes(stage, 'results/audit.json', pins['audit_sha256'])
    counts = Counter()
    for path, digest in binding['owner_files'].items():
        entry = (path, digest)
        if entry not in cache:
            published = published_path(path)
            local = confined(ROOT, published)
            if local.exists():
                data = verified_bytes(ROOT, published, digest)
                if path == 'reports/thesis.md':
                    expected = data.replace(b'../docs/sources/', b'../docs/provenance/')
                    if confined(ROOT, path).read_bytes() != expected:
                        raise ValueError('report differs from the frozen study beyond citation paths')
                cache[entry] = 'exact_public_files'
            elif projected.get(path) == digest:
                if originals is not None:
                    verified_bytes(originals, path, digest)
                    cache[entry] = 'exact_owner_receipts'
                else:
                    cache[entry] = 'projected_owner_receipts'
            else:
                raise ValueError(f'published source or pinned projection is missing: {path}')
        counts[cache[entry]] += 1
    return {'frozen_study_files': len(frozen_files), 'exact_public_files': counts['exact_public_files'],
            'projected_owner_receipts': counts['projected_owner_receipts'],
            'exact_owner_receipts': counts['exact_owner_receipts']}


def accepted_parent(record):
    for path, digest in record.PINS.items():
        verified_bytes(record.PARENT, path, digest)
    parent = record.load(record.PARENT / 'results/study.json')
    audit = record.load(record.PARENT / 'results/audit.json')
    if parent['status'] != 'PASS' or audit['status'] != 'PASS' or audit['study_sha256'] != record.PINS['results/study.json']:
        raise ValueError(f'parent audit does not bind the accepted study: {record.PARENT.name}')
    return parent, audit


def excitation_replay(study, pin, protocol):
    # Public bindings for the full chain have already been checked. Use the
    # original numerical row solver and the separately pinned parent tapes.
    record = study.record
    local = record.old
    scale = local.parent
    noise = scale.module('_public_excitation_noise_records', scale.PARENT / 'record.py')
    local_study, local_audit = accepted_parent(record)
    scale_study, _ = accepted_parent(local)
    noise_study, _ = accepted_parent(scale)
    if (local_study['counts'] != local_audit['counts']
            or local_audit['freeze_sha256'] != record.PINS['freeze.json']
            or local_study['freeze_sha256'] != record.PINS['freeze.json']):
        raise ValueError('local-obstruction audit does not bind the excitation source cohort')
    for result, child in ((local_study, record), (scale_study, local)):
        if result['tape']['gzip_sha256'] != child.PINS['results/tape.json.gz']:
            raise ValueError(f'parent tape digest differs: {child.PARENT.name}')

    prior = local.load(record.PARENT / 'protocol.json')
    for key in ('source_cards', 'directions', 'scale', 'relative_diameter', 'error_budgets_K'):
        if protocol[key] != prior[key]:
            raise ValueError(f'parent scientific scope differs: {key}')
    if protocol['reference_peak_W'] != prior['heat_W'] or protocol['reference_horizon_s'] != prior['times_s'][-1]:
        raise ValueError('parent peak or horizon differs')

    cards = noise.source()
    noise_rows = noise.read_tape(noise_study['tape'])['rows']
    scale_rows = scale.read_tape(scale_study['tape'])['rows']
    local_rows = local.read_tape(local_study['tape'])['rows']
    if any(len(rows) != protocol['source_cards'] for rows in (cards, noise_rows, scale_rows, local_rows)):
        raise ValueError('public excitation sources do not contain the complete cohort')

    for index, (card, noise_row, scale_row) in enumerate(zip(cards, noise_rows, scale_rows, strict=True)):
        observation_hash = record.digest(card['observations_K'])
        if card['parameter_index'] != index or any(
                row['parameter_index'] != index or row['source_observations_sha256'] != observation_hash
                for row in (noise_row, scale_row)):
            raise ValueError(f'parent observation identity differs: {index}')
        if (noise_row['radius']['status'] != 'CERTIFIED_POSITIVE_UNIFORM_RADIUS'
                or any(item['status'] != 'NUMERICALLY_UNRESOLVED' for item in noise_row['fixed'])
                or scale_row['source_parameters_sha256'] != record.digest(card['parameters'])
                or [item['epsilon_K'] for item in scale_row['fixed']] != protocol['error_budgets_K']
                or any(item['status'] not in ('REFUTED_UNIFORM_PARAMETER_BOX', 'NOT_REFUTED_BY_COMMON_SCALE')
                       for item in scale_row['fixed'])):
            raise ValueError(f'parent witness differs: {index}')

    times = prior['times_s']
    rows = [study.row(card, witness, protocol, times) for card, witness in zip(cards, local_rows, strict=True)]
    directions = protocol['directions']
    energy_count = len(protocol['reference_energy_J'])
    combined = []
    for index, epsilon in enumerate(map(study.Q, protocol['error_budgets_K'])):
        flags = {name: sum(row['directions'][name]['budgets'][index]['reference_peak_refutes'] for row in rows)
                 for name in directions}
        by_energy = [{name: sum(row['directions'][name]['reference_combined_radii_K'][j] <= epsilon for row in rows)
                      for name in directions} for j in range(energy_count)]
        combined.append({'epsilon_K': epsilon, 'peak_only': flags, 'by_energy': by_energy})
    alternatives = len(rows) * len(directions)
    decisions = alternatives * len(combined)
    counts = {'cards': len(rows), 'alternatives': alternatives, 'same_step_cap_checks': alternatives * len(times),
              'peak_budget_decisions': decisions, 'combined_budget_decisions': decisions * energy_count,
              'duration_enclosures': decisions}
    return {**record.header(pin, protocol, local_study), 'rows': rows, 'budgets': combined, 'counts': counts}


def replay(name, pins):
    stage = ROOT / 'successors' / name
    sys.path.insert(0, str(stage))
    study = importlib.import_module('study')
    if name == 'dual-heating-v1':
        record = study.record
        protocol = record.load(stage / 'protocol.json')
        result = study.execute(pins['freeze_sha256'], protocol)
    elif name == 'excitation-obstruction-v1':
        record = study.record
        protocol = record.load(stage / 'protocol.json')
        result = excitation_replay(study, pins['freeze_sha256'], protocol)
    else:
        record = study.common
        protocol = record.load(stage / 'protocol.json')
        result = study.capture(protocol)
    archived = verified_bytes(stage, 'results/study.json', pins['study_sha256'])
    if record.encoded(result) != archived:
        raise ValueError(f'public numerical replay differs from the archived study: {name}')
    return {'study': name, 'numerical_result_sha256': pins['study_sha256'], 'byte_identical': True}


def audit_sensor_lag(pins):
    from decimal import localcontext

    stage = ROOT / 'successors' / 'sensor-lag-identifiability-v1'
    sys.path.insert(0, str(stage))
    audit = importlib.import_module('audit')
    common = audit.common
    audit.independent_process()
    with localcontext(audit.CONTEXT):
        result = audit.inspect(common.load(stage / 'protocol.json'), common.load(stage / 'results/study.json'))
    result.update({'version': common.VERSION, 'status': 'PASS', 'freeze_sha256': pins['freeze_sha256'],
                   'study_sha256': pins['study_sha256'], 'primary_modules_imported': False,
                   'new_measurements': 0, 'physical_validation': False, 'shared_written_topology': True,
                   'operating_authority': 'none'})
    audit.independent_process()
    archived = verified_bytes(stage, 'results/audit.json', pins['audit_sha256'])
    if common.encoded(result) != archived:
        raise ValueError('public sensor-lag audit differs from the archived independent audit')
    return {'study': 'sensor-lag-identifiability-v1', 'audit_sha256': pins['audit_sha256'], 'byte_identical': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--replay', choices=REPLAYS,
                      help='Run one supported numerical study after checking the public bindings.')
    mode.add_argument('--audit-sensor-lag', action='store_true',
                      help='Run the independent sensor-lag audit without importing its primary model.')
    parser.add_argument('--originals', type=Path,
                        help='Also verify the unpublished originals in this authorized local directory.')
    args = parser.parse_args()
    try:
        manifest = decode(confined(ROOT, MANIFEST).read_bytes())
        if manifest['schema'] != 'ae06/public-replay-dependencies/1.0.0':
            raise ValueError('unsupported public replay dependency manifest')
        projected = projections(manifest)
        originals = args.originals.resolve(strict=True) if args.originals else None
        cache = {}
        outputs = {name: check_study(name, pins, projected, originals, cache)
                   for name, pins in manifest['studies'].items()}
        result = {'status': 'PASS', 'source_revision': manifest['source_revision'],
                  'public_projection_records': len(projected), 'studies': outputs}
        if args.replay:
            result['numerical_replay'] = replay(args.replay, manifest['studies'][args.replay])
        if args.audit_sensor_lag:
            result['independent_audit'] = audit_sensor_lag(manifest['studies']['sensor-lag-identifiability-v1'])
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (OSError, RuntimeError, ValueError, KeyError) as error:
        print(f'Public source verification failed: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

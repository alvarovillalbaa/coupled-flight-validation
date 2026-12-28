"""Bounded canonical records and unchanged calibrated thermal source admission."""
from fractions import Fraction as Q
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = OWNER/'successors/noise-radius-v1'
VERSION = 'ae06/scale-obstruction/1.0.0'
NAMES = ('Cc', 'Cs', 'Cm', 'k', 'g', 'h')
PINS = {'freeze.json': '1e7964b25180d7e40c5f45162e3eeb2798d0568557a2749429444694e884459a',
        'results/study.json': 'cd44c3ba5b33bd5f7733a4e30d1b6895b950342c40822e9886530496e4c96028',
        'results/audit.json': '669650c5d80ce44eb9e92e1a4f40699e31913892e3658faef2d1c0d48beae723'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pack(x):
    if isinstance(x, Q):
        return str(x)
    if isinstance(x, dict):
        return {k: pack(v) for k, v in x.items()}
    return [pack(v) for v in x] if isinstance(x, (list, tuple)) else x


def encoded(x):
    return (json.dumps(pack(x), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def digest(x):
    return hashlib.sha256(encoded(x)).hexdigest()


def decode(raw):
    def unique(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError('duplicate key')
            out[k] = v
        return out
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def load(path):
    return decode(Path(path).read_bytes())


def write(path, value):
    raw = encoded(value)
    assert len(raw) <= 8388608
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def child(base, name):
    p = base/name
    assert not Path(name).is_absolute() and '..' not in Path(name).parts
    assert not p.is_symlink() and p.resolve().is_relative_to(base)
    return p


def module(label, path):
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def source():
    for name, pin in PINS.items():
        assert sha(child(PARENT, name)) == pin, name
    old = module('_scale_parent_records', PARENT/'record.py')
    old.checked(PINS['freeze.json'])
    study, proof = load(PARENT/'results/study.json'), load(PARENT/'results/audit.json')
    assert study['status'] == proof['status'] == 'PASS' and proof['study_sha256'] == PINS['results/study.json']
    noise = old.read_tape(study['tape'])['rows']
    cards = old.source()
    assert len(cards) == len(noise) == 1328
    for i, (card, row) in enumerate(zip(cards, noise, strict=True)):
        assert card['parameter_index'] == row['parameter_index'] == i
        assert row['source_observations_sha256'] == digest(card['observations_K'])
        assert row['radius']['status'] == 'CERTIFIED_POSITIVE_UNIFORM_RADIUS'
        assert all(v['status'] == 'NUMERICALLY_UNRESOLVED' for v in row['fixed'])
    return cards, noise


def checked(pin):
    assert sha(HERE/'freeze.json') == pin
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, expected in mapping.items():
            assert sha(child(base, name)) == expected, name
    p = load(HERE/'protocol.json')
    assert p['version'] == VERSION and p['source_cards'] == 1328
    assert p['step_W'] == '1/1000' and p['spacing_s'] == '1' and p['sample_times_s'] == list(map(str, range(7)))
    assert p['relative_diameter'] == '1/100' and p['probe_scale'] == '10101/10000'
    assert p['fixed_comparison_budgets_K'] == ['1/10000000', '1/10000']
    assert p['new_measurements'] == 0 and p['physical_validation'] is False and p['operating_authority'] == 'none'
    return p


def tape(value, mode):
    raw = encoded(value)
    assert len(raw) <= 67108864
    path = HERE/'results/tape.json.gz'
    if mode == 'capture':
        compressed = gzip.compress(raw, mtime=0)
        assert len(compressed) <= 12582912
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(compressed)
    else:
        assert read_tape({'path': 'results/tape.json.gz', 'canonical_bytes': len(raw), 'canonical_sha256': hashlib.sha256(raw).hexdigest(),
                          'gzip_bytes': path.stat().st_size, 'gzip_sha256': sha(path)}) == pack(value)
    return {'path': 'results/tape.json.gz', 'canonical_bytes': len(raw), 'canonical_sha256': hashlib.sha256(raw).hexdigest(),
            'gzip_bytes': path.stat().st_size, 'gzip_sha256': sha(path)}


def read_tape(binding):
    assert binding['path'] == 'results/tape.json.gz'
    path = child(HERE, binding['path'])
    assert path.stat().st_size == binding['gzip_bytes'] <= 12582912 and sha(path) == binding['gzip_sha256']
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(67108865)
    assert len(raw) == binding['canonical_bytes'] <= 67108864 and hashlib.sha256(raw).hexdigest() == binding['canonical_sha256']
    obj = decode(raw)
    assert raw == encoded(obj)
    return obj

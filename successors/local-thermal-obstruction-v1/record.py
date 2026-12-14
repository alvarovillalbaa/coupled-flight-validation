"""Pinned source admission and bounded canonical evidence I/O."""
import importlib.util
import gzip
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent / 'scale-obstruction-v1'
VERSION = 'ae06/local-thermal-obstruction/1.0.0'
PINS = {
    'freeze.json': '54edebc2e9bfb96d516f70448b3150f99858cd69efcd531e6a5456badac5fe2a',
    'results/study.json': '9e01420ec53e733b8a63f587e6d7361243bcd405d9a23fe17566e9a1d643e719',
    'results/audit.json': '7337161a537d1d102d90b72aec1296f138c286cf356ee908ad72f06471758e2d',
    'results/tape.json.gz': '80a777f7c9258ab9e0c4e5eedc63bd6be0440386977ce45fad477494c88a0e1d',
}
spec = importlib.util.spec_from_file_location('_local_thermal_parent', PARENT / 'record.py')
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
sha, load, write, encoded = parent.sha, parent.load, parent.write, parent.encoded
pack, digest, child = parent.pack, parent.digest, parent.child


def checked(pin):
    assert sha(HERE / 'freeze.json') == pin
    freeze = load(HERE / 'freeze.json')
    assert freeze['version'] == VERSION and freeze['before_first_complete_matrix'] is True
    for base, bindings in [(HERE, freeze['files_sha256']),
                           (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for name, expected in bindings.items():
            assert sha(child(base, name)) == expected, name
    p = load(HERE / 'protocol.json')
    assert p['version'] == VERSION and p['source_cards'] == 1328
    assert p['heat_W'] == '1/1000' and p['times_s'] == list(range(7))
    assert p['directions'] == ['Cc', 'h'] and p['scale'] == '10101/10000'
    assert p['relative_diameter'] == '1/100' and p['error_budgets_K'] == ['1/10000000', '1/10000']
    assert p['new_measurements'] == 0 and p['physical_validation'] is False and p['operating_authority'] == 'none'
    return p


def source(p):
    for name, pin in PINS.items():
        assert sha(child(PARENT, name)) == pin, name
    parent.checked(PINS['freeze.json'])
    old, proof = load(PARENT / 'results/study.json'), load(PARENT / 'results/audit.json')
    assert old['status'] == proof['status'] == 'PASS' and proof['study_sha256'] == PINS['results/study.json']
    assert old['tape']['gzip_sha256'] == PINS['results/tape.json.gz']
    common = parent.read_tape(old['tape'])['rows']
    cards, _ = parent.source()
    assert len(common) == len(cards) == p['source_cards']
    for i, (card, row) in enumerate(zip(cards, common, strict=True)):
        assert card['parameter_index'] == row['parameter_index'] == i
        assert row['source_observations_sha256'] == digest(card['observations_K'])
        assert row['source_parameters_sha256'] == digest(card['parameters'])
        assert [v['epsilon_K'] for v in row['fixed']] == p['error_budgets_K']
        assert all(v['status'] in ('REFUTED_UNIFORM_PARAMETER_BOX', 'NOT_REFUTED_BY_COMMON_SCALE')
                   for v in row['fixed'])
    return cards, common


TAPE = 'results/tape.json.gz'


def tape(rows, mode):
    value = {'rows': rows}
    raw = encoded(value)
    assert len(raw) <= 24 * 1024**2
    path = HERE / TAPE
    if mode == 'capture':
        path.parent.mkdir(parents=True, exist_ok=True)
        compressed = gzip.compress(raw, mtime=0)
        assert len(compressed) <= 8 * 1024**2
        with path.open('xb') as output:
            output.write(compressed)
    binding = {'path': TAPE, 'canonical_bytes': len(raw), 'canonical_sha256': hashlib.sha256(raw).hexdigest(),
               'gzip_bytes': path.stat().st_size, 'gzip_sha256': sha(path)}
    assert read_tape(binding) == pack(value)
    return binding


def read_tape(binding):
    assert binding['path'] == TAPE
    path = child(HERE, TAPE)
    assert path.stat().st_size == binding['gzip_bytes'] <= 8 * 1024**2
    assert sha(path) == binding['gzip_sha256']
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(24 * 1024**2 + 1)
    assert len(raw) == binding['canonical_bytes'] <= 24 * 1024**2
    assert hashlib.sha256(raw).hexdigest() == binding['canonical_sha256']
    value = parent.decode(raw)
    assert set(value) == {'rows'} and encoded(value) == raw
    return value

"""Strict bounded records and reused seven-reading source boxes."""
from contextlib import contextmanager
from fractions import Fraction as Q
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = OWNER/'successors/finite-thermal-inverse-v1'
VERSION = 'ae06/noise-radius/1.0.0'
NAMES = ('Cc', 'Cs', 'Cm', 'k', 'g', 'h')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pack(value):
    if isinstance(value, Q):
        return str(value)
    if isinstance(value, dict):
        return {k: pack(v) for k, v in value.items()}
    return [pack(v) for v in value] if isinstance(value, (tuple, list)) else value


def encoded(value):
    return (json.dumps(pack(value), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def decode(raw):
    def unique(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))


def load(path):
    return decode(Path(path).read_bytes())


def write(path, value):
    raw = encoded(value)
    assert len(raw) <= 8388608
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def module(label, path):
    spec = importlib.util.spec_from_file_location(label, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


IV = module('_noise_shared_dyadic_arithmetic', PARENT/'interval.py')


@contextmanager
def aliases(values):
    previous = {k: sys.modules.get(k) for k in values}
    sys.modules.update(values)
    try:
        yield
    finally:
        for k, v in previous.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v


def legacy_auditor():
    old = module('_noise_legacy_audit_record', PARENT/'record.py')
    with aliases({'record': old, 'interval': IV}):
        return module('_noise_legacy_signed_auditor', PARENT/'audit.py')


def source():
    old = module('_noise_source_record', PARENT/'record.py')
    study, proof = load(PARENT/'results/study.json'), load(PARENT/'results/audit.json')
    assert study['status'] == proof['status'] == 'PASS' and proof['study_sha256'] == sha(PARENT/'results/study.json')
    tape = old.read_tape(study['tape'])
    assert len(tape['responses']) == 1328 and len(tape['views']) == 1152 and len(tape['pairs']) == 1944
    assert proof['independent_scalar_sample_containments'] == 9296
    return tape['responses']


def tape(value, mode):
    raw = encoded(value)
    assert len(raw) <= 100663296
    path = HERE/'results/tape.json.gz'
    if mode == 'capture':
        compressed = gzip.compress(raw, mtime=0)
        assert len(compressed) <= 16777216
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(compressed)
    else:
        with gzip.open(path, 'rb') as stream:
            assert stream.read(100663297) == raw
    return {'path': 'results/tape.json.gz', 'canonical_bytes': len(raw), 'canonical_sha256': hashlib.sha256(raw).hexdigest(),
            'gzip_bytes': path.stat().st_size, 'gzip_sha256': sha(path)}


def read_tape(binding):
    assert binding['path'] == 'results/tape.json.gz'
    path = HERE/binding['path']
    assert not path.is_symlink() and path.stat().st_size == binding['gzip_bytes'] <= 16777216 and sha(path) == binding['gzip_sha256']
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(100663297)
    assert len(raw) == binding['canonical_bytes'] <= 100663296 and hashlib.sha256(raw).hexdigest() == binding['canonical_sha256']
    value = decode(raw)
    assert raw == encoded(value)
    return value


def checked(pin):
    assert sha(HERE/'freeze.json') == pin
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, digest_value in mapping.items():
            path = base/name
            assert not Path(name).is_absolute() and '..' not in Path(name).parts
            assert not path.is_symlink() and path.resolve().is_relative_to(base) and sha(path) == digest_value, name
    return load(HERE/'protocol.json')

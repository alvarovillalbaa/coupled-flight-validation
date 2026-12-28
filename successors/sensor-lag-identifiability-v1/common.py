"""Strict source-bound records; no primary model or numerical solver imports."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='ae06/sensor-lag-identifiability/1.0.0'

def pairs(items):
    value={}
    for key,item in items:
        if key in value:raise ValueError('duplicate JSON key')
        value[key]=item
    return value

def pack(value):
    if isinstance(value,Q):return {'$q':str(value)}
    if isinstance(value,dict):return {k:pack(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [pack(v) for v in value]
    return value

def unpack(value):
    if isinstance(value,dict):
        if set(value)=={'$q'}:return Q(value['$q'])
        return {k:unpack(v) for k,v in value.items()}
    if isinstance(value,list):return [unpack(v) for v in value]
    return value

def load(path):
    def invalid(v):raise ValueError('nonfinite JSON: '+v)
    return unpack(json.loads(Path(path).read_bytes(),object_pairs_hook=pairs,parse_constant=invalid))

def encoded(value):return (json.dumps(pack(value),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def write(path,value):
    raw=encoded(value)
    if len(raw)>2097152:raise ValueError('2MiB report cap')
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:stream.write(raw)

def check_files(base,files):
    for name,h in files.items():
        p=base/name
        if Path(name).is_absolute() or '..' in Path(name).parts or not p.resolve().is_relative_to(base):raise ValueError('unconfined source')
        if sha(p)!=h:raise ValueError('source changed: '+name)

def checked(expected):
    if sha(HERE/'freeze.json')!=expected:raise ValueError('external freeze mismatch')
    check_files(HERE,load(HERE/'freeze.json')['files_sha256'])
    check_files(OWNER,load(HERE/'source-binding.json')['owner_files'])
    return load(HERE/'protocol.json')

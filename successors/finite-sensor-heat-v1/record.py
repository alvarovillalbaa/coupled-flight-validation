"""Bounded immutable records and the complete accepted transfer-level cohort."""
from fractions import Fraction as Q
import gzip
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent; OWNER=HERE.parents[1]; PARENT=OWNER/'successors/dual-heating-v1'; VERSION='ae06/finite-sensor-heat/1.0.0'
PINS={'freeze.json':'684e966fb6f51f29017f02d9c1f5125e7b7f7ce417988cd60f8dba348d09467b',
 'results/study.json':'01d97c5675b3790befd14a5523baf6a175be48e1400804aae50b4916c55c95c4',
 'results/audit.json':'ed11cd7a9d1293426029d7ee5660a7c240cdaf95c4e2b7f29c614fe9859668fc',
 'protocol.json':'5dd0a866602a127dec985fad18c0865266ad2b9f16cc1c45c3ea9f8ef7628152'}
NAMES=('Cc','Cs','Cm','k','g','h')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def pack(x):
    if isinstance(x,Q): return str(x)
    if isinstance(x,dict): return {k:pack(v) for k,v in x.items()}
    return [pack(v) for v in x] if isinstance(x,(tuple,list)) else x
def encoded(x): return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def digest(x): return hashlib.sha256(encoded(x)).hexdigest()
def decode(raw):
    def unique(items):
        out={}
        for k,v in items:
            if k in out: raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def load(p): return decode(p.read_bytes())
def write(p,x):
    raw=encoded(x)
    if len(raw)>4194304: raise ValueError('4MiB report cap')
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as stream: stream.write(raw)
def parameters(obj):
    if set(obj)!=set(NAMES): raise ValueError('six parameter names')
    answer=tuple(Q(obj[n]) for n in NAMES)
    if any(v<=0 for v in answer): raise ValueError('positive parameters required')
    return answer
def parent():
    for n,h in PINS.items():
        if sha(PARENT/n)!=h: raise ValueError('parent identity:'+n)
    s,a=load(PARENT/'results/study.json'),load(PARENT/'results/audit.json')
    if s['status']!=a['status'] or s['status']!='PASS' or a['study_sha256']!=PINS['results/study.json'] or (len(s['views']),len(s['aliases']))!=(1152,1944): raise ValueError('complete parent binding')
    return s
def checked(pin):
    if sha(HERE/'freeze.json')!=pin: raise ValueError('external freeze identity')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            path=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path)!=h: raise ValueError('source/path identity:'+n)
    return load(HERE/'protocol.json')
def tape(obj,mode):
    raw=encoded(obj); path=HERE/'results/tape.json.gz'
    if len(raw)>8388608: raise ValueError('8MiB canonical tape cap')
    if mode=='capture':
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as stream: stream.write(gzip.compress(raw,mtime=0))
    else:
        with gzip.open(path,'rb') as stream: before=stream.read(8388609)
        if before!=raw: raise ValueError('logical tape replay differs')
    return {'path':'results/tape.json.gz','canonical_bytes':len(raw),'canonical_sha256':hashlib.sha256(raw).hexdigest(),'gzip_bytes':path.stat().st_size,'gzip_sha256':sha(path)}
def read_tape(b):
    path=HERE/b['path']
    if b['path']!='results/tape.json.gz' or path.is_symlink() or sha(path)!=b['gzip_sha256'] or path.stat().st_size!=b['gzip_bytes']: raise ValueError('tape container identity')
    with gzip.open(path,'rb') as stream: raw=stream.read(8388609)
    if len(raw)>8388608 or len(raw)!=b['canonical_bytes'] or hashlib.sha256(raw).hexdigest()!=b['canonical_sha256']: raise ValueError('canonical tape identity')
    value=decode(raw)
    if encoded(value)!=raw: raise ValueError('noncanonical tape')
    return value

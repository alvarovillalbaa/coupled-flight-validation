"""Strict, bounded, immutable identities and the unchanged older cohort."""
from fractions import Fraction as Q
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; OWNER=HERE.parents[1]
PARENT=OWNER/'successors/finite-sensor-heat-v1'
VERSION='ae06/finite-thermal-inverse/1.0.0'
NAMES=('Cc','Cs','Cm','k','g','h')
PINS={'freeze.json':'ff8a52037fc218314f451a56bd86ea692b79777fed86f1d6169bebb14dbec243',
      'results/study.json':'cedc1d1b348ad1f3de4a86f5a1b3186c37d00931f154d43618e692ea743ee32c',
      'results/audit.json':'7ade2668701f71d342c4fee105ae1a3f19a7c81e153867c767f7a7f4db1aabfb'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def pack(x):
    if isinstance(x,Q): return str(x)
    if isinstance(x,dict): return {k:pack(v) for k,v in x.items()}
    return [pack(v) for v in x] if isinstance(x,(list,tuple)) else x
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
    with p.open('xb') as f: f.write(raw)
def parameters(p):
    if set(p)!=set(NAMES): raise ValueError('parameter names')
    out=tuple(Q(p[n]) for n in NAMES)
    if min(out)<=0: raise ValueError('positive parameters')
    return out
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path); obj=importlib.util.module_from_spec(spec); spec.loader.exec_module(obj); return obj
def parent():
    for n,h in PINS.items():
        if sha(PARENT/n)!=h: raise ValueError('parent identity:'+n)
    report=load(PARENT/'results/study.json'); audit=load(PARENT/'results/audit.json')
    if report['status']!=audit['status'] or report['status']!='PASS' or audit['study_sha256']!=PINS['results/study.json']: raise ValueError('parent acceptance')
    b=report['tape']; p=PARENT/b['path']
    if b['path']!='results/tape.json.gz' or p.is_symlink() or p.stat().st_size!=b['gzip_bytes'] or sha(p)!=b['gzip_sha256']: raise ValueError('parent tape container')
    with gzip.open(p,'rb') as f: raw=f.read(8388609)
    if len(raw)!=b['canonical_bytes'] or hashlib.sha256(raw).hexdigest()!=b['canonical_sha256']: raise ValueError('parent tape canonical')
    tape=decode(raw)
    if (len(tape['responses']),len(tape['views']),len(tape['pairs']))!=(1328,1152,1944): raise ValueError('complete parent cohort')
    return tape
def checked(pin):
    if sha(HERE/'freeze.json')!=pin: raise ValueError('external freeze identity')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p)!=h: raise ValueError('source identity:'+n)
    return load(HERE/'protocol.json')
def tape(obj,mode):
    raw=encoded(obj); p=HERE/'results/tape.json.gz'
    if len(raw)>67108864: raise ValueError('64MiB canonical tape cap')
    if mode=='capture':
        p.parent.mkdir(parents=True,exist_ok=True)
        compressed=gzip.compress(raw,mtime=0)
        if len(compressed)>12582912: raise ValueError('12MiB compressed cap')
        with p.open('xb') as f: f.write(compressed)
    else:
        with gzip.open(p,'rb') as f: before=f.read(67108865)
        if before!=raw: raise ValueError('logical tape replay differs')
    return {'path':'results/tape.json.gz','canonical_bytes':len(raw),'canonical_sha256':hashlib.sha256(raw).hexdigest(),'gzip_bytes':p.stat().st_size,'gzip_sha256':sha(p)}
def read_tape(b):
    p=HERE/b['path']
    if b['path']!='results/tape.json.gz' or p.is_symlink() or p.stat().st_size!=b['gzip_bytes'] or sha(p)!=b['gzip_sha256']: raise ValueError('tape container')
    with gzip.open(p,'rb') as f: raw=f.read(67108865)
    if len(raw)>67108864 or len(raw)!=b['canonical_bytes'] or hashlib.sha256(raw).hexdigest()!=b['canonical_sha256']: raise ValueError('canonical tape identity')
    obj=decode(raw)
    if raw!=encoded(obj): raise ValueError('noncanonical tape')
    return obj

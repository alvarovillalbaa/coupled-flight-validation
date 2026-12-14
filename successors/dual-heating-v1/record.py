"""Strict exact-transfer records and preserved source bindings."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; OWNER=HERE.parents[1]; VERSION='ae06/dual-heating/1.0.0'
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def strings(obj):
    if isinstance(obj,Q): return str(obj)
    if isinstance(obj,dict): return {k:strings(v) for k,v in obj.items()}
    return [strings(v) for v in obj] if isinstance(obj,(list,tuple)) else obj
def fractions(obj):
    if isinstance(obj,dict): return Q(obj['$q']) if set(obj)=={'$q'} else {k:fractions(v) for k,v in obj.items()}
    return [fractions(v) for v in obj] if isinstance(obj,list) else obj
def encoded(obj): return (json.dumps(strings(obj),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def load(path):
    def unique(items):
        out={}
        for k,v in items:
            if k in out: raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(path.read_bytes(),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def exclusive(path,obj):
    raw=encoded(obj)
    if len(raw)>8388608: raise ValueError('8MiB report cap')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream: stream.write(raw)
def checked(pin):
    if sha(HERE/'freeze.json')!=pin: raise ValueError('external freeze differs')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for name,h in mapping.items():
            p=Path(name); target=base/p
            if p.is_absolute() or '..' in p.parts or target.is_symlink() or not target.resolve().is_relative_to(base) or sha(target)!=h:
                raise ValueError('source identity/path differs:'+name)
    return load(HERE/'protocol.json')
def source(protocol):
    path=OWNER/protocol['parent_report']; result=fractions(load(path))
    if result['status']!='PASS' or len(result['cases'])!=576: raise ValueError('whole source cohort differs')
    return result

"""Bind the accepted single-coordinate obstructions and exact source cards."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent/'local-thermal-obstruction-v1'
VERSION = 'ae06/excitation-obstruction/1.0.0'
PINS = {'freeze.json':'94d267e9544d0672e3d0872d55a5942d85eaf9039126e5fe0981fa66f841b5ae',
        'protocol.json':'5eca60d3d28dbf721a7ae401aebc839c48669479da02737b277d51cf7d3df17e',
        'results/study.json':'47d509be0ec5cd3a5e07efdad9af10dfb4c76758061b78c8f462385da6de2a85',
        'results/audit.json':'035a4d3236aa3e515e9fe1bb423084edc89265d50425033bff833f2045a96564',
        'results/tape.json.gz':'11c05b84f0424718808c0c46332725749a1184f5ef92a7f14d8b1a01fd6cb6eb'}
spec = importlib.util.spec_from_file_location('_excitation_local_parent',PARENT/'record.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sha,load,write,encoded,digest,child = old.sha,old.load,old.write,old.encoded,old.digest,old.child
NAMES = old.parent.NAMES


def need(condition,message):
    if not condition:
        raise ValueError(message)


def checked(pin):
    path = HERE/'freeze.json'
    need(sha(path) == pin,'external freeze identity')
    freeze = load(path)
    need(freeze['version'] == VERSION and freeze['before_first_complete_matrix'],'registered local version')
    for base,files in [(HERE,freeze['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in files.items():
            need(sha(child(base,n)) == h,'bound source '+n)
    p = load(HERE/'protocol.json')
    need(p['version'] == VERSION and p['source_cards'] == 1328 and p['directions'] == ['Cc','h'],'fixed cohort')
    return p


def sources(p):
    for n,h in PINS.items():
        need(sha(child(PARENT,n)) == h,'parent identity '+n)
    prior = old.checked(PINS['freeze.json'])
    stage,proof = [load(PARENT/f'results/{x}.json') for x in ('study','audit')]
    need(stage['status'] == proof['status'] == 'PASS' and stage['counts'] == proof['counts'] and
         stage['freeze_sha256'] == proof['freeze_sha256'] == PINS['freeze.json'] and
         proof['study_sha256'] == PINS['results/study.json'],'accepted source audit')
    need(stage['tape']['gzip_sha256'] == PINS['results/tape.json.gz'],'pinned source tape')
    for key in ('source_cards','directions','scale','relative_diameter','error_budgets_K'):
        need(p[key] == prior[key],'shared domain '+key)
    need(p['reference_peak_W'] == prior['heat_W'] and p['reference_horizon_s'] == prior['times_s'][-1],
         'unchanged reference peak and horizon')
    cards,_ = old.source(prior)
    rows = old.read_tape(stage['tape'])['rows']
    need(len(cards) == len(rows) == p['source_cards'],'complete cards and inherited controls')
    return stage,cards,rows,prior['times_s']


def header(pin,p,stage):
    return {'status':'PASS','version':VERSION,'freeze_sha256':pin,'parent_pins':PINS,
            'source_tape_canonical_sha256':stage['tape']['canonical_sha256'],
            'source_step_counts':stage['counts'],'units':p['units'],'limits':p['limits'],
            'sampling':p['sampling'],'actuation':p['actuation'],
            'physical_validation':False,'new_measurements':0,'operating_authority':'none'}

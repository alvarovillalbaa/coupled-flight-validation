"""Reopen the matched excitation study and its original thermal cards."""

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent/'excitation-obstruction-v1'


def module(name, path):
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


record = module('_long_horizon_excitation_parent',PARENT/'record.py')
AMBIGUOUS = 'AMBIGUOUS_AT_EVERY_HORIZON'
FINITE = 'SEPARATION_EXISTS_AT_FINITE_HORIZON'
OPEN = 'UNRESOLVED'


def source(protocol):
    pins = protocol['source_files_sha256']
    for name,sha in pins.items():
        record.need(record.sha(record.child(OWNER,name))==sha,'source binding '+name)
    parent_pin = pins['successors/excitation-obstruction-v1/freeze.json']
    earlier = record.checked(parent_pin)
    for name in ('source_cards','directions','scale','relative_diameter','error_budgets_K',
                 'reference_peak_W','reference_horizon_s'):
        record.need(earlier[name]==protocol[name],'matched source domain '+name)
    study, audit = [record.load(PARENT/'results'/f'{n}.json') for n in ('study','audit')]
    record.need(study['status']==audit['status']=='PASS' and study['counts']==audit['counts'] and
                study['freeze_sha256']==audit['freeze_sha256']==parent_pin and
                audit['study_sha256']==pins['successors/excitation-obstruction-v1/results/study.json'],
                'accepted waveform study and audit')
    _,cards,_,_ = record.sources(earlier)
    for card,old in zip(cards,study['rows'],strict=True):
        record.need(card['parameter_index']==old['parameter_index'] and
                    record.digest(card['parameters'])==old['source_parameters_sha256'],'same parameter card')
        yield card,old

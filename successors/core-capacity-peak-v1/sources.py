"""Authenticate the prior long-horizon cohort and numerical readers."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent/'long-horizon-thermal-v1'
sys.path.insert(0,str(PARENT))
import inputs as previous
import positive_step as primary
import check_long_horizon
sys.path.pop(0)

record = previous.record
AMBIGUOUS, FINITE, OPEN = previous.AMBIGUOUS, previous.FINITE, previous.OPEN


def source(p):
    pins = p['source_files_sha256']
    for n,digest in pins.items():
        record.need(record.sha(record.child(OWNER,n))==digest,'source identity '+n)
    freeze = record.load(PARENT/'freeze.json')
    for name,digest in freeze['files_sha256'].items():
        record.need(record.sha(record.child(PARENT,name))==digest,'parent freeze '+name)
    old = record.load(PARENT/'protocol.json')
    for name in ('source_cards','scale','relative_diameter','reference_peak_W','error_budgets_K'):
        record.need(p[name]==old[name],'retained source domain '+name)
    stage, audit = [record.load(PARENT/'results'/f'{n}.json') for n in ('study','audit')]
    parent_pin = pins['successors/long-horizon-thermal-v1/freeze.json']
    record.need(stage['status']==audit['status']=='PASS' and stage['counts']==audit['counts'] and
                stage['freeze_sha256']==audit['freeze_sha256']==parent_pin,'verified parent artifacts')
    record.need(stage['counts']['status_by_budget_and_direction']['1/10000000|Cc|UNRESOLVED']==
                p['source_unresolved_lower_error'],'same prior unresolved cohort')
    for (card,excitation),prior in zip(previous.source(old),stage['rows'],strict=True):
        record.need(card['parameter_index']==prior['parameter_index'] and
                    excitation['source_parameters_sha256']==prior['source_parameters_sha256'],
                    'same original card and candidate')
        yield card,prior

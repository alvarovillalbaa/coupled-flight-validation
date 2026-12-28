"""Capture or replay the frozen core-capacity peak and duration matrix."""

import argparse
import json

from check_peak import audit
from sources import HERE, record, source
from study import rows, totals


def artifact(path,result,capture):
    if capture:
        record.write(path,result)
    else:
        record.need(record.encoded(result)==path.read_bytes(),'exact replay '+path.name)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=('capture','replay'))
    cli.add_argument('--freeze-sha256',required=True)
    args = cli.parse_args()
    freeze = HERE/'freeze.json'
    record.need(record.sha(freeze)==args.freeze_sha256,'external protocol identity')
    f = record.load(freeze)
    for name,digest in f['files_sha256'].items():
        record.need(record.sha(record.child(HERE,name))==digest,'frozen file '+name)
    p = record.load(HERE/'protocol.json')
    record.need(p['version']==f['version'] and p['source_files_sha256']==f['source_files_sha256']
                and f['before_first_complete_matrix'],'registered study')
    capture = args.mode=='capture'
    directory = HERE/'results'
    if capture:
        directory.mkdir()
        record.write(directory/'first-attempt.json',{'freeze_sha256':args.freeze_sha256,'exclusive':True})
    cards = list(source(p))
    ledger = list(rows(p,cards))
    record.need(len(ledger)==p['source_cards'],'complete source cohort')
    result = {'status':'PASS','version':p['version'],'freeze_sha256':args.freeze_sha256,'counts':totals(ledger),
              'rows':ledger,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    artifact(directory/'study.json',result,capture)
    audited = audit(p,result,cards)
    artifact(directory/'audit.json',audited,capture)
    print(json.dumps({'status':'PASS','counts':result['counts'],'scientific_sha256':
                      {n:record.sha(directory/f'{n}.json') for n in ('study','audit')}},sort_keys=True))


if __name__=='__main__':
    main()

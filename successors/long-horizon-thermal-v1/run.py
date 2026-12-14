"""Capture or exactly replay the six-parameter thermal comparison."""

import argparse
import json

from inputs import HERE, record, source
from study import rows, totals
from check_long_horizon import audit


def record_result(path, data, capture):
    if capture:
        record.write(path,data)
    else:
        record.need(record.encoded(data)==path.read_bytes(),'exact scientific replay: '+path.name)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=('capture','replay'))
    cli.add_argument('--freeze-sha256',required=True)
    args = cli.parse_args()
    freeze_path = HERE/'freeze.json'
    record.need(record.sha(freeze_path)==args.freeze_sha256,'external protocol identity')
    freeze = record.load(freeze_path)
    for name,sha in freeze['files_sha256'].items():
        record.need(record.sha(record.child(HERE,name))==sha,'verified frozen file '+name)
    p = record.load(HERE/'protocol.json')
    record.need(p['version']==freeze['version'] and p['source_files_sha256']==freeze['source_files_sha256']
                and freeze['before_first_complete_matrix'],'frozen study design')
    out = HERE/'results'
    capture = args.mode=='capture'
    if capture:
        out.mkdir()
        record.write(out/'first-attempt.json',{'freeze_sha256':args.freeze_sha256,'exclusive':True})
    cards = list(source(p))
    ledger = list(rows(p,cards))
    record.need(len(ledger)==p['source_cards'],'all frozen cards')
    result = {'status':'PASS','version':p['version'],'freeze_sha256':args.freeze_sha256,'counts':totals(ledger),
              'rows':ledger,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
    record_result(out/'study.json',result,capture)
    certificate = audit(p,result,cards)
    record_result(out/'audit.json',certificate,capture)
    print(json.dumps({'status':'PASS','counts':result['counts'],'scientific_sha256':
                      {n:record.sha(out/f'{n}.json') for n in ('study','audit')}},sort_keys=True))


if __name__=='__main__':
    main()

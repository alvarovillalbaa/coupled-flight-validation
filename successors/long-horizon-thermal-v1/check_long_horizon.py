"""Audit the mode limits and duration signs with a signed exponential."""

from fractions import Fraction as Q
from math import factorial
import sys

from inputs import AMBIGUOUS, FINITE, OPEN, HERE, module, record


def independent():
    path = HERE.parent/'finite-sensor-heat-v1'
    sys.path.insert(0,str(path))
    try:
        return module('_long_horizon_signed_audit',path/'audit.py')
    finally:
        sys.path.pop(0)


def audit(p,report,source):
    checker = independent()
    peak,scale = Q(p['reference_peak_W']),Q(p['scale'])
    exp_lower = sum(Q(1,factorial(n)) for n in range(p['exp_one_lower_degree'],-1,-1))
    response_checks = 0
    audited = 0
    for (card,old),row in zip(source,report['rows'],strict=True):
        record.need(row['parameter_index']==card['parameter_index'] and
                    row['source_parameters_sha256']==old['source_parameters_sha256'],'independent source identity')
        model = tuple(Q(card['parameters'][n]) for n in record.NAMES)
        alt_h = (*model[:-1],model[-1]*scale)
        alt_c = (model[0]*scale,*model[1:])
        d0,n0 = checker.transfers(model)
        dh,nh = checker.transfers(alt_h)
        dc,_ = checker.transfers(alt_c)
        bath = n0[0]/d0[0]-nh[0]/dh[0]
        area = (alt_c[0]-model[0])/model[-1]**2
        generalized_trace = d0[1]/d0[0]+dc[1]/dc[0]
        core = (area/generalized_trace,2*area*model[-1]/(exp_lower*sum(model[:3])))
        record.need(bath==row['bath_steady_gain_K_per_W'] and core==row['core_gain_enclosure_K_per_W'],
                    'independent DC gain and first moment')
        for i,(budget,eps) in enumerate(zip(row['budgets'],map(Q,p['error_budgets_K']),strict=True)):
            critical = 2*eps/peak
            expected_h = AMBIGUOUS if bath<=critical else FINITE
            expected_c = AMBIGUOUS if core[1]<=critical else FINITE if core[0]>critical else OPEN
            record.need(Q(budget['epsilon_K'])==eps and budget['h_status']==expected_h and
                        budget['Cc_status']==expected_c and budget['bath_critical_peak_W']==2*eps/bath and
                        budget['core_critical_peak_enclosure_W']==[2*eps/core[1],2*eps/core[0]],
                        'independent classifications and critical peaks')
            record.need(budget['prior_bath_necessary_duration_s']==
                        old['directions']['h']['budgets'][i]['duration_threshold_at_peak_s'],'prior duration proof retained')
            bracket = budget['bath_threshold']
            if bracket is None:
                continue
            lo,hi = bracket['time_bracket_s']
            record.need(expected_h==FINITE and 0<=lo<hi<=p['largest_doubling_horizon_s'],'valid directed bracket')
            for name,t in (('lower',lo),('upper',hi)):
                opts = p['independent_taylor_bits'],p['independent_taylor_degree']
                a,b = checker.independent_response(model,Q(t),*opts)[-1]
                c,d = checker.independent_response(alt_h,Q(t),*opts)[-1]
                enclosure = bracket[f'step_gap_at_{name}_K_per_W']
                other = max(Q(0),a-d),min(bath,b-c)
                record.need(max(enclosure[0],other[0])<=min(enclosure[1],other[1]),'overlapping directed gap enclosures')
                if name=='lower':
                    record.need(max(enclosure[1],other[1])<=critical,'lower time still admits common reading')
                else:
                    record.need(min(enclosure[0],other[0])>critical,'upper time separates at reference peak')
                response_checks += 1
        audited += 1
    return {'status':'PASS','freeze_sha256':report['freeze_sha256'],'counts':report['counts'],
            'independent_DC_and_moment_cards':audited,'independent_duration_endpoint_checks':response_checks,
            'physical_validation':False}

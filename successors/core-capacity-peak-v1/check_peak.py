"""Check peak and time certificates using the signed state-response solver."""

from fractions import Fraction as Q
from functools import cache

from sources import AMBIGUOUS, FINITE, OPEN, check_long_horizon, record


def signed_observations(p,model,alternative,checker):
    g_cm = model[4]/model[2]
    opts = p['independent_bits'],p['independent_degree']

    @cache
    def at(t):
        _,(sl,sh),(ml,mh) = checker.independent_response(model,Q(t),*opts)
        _,(asl,ash),(aml,amh) = checker.independent_response(alternative,Q(t),*opts)
        q = max(Q(0),ml-amh),mh-aml
        derivative = g_cm*(sl-mh-ash+aml),g_cm*(sh-ml-asl+amh)
        return q,derivative

    return at


def audit(p,study,source):
    checker = check_long_horizon.independent()
    audited_peaks = audited_times = audited_budgets = 0
    for (card,previous),row in zip(source,study['rows'],strict=True):
        record.need(row['parameter_index']==card['parameter_index'] and
                    row['source_parameters_sha256']==previous['source_parameters_sha256'],'same audited model identity')
        model = tuple(Q(card['parameters'][n]) for n in record.NAMES)
        alt = (Q(p['scale'])*model[0],*model[1:])
        observed = signed_observations(p,model,alt,checker)
        lo,hi = row['mode_bracket_s']
        ql,dl = observed(lo)
        qr,dr = observed(hi)
        record.need(0<lo<hi and ql[0]>0 and dl[0]>0 and dr[1]<0,'independent strict mode bracket')
        z = dl[1]*(hi-lo)/ql[0]
        record.need(0<z<1,'finite independent tangent')
        mlo,mhi = row['peak_step_gap_K_per_W']
        record.need(mlo<=max(ql[0],qr[0])<=ql[1]/(1-z)<=mhi,'independent maximum enclosure')
        audited_peaks += 1
        for item,old,key in zip(row['budgets'],previous['budgets'],p['error_budgets_K'],strict=True):
            epsilon = Q(key)
            target = 2*epsilon/Q(p['reference_peak_W'])
            expected = AMBIGUOUS if 2*mhi<=target else FINITE if 2*mlo>target else OPEN
            record.need(item['epsilon_K']==key==old['epsilon_K'] and item['prior_status']==old['Cc_status'] and
                        item['status']==expected and item['critical_peak_bracket_W']==[epsilon/mhi,epsilon/mlo],
                        'audited all-time decision and critical power')
            audited_budgets += 1
            duration = item['duration']
            if duration is None:
                continue
            low_t,high_t = duration['time_bracket_s']
            record.need(expected==FINITE and 0<=low_t<high_t<=p['maximum_horizon_s'],'valid separation search bracket')
            lag = duration['upper_time_switch_lag_s']
            qlow,_ = observed(low_t)
            qhigh,_ = observed(high_t)
            high_cap = qlow[1] if low_t<=lo else 2*mhi-qlow[0]
            witness = qhigh[0]
            if lag is not None:
                record.need(lag in (lo,hi) and lag<=high_t,'registered reversal lag')
                witness = 2*observed(lag)[0][0]-qhigh[1]
            record.need(high_cap<=duration['lower_time_optimal_gain_upper_K_per_W']<=target and
                        witness>=duration['upper_time_attainable_gain_lower_K_per_W']>target,
                        'firm lower refusal and explicit separating input')
            audited_times += 2
    return {'status':'PASS','freeze_sha256':study['freeze_sha256'],'counts':study['counts'],
            'independent_mode_signs':2*audited_peaks,'independent_peak_enclosures':audited_peaks,
            'independent_budget_decisions':audited_budgets,'independent_duration_inequalities':audited_times,
            'physical_validation':False}

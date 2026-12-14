"""Exact steady gains and conservative all-horizon core bounds."""

from collections import Counter
from fractions import Fraction as Q
from math import factorial

from inputs import AMBIGUOUS, FINITE, OPEN, record
from positive_step import gap


def moment(model):
    cc,cs,cm,k,g,h = model
    return (cc+cs+cm)/h+cc/k+cm/g


def core_gain(model,scale,exp_degree):
    cc,cs,cm,_,_,h = model
    alternative = (cc*scale,*model[1:])
    area = (scale-1)*cc/h**2
    mean = moment(model)+moment(alternative)
    exp_lower = sum(Q(1,factorial(n)) for n in range(exp_degree+1))
    return area/mean,2*area*h/(exp_lower*(cc+cs+cm))


def classify(gain,peak,epsilon):
    if peak*gain[1]<=2*epsilon:
        return AMBIGUOUS
    if peak*gain[0]>2*epsilon:
        return FINITE
    return OPEN


def bath_threshold(model,alternative,target,p):
    limit = p['largest_doubling_horizon_s']
    lo,hi = 0,1
    low_gap = (Q(0),Q(0))
    high_gap = gap(model,alternative,hi,p)
    while high_gap[0]<=target and hi<limit:
        if high_gap[1]<=target:
            lo,low_gap = hi,high_gap
        hi = min(2*hi,limit)
        high_gap = gap(model,alternative,hi,p)
    if high_gap[0]<=target:
        return None
    while hi-lo>1:
        middle = (lo+hi)//2
        midpoint_gap = gap(model,alternative,middle,p)
        if midpoint_gap[0]>target:
            hi,high_gap = middle,midpoint_gap
        elif midpoint_gap[1]<=target:
            lo,low_gap = middle,midpoint_gap
        else:
            # A directed interval touching the target must not choose a sign.
            break
    return {'time_bracket_s':[lo,hi],'step_gap_at_lower_K_per_W':low_gap,
            'step_gap_at_upper_K_per_W':high_gap}


def rows(p,source):
    peak,a = Q(p['reference_peak_W']),Q(p['scale'])
    for card,old in source:
        model = tuple(Q(card['parameters'][n]) for n in record.NAMES)
        record.need(min(model)>0 and a-1>Q(p['relative_diameter']),'positive card and strict diameter')
        alt = (*model[:-1],a*model[-1])
        bath = 1/model[-1]-1/alt[-1]
        core = core_gain(model,a,p['exp_one_lower_degree'])
        budgets = []
        for i,epsilon in enumerate(map(Q,p['error_budgets_K'])):
            bath_status = classify((bath,bath),peak,epsilon)
            target = 2*epsilon/peak
            threshold = bath_threshold(model,alt,target,p) if bath_status==FINITE else None
            prior = old['directions']['h']['budgets'][i]
            record.need(Q(prior['epsilon_K'])==epsilon,'same earlier risk budget')
            budgets.append({'epsilon_K':str(epsilon),'h_status':bath_status,'Cc_status':classify(core,peak,epsilon),
                            'bath_critical_peak_W':2*epsilon/bath,'core_critical_peak_enclosure_W':
                            [2*epsilon/core[1],2*epsilon/core[0]],'bath_threshold':threshold,
                            'prior_bath_necessary_duration_s':prior['duration_threshold_at_peak_s']})
        yield {'parameter_index':card['parameter_index'],'source_parameters_sha256':old['source_parameters_sha256'],
               'core_gain_enclosure_K_per_W':core,'bath_steady_gain_K_per_W':bath,'budgets':budgets}


def totals(rows):
    return {'cards':len(rows),'alternatives':2*len(rows),'budget_decisions':sum(2*len(r['budgets']) for r in rows),
            'bath_duration_brackets':sum(b['bath_threshold'] is not None for r in rows for b in r['budgets']),
            'adjacent_integer_brackets':sum(b['bath_threshold'] is not None and
                 b['bath_threshold']['time_bracket_s'][1]-b['bath_threshold']['time_bracket_s'][0]==1
                 for r in rows for b in r['budgets']),
            'status_by_budget_and_direction':dict(Counter(f"{b['epsilon_K']}|{d}|{b[f'{d}_status']}"
                for r in rows for b in r['budgets'] for d in ('Cc','h')))}

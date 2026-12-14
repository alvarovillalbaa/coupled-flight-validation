"""Evaluate all source cards with directed peak and time brackets."""

from collections import Counter
from fractions import Fraction as Q

from peak import first_time, mode_bracket, observations, peak_bounds, status
from sources import FINITE, OPEN, record


def evaluate_model(p, model, at=None):
    scale, power = Q(p['scale']),Q(p['reference_peak_W'])
    targets = [2*Q(e)/power for e in p['error_budgets_K']]
    if at is None:
        at = observations(p, model, (scale*model[0],*model[1:]))
    horizon = p['maximum_horizon_s']
    for bits in (p['mode_time_bits'],p['refined_mode_time_bits']):
        mode = mode_bracket(at,bits,horizon)
        peak,switch = peak_bounds(at,mode)
        results = []
        for target in targets:
            classification = status(peak,target)
            duration = first_time(target,at,mode,peak,switch,horizon) if classification==FINITE else None
            results.append((classification,duration))
        complete = all(s!=OPEN and (s!=FINITE or (d is not None and
                       d['time_bracket_s'][1]-d['time_bracket_s'][0]==1)) for s,d in results)
        if complete:
            break
    return mode,peak,results


def rows(p, source):
    for card,old in source:
        model = tuple(Q(card['parameters'][n]) for n in record.NAMES)
        record.need(min(model)>0,'positive thermal model')
        mode,peak,results = evaluate_model(p,model)
        left,right = map(Q,old['core_gain_enclosure_K_per_W'])
        record.need(left<=2*peak[0]<=2*peak[1]<=right,'tighter all-horizon gain than prior certificate')
        budgets = []
        for (classification,duration),previous,epsilon in zip(results,old['budgets'],p['error_budgets_K'],strict=True):
            record.need(previous['epsilon_K']==epsilon and previous['Cc_status'] in (OPEN,classification),
                        'same budget and preserved prior decision')
            eps = Q(epsilon)
            budgets.append({'epsilon_K':epsilon,'prior_status':previous['Cc_status'],'status':classification,
                            'critical_peak_bracket_W':[eps/peak[1],eps/peak[0]],'duration':duration})
        yield {'parameter_index':old['parameter_index'],'source_parameters_sha256':old['source_parameters_sha256'],
               'mode_bracket_s':mode,'peak_step_gap_K_per_W':peak,'budgets':budgets}


def totals(rows):
    entries = [b for row in rows for b in row['budgets']]
    times = [b['duration']['time_bracket_s'] for b in entries if b['duration'] is not None]
    return {'cards':len(rows),'budget_decisions':len(entries),'duration_brackets':len(times),
            'adjacent_duration_brackets':sum(b-a==1 for a,b in times),
            'status_by_budget':dict(Counter(f"{b['epsilon_K']}|{b['status']}" for b in entries)),
            'previous_unresolved_outcomes':dict(Counter(b['status'] for b in entries if b['prior_status']==OPEN))}

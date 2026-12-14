"""Construct exact bounds on every bounded sensor heat history."""
from fractions import Fraction as Q

import record


def impulse(theta,a):
    cc,cs,cm,k,g,h = (theta[n] for n in record.NAMES)
    return {'Cc':(4,(1-1/a)*g*g*k*k/(24*cc*cs**2*cm**2)),
            'h':(3,(a-1)*g*g*h/(6*cs**2*cm**2))}


def moment_bound(t,peak,energy,n):
    record.need(t >= 0 and peak >= 0 and energy >= 0 and n >= 0,'nonnegative heat budget')
    if peak == 0:
        return Q(0)
    ending = max(Q(0), t-energy/peak)
    return peak*(t**(n+1)-ending**(n+1))/(n+1)


def duration_bracket(target,power,bits,limit):
    record.need(target > 0 and bits > 0 and limit > 0,'positive duration inversion')
    divisor = 1<<bits
    request = target*divisor**power
    lo,hi = 0,limit*divisor
    record.need(hi**power >= request,'necessary-duration bracket limit')
    while hi-lo > 1:
        mid = (lo+hi)//2
        if mid**power < request:
            lo = mid
        else:
            hi = mid
    return [Q(lo,divisor),Q(hi,divisor)]


def row(card,old,p,times):
    theta = {n:Q(card['parameters'][n]) for n in record.NAMES}
    a,peak = Q(p['scale']),Q(p['reference_peak_W'])
    T = Q(p['reference_horizon_s'])
    record.need(set(theta) == set(card['parameters']) and min(theta.values()) > 0 and
                tuple(map(Q,card['observations_K'][0])) == (0,0) and
                a-1 > Q(p['relative_diameter']),'source model and strict diameter')
    record.need(card['parameter_index'] == old['parameter_index'] and
                record.digest(card['parameters']) == old['source_parameters_sha256'] and
                record.digest(card['observations_K']) == old['source_observations_sha256'],'exact inherited card')
    results = {}
    for name,(order,coeff) in impulse(theta,a).items():
        radius = coeff*peak*T**(order+1)/(2*(order+1))
        caps = [coeff*peak*t**(order+1)/(order+1) for t in times]
        record.need(record.encoded(caps) == record.encoded(old['cases'][name]['caps_K']),'source step-cap specialization')
        budgets = []
        for e in map(Q,p['error_budgets_K']):
            threshold = 2*e/coeff
            budgets.append({'epsilon_K':e,'reference_peak_refutes':radius <= e,
                            'peak_threshold_at_horizon_W':threshold*(order+1)/T**(order+1),
                            'energy_threshold_at_horizon_J':threshold/T**order,
                            'duration_threshold_at_peak_s':duration_bracket(threshold*(order+1)/peak,order+1,
                                p['necessary_duration_dyadic_bits'],p['maximum_duration_bracket_s'])})
        energy_caps = [coeff*moment_bound(T,peak,Q(E),order)/2 for E in p['reference_energy_J']]
        results[name] = {'replacement':a*theta[name],'kernel_power':order,'kernel_coefficient':coeff,
                         'reference_peak_radius_K':radius,'reference_combined_radii_K':energy_caps,'budgets':budgets}
    return {'parameter_index':card['parameter_index'],'source_parameters_sha256':old['source_parameters_sha256'],
            'source_step_row_sha256':record.digest(old),'directions':results}


def run(pin,p):
    stage,cards,old,times = record.sources(p)
    rows = [row(c,w,p,times) for c,w in zip(cards,old,strict=True)]
    combined = []
    for i,e in enumerate(map(Q,p['error_budgets_K'])):
        flags = {n:sum(r['directions'][n]['budgets'][i]['reference_peak_refutes'] for r in rows)
                 for n in p['directions']}
        by_energy = [{n:sum(r['directions'][n]['reference_combined_radii_K'][j] <= e for r in rows)
                      for n in p['directions']} for j in range(len(p['reference_energy_J']))]
        combined.append({'epsilon_K':e,'peak_only':flags,'by_energy':by_energy})
    size = len(rows)*len(p['directions'])
    return {**record.header(pin,p,stage),'rows':rows,'budgets':combined,
            'counts':{'cards':len(rows),'alternatives':size,'same_step_cap_checks':size*len(times),
                      'peak_budget_decisions':size*len(combined),
                      'combined_budget_decisions':size*len(combined)*len(p['reference_energy_J']),
                      'duration_enclosures':size*len(combined)}}

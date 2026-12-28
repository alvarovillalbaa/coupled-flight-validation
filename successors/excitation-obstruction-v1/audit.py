"""Rebuild path factors, input moments and strict threshold brackets."""
from fractions import Fraction as Q
from math import comb, factorial

import record


def match(actual,expected,reason):
    record.need(record.encoded(actual) == record.encoded(expected),reason)


def path_factors(theta,a):
    cc,cs,cm,k,g,h = (theta[n] for n in record.NAMES)
    surface_impulse = g/(cs*cm)
    return_steps = {'Cc':(2,k*g/(2*cs*cm)), 'h':(1,g/cm)}
    changes = {'Cc':k/cc-k/(a*cc), 'h':a*h/cs-h/cs}
    result = {}
    for name,(depth,return_factor) in return_steps.items():
        beta = Q(factorial(depth),factorial(depth+2))
        result[name] = (depth+2,surface_impulse*changes[name]*return_factor*beta)
    return result


def early_moment(T,P,E,degree):
    if not P:
        return Q(0)
    width = min(T,E/P)
    return P*sum((-1)**i*comb(degree,i)*T**(degree-i)*width**(i+1)/(i+1) for i in range(degree+1))


def bracket(interval,target,power,resolution,limit):
    a,b = map(Q,interval)
    record.need(0 <= a < b <= limit and b-a == resolution and (a/resolution).denominator == 1,
                'complete duration bracket geometry')
    record.need(a**power < target <= b**power,'closed upper and strict lower duration signs')


def evaluate(report,pin,study_sha,p):
    stage,cards,source,times = record.sources(p)
    for k,v in record.header(pin,p,stage).items():
        match(report[k],v,'complete source and claim header')
    a,peak,T = Q(p['scale']),Q(p['reference_peak_W']),Q(p['reference_horizon_s'])
    eps = list(map(Q,p['error_budgets_K']))
    energies = list(map(Q,p['reference_energy_J']))
    resolution = Q(1,1<<p['necessary_duration_dyadic_bits'])
    record.need(a-1 > Q(p['relative_diameter']) and peak > 0 and T > 0 and
                all(e > 0 for e in eps) and energies == sorted(set(energies)) and
                0 < min(energies) and max(energies) == T*peak,'fixed strict and closed budget semantics')
    budgets = [{'epsilon_K':e,'peak_only':dict.fromkeys(p['directions'],0),
                'by_energy':[dict.fromkeys(p['directions'],0) for _ in energies]} for e in eps]
    anchors = durations = 0
    for index,(card,old,row) in enumerate(zip(cards,source,report['rows'],strict=True)):
        record.need(card['parameter_index'] == old['parameter_index'] == row['parameter_index'] == index,
                    'complete source role order')
        record.need(record.digest(card['parameters']) == old['source_parameters_sha256'] and
                    record.digest(card['observations_K']) == old['source_observations_sha256'],
                    'same source parameter and observation digests')
        theta = {k:Q(v) for k,v in card['parameters'].items()}
        record.need(set(theta) == set(record.NAMES) and min(theta.values()) > 0 and
                    list(map(Q,card['observations_K'][0])) == [0,0],'positive zero-start source')
        expected = {}
        for name,(d,factor) in path_factors(theta,a).items():
            src = old['cases'][name]
            points = [factor*peak*Q(t)**(d+1)/(d+1) for t in times]
            match(src['caps_K'],points,'exact original step caps')
            anchors += len(points)
            record.need(Q(src['replacement']) == a*theta[name],'same strict source alternative')
            peak_radius = points[-1]/2
            joint_radii = [factor*early_moment(T,peak,E,d)/2 for E in energies]
            record.need(joint_radii[-1] == peak_radius and 0 < joint_radii[0] < joint_radii[-1],
                        'peak limit and tighter finite energy')
            data = row['directions'][name]
            thresholds = []
            for j,(e,limit) in enumerate(zip(eps,data['budgets'],strict=True)):
                peak_limit = Q(limit['peak_threshold_at_horizon_W'])
                energy_limit = Q(limit['energy_threshold_at_horizon_J'])
                record.need(peak_limit*factor*T**(d+1) == 2*e*(d+1) and
                            energy_limit*factor*T**d == 2*e,'independent peak and energy inverse identities')
                duration = limit['duration_threshold_at_peak_s']
                bracket(duration,2*e*(d+1)/(factor*peak),d+1,resolution,p['maximum_duration_bracket_s'])
                durations += 1
                accepted = peak_radius <= e
                budgets[j]['peak_only'][name] += accepted
                for coll,r in zip(budgets[j]['by_energy'],joint_radii,strict=True):
                    coll[name] += r <= e
                thresholds.append({'epsilon_K':e,'reference_peak_refutes':accepted,
                                    'peak_threshold_at_horizon_W':peak_limit,'energy_threshold_at_horizon_J':energy_limit,
                                    'duration_threshold_at_peak_s':list(map(Q,duration))})
            expected[name] = {'replacement':a*theta[name],'kernel_power':d,'kernel_coefficient':factor,
                              'reference_peak_radius_K':peak_radius,'reference_combined_radii_K':joint_radii,
                              'budgets':thresholds}
        match(row,{'parameter_index':index,'source_parameters_sha256':old['source_parameters_sha256'],
                   'source_step_row_sha256':record.digest(old),'directions':expected},'complete independently reconstructed role')
    match(report['budgets'],budgets,'complete budget decisions')
    size = len(cards)*len(p['directions'])
    counts = {'cards':len(cards),'alternatives':size,'same_step_cap_checks':anchors,
              'peak_budget_decisions':size*len(eps),'combined_budget_decisions':size*len(eps)*len(energies),
              'duration_enclosures':durations}
    match(report['counts'],counts,'complete audit counts')
    return {'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,'counts':counts,
            'exact_independent_path_moments':True,'signed_budget_theorem_in_reference':True,
            'primary_study_imported':False,'formal_proof_checker':False,'physical_validation':False}

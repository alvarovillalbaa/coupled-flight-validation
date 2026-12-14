"""Authored systems and complete paired-coefficient perturbation design."""
from fractions import Fraction as Q


def systems(inputs):
    total = Q(inputs['total_capacity_J_K_exact']); h = Q(inputs['base_convection_W_K_exact']); out = []
    for anchor in inputs['conductance_tau_anchors']:
        for fraction in inputs['core_fractions_exact']:
            alpha = Q(fraction)
            out.append({'id': anchor['id']+'-a'+fraction.replace('/', '_'), 'core': alpha*total, 'surface': (1-alpha)*total,
                        'g': Q(anchor['conductance_W_K_exact']), 'tau': Q(anchor['tau_s_exact']), 'h': h, 'collision': None})
    for definition in inputs['collision_controls']:
        alpha = Q(definition['core_fraction_exact']); core = alpha*total; surface = total-core; g = Q(definition['conductance_W_K_exact'])
        tau = core/g if definition['collision'] == 'Q_double_factor' else core*surface/(g*total)
        out.append({'id': definition['id'], 'core': core, 'surface': surface, 'g': g, 'tau': tau, 'h': h, 'collision': definition['collision']})
    return out


def cases(inputs):
    for system in systems(inputs):
        for ratio in inputs['second_cooling_ratios_exact']:
            yield system, ratio, 'clean', Q(0)
            if Q(ratio) != 1:
                for epsilon in inputs['relative_cubic_perturbations_exact']:
                    for sign in (-1, 1):
                        delta = sign*Q(epsilon)
                        yield system, ratio, 'authored_coefficient_perturbation', delta

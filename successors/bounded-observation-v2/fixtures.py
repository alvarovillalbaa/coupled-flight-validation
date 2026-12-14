"""Owned T2 timing counterexamples; none of these records are measurements."""


def _series(campaign, prediction, samples):
    result = {
        "schema": "ae06-point-series-v2", "campaign_id": campaign,
        "compared_system_id": campaign+"-physical-system",
        "frame_origin_id": campaign+"-local-origin",
        "quantity": "vertical_position", "unit": "m", "frame": "ENU_up",
        "clock": "reference" if prediction else "measurement",
        "clock_relationship_id": "T2-fixed-clock-pair",
        "evidence_class": "synthetic_fixture",
        "provenance": {"source": "urn:ae06:T2:bounded-clock-fixture", "version": "1",
                       "rights_basis": "Owned arithmetic fixture", "allowed_uses": ["research_comparison"],
                       "source_description": "Invented point samples; no instrument", "calibration_reference": "Authored exact bounds; no physical calibration"},
        "samples": ([{"time_s": t, "value_m": value} for t, value in samples] if prediction else
                    [{"time_s": t, "value_m": value, "value_bound_m": 0., "timestamp_bound_s": 0.,
                      "quality": "good", "reason": ""} for t, value in samples]),
    }
    result["reconstruction" if prediction else "uncertainty_semantics"] = (
        "piecewise_linear" if prediction else "simultaneous_absolute_bounds")
    return result


def example():
    knots = [(0., 0.), (5., 0.)]+[(float(t), float(t-5)) for t in range(6, 13)]
    return {
        "schema": "ae06-bounded-observation-request-v2", "request_id": "T2-flat-sync-ambiguous-clock",
        "synchronization_prediction": _series("T2-sync", True, knots),
        "synchronization_observation": _series("T2-sync", False, [(2.5, 0.), (3., 0.)]),
        "evaluation_prediction": _series("T2-evaluation", True, knots),
        "evaluation_observation": _series("T2-evaluation", False, [(8., 1.), (9., 2.)]),
        "protocol": {
            "schema": "ae06-bounded-observation-protocol-v2", "protocol_id": "T2-flat-sync-v2",
            "analysis_class": "exploratory", "registration_reference": "Authored correctness counterexample after legacy outcomes",
            "threshold_basis": "0.3 m arithmetic comparison only; no aircraft accuracy claim",
            "clock_relationship_id": "T2-fixed-clock-pair",
            "offset_transport": "constant_offset_between_registered_campaigns",
            "synchronization_reference_error_semantics": "included_in_sample_value_bounds",
            "offset_domain_s": [0., 2.], "synchronization_campaign_id": "T2-sync",
            "evaluation_campaign_id": "T2-evaluation", "model_calibration_campaign_ids": [],
            "synchronization_sample_times_s": [2.5, 3.], "evaluation_sample_times_s": [8., 9.],
            "minimum_sync_coverage_fraction": 1., "minimum_evaluation_coverage_fraction": 1.,
            "allowed_rmse_m": .3,
        },
    }


def identified_ramp():
    result = example()
    result["request_id"] = "T2-identifiable-ramp"
    knots = [(-10., -10.), (20., 20.)]
    result["synchronization_prediction"] = _series("T2-sync", True, knots)
    result["evaluation_prediction"] = _series("T2-evaluation", True, knots)
    result["synchronization_observation"] = _series("T2-sync", False, [(2., 1.), (4., 3.)])
    result["evaluation_observation"] = _series("T2-evaluation", False, [(6., 5.), (8., 7.)])
    result["protocol"].update(synchronization_sample_times_s=[2., 4.], evaluation_sample_times_s=[6., 8.])
    return result

"""T2 analytic offset inversions, metrology propagation and failure semantics."""

from copy import deepcopy
import json
import math
from fractions import Fraction
import unittest

from bounded_observation import compare, digest
from fixtures import example, identified_ramp, _series


class BoundedClockTests(unittest.TestCase):
    def test_flat_sync_preserves_entire_offset_domain_and_true_zero_error(self):
        result = compare(example())
        self.assertEqual(result["offset_intervals_s"], [[0., 2.]])
        self.assertEqual(result["rmse_enclosure_m"][0], 0.)
        self.assertGreaterEqual(result["rmse_enclosure_m"][1], 2.)
        self.assertEqual(result["conditional_numeric_disposition"], "indeterminate")
        self.assertEqual(result["evaluation_coverage_fraction"], 1.)

    def test_linear_ramp_identifies_known_offset_with_only_declared_padding(self):
        result = compare(identified_ramp())
        self.assertEqual(len(result["offset_intervals_s"]), 1)
        low, high = result["offset_intervals_s"][0]
        self.assertLessEqual(low, 1.)
        self.assertGreaterEqual(high, 1.)
        self.assertLess(high-low, 3e-8)
        self.assertLess(result["rmse_enclosure_m"][1], 3e-8)
        self.assertEqual(result["conditional_numeric_disposition"], "passed")

    def test_disconnected_compatible_offsets_are_never_collapsed(self):
        request = example()
        request["synchronization_prediction"] = _series("T2-sync", True,
            [(-2., 0.), (0., 0.), (1., 1.), (2., 0.), (3., 1.), (4., 0.), (6., 0.)])
        request["synchronization_observation"] = _series("T2-sync", False, [(3., .5), (3.2, .7)])
        request["protocol"].update(offset_domain_s=[0., 3.], synchronization_sample_times_s=[3., 3.2])
        intervals = compare(request)["offset_intervals_s"]
        self.assertEqual(len(intervals), 2)
        self.assertTrue(any(low <= .5 <= high for low, high in intervals))
        self.assertTrue(any(low <= 2.5 <= high for low, high in intervals))
        self.assertFalse(any(low <= 1.5 <= high for low, high in intervals))

    def test_absolute_value_and_timestamp_bounds_combine_without_noise_independence(self):
        request = identified_ramp()
        for row in request["synchronization_observation"]["samples"]:
            row.update(value_bound_m=.2, timestamp_bound_s=.1)
        for row in request["evaluation_observation"]["samples"]:
            row.update(value_bound_m=.3, timestamp_bound_s=.4)
        result = compare(request)
        low, high = result["offset_intervals_s"][0]
        self.assertAlmostEqual(low, .7, places=7)
        self.assertAlmostEqual(high, 1.3, places=7)
        for row in result["rows"]:
            lo, hi = row["residual_enclosure_m"]
            self.assertLessEqual(lo, -1.)
            self.assertGreaterEqual(hi, 1.)
        self.assertAlmostEqual(result["rmse_enclosure_m"][1], 1., places=7)

    def test_shared_offset_enclosure_is_explicitly_not_an_exact_attainable_range(self):
        request = example()
        request["evaluation_prediction"] = _series("T2-evaluation", True, [(-10., -10.), (20., 20.)])
        request["evaluation_observation"] = _series("T2-evaluation", False, [(8., 8.), (9., 7.)])
        result = compare(request)
        self.assertEqual(result["rmse_enclosure_m"][0], 0.)
        # Actual shared-offset minimum is 1 m at delta=1, although the separate
        # residual intervals each contain zero. The returned lower bound is loose.
        for offset in (i/100 for i in range(201)):
            actual = math.sqrt((offset**2+(2-offset)**2)/2)
            self.assertGreaterEqual(actual, result["rmse_enclosure_m"][0])
            self.assertLessEqual(actual, result["rmse_enclosure_m"][1])
        self.assertIn("not an exact attainable", " ".join(result["limits"]))

    def test_absent_missing_rejected_and_imputed_observations_keep_registered_denominator(self):
        for quality in (None, "missing", "rejected", "imputed"):
            request = identified_ramp()
            if quality is None:
                request["evaluation_observation"]["samples"].pop()
            else:
                row = request["evaluation_observation"]["samples"][-1]
                row.update(quality=quality, reason="T2 deliberately unavailable")
                if quality == "missing":
                    row.update(value_m=None, value_bound_m=None, timestamp_bound_s=None)
            with self.subTest(quality=quality):
                result = compare(request)
                self.assertEqual(result["scheduled_evaluation_samples"], 2)
                self.assertEqual(result["paired_evaluation_samples"], 1)
                self.assertEqual(result["evaluation_coverage_fraction"], .5)
                self.assertEqual(result["conditional_numeric_disposition"], "indeterminate")
        request = identified_ramp()
        request["evaluation_observation"]["samples"] = []
        self.assertIsNone(compare(request)["rmse_enclosure_m"])

    def test_missing_sync_never_gains_a_precise_or_admitted_alignment(self):
        request = identified_ramp()
        request["synchronization_observation"]["samples"] = []
        result = compare(request)
        self.assertEqual(result["offset_intervals_s"], [[0., 2.]])
        self.assertEqual(result["synchronization_coverage_fraction"], 0.)
        self.assertEqual(result["alignment_status"], "insufficient_coverage")
        self.assertEqual(result["conditional_numeric_disposition"], "indeterminate")

    def test_incompatible_sync_bounds_do_not_become_model_failure_or_a_selected_offset(self):
        request = identified_ramp()
        request["synchronization_observation"]["samples"][1]["value_m"] = 100.
        result = compare(request)
        self.assertEqual(result["offset_intervals_s"], [])
        self.assertEqual(result["alignment_status"], "incompatible_bounds")
        self.assertIsNone(result["rmse_enclosure_m"])
        self.assertEqual(result["conditional_numeric_disposition"], "indeterminate")

    def test_no_clock_support_is_clipped_or_extrapolated_to_make_coverage(self):
        request = identified_ramp()
        request["synchronization_prediction"]["samples"] = [{"time_s": 1., "value_m": 1.}, {"time_s": 20., "value_m": 20.}]
        with self.assertRaisesRegex(ValueError, "complete registered clock domain"):
            compare(request)
        request = identified_ramp()
        request["evaluation_prediction"]["samples"] = [{"time_s": 5., "value_m": 5.}, {"time_s": 6., "value_m": 6.}]
        result = compare(request)
        self.assertEqual(result["evaluation_coverage_fraction"], 0.)
        self.assertTrue(all(row["reason"] == "outside_reference_support" for row in result["rows"]))

    def test_evaluation_values_cannot_fit_the_clock(self):
        request = identified_ramp()
        before = compare(request)
        for row in request["evaluation_observation"]["samples"]:
            row["value_m"] += 100.
        after = compare(request)
        self.assertEqual(before["offset_intervals_s"], after["offset_intervals_s"])
        self.assertEqual(after["conditional_numeric_disposition"], "failed")

    def test_campaign_clock_metrology_and_provenance_mismatches_are_rejected(self):
        mutations = [lambda r: r["protocol"].update(evaluation_campaign_id="T2-sync"),
                     lambda r: r["protocol"].update(model_calibration_campaign_ids=["T2-evaluation"]),
                     lambda r: r["evaluation_observation"].update(campaign_id="unregistered"),
                     lambda r: r["evaluation_observation"].update(compared_system_id="different-aircraft"),
                     lambda r: r["synchronization_observation"].update(compared_system_id="different-sync-target"),
                     lambda r: r["evaluation_prediction"].update(frame_origin_id="different-altitude-datum"),
                     lambda r: r["evaluation_prediction"].update(frame="NED"),
                     lambda r: r["evaluation_observation"].update(unit="ft"),
                     lambda r: r["evaluation_observation"].update(clock_relationship_id="different-clock"),
                     lambda r: r["synchronization_observation"].update(uncertainty_semantics="standard_deviation"),
                     lambda r: r["protocol"].update(offset_transport="unknown_drift"),
                     lambda r: r["protocol"].update(synchronization_reference_error_semantics="ignored"),
                     lambda r: r["evaluation_observation"]["provenance"].update(rights_basis=""),
                     lambda r: r["evaluation_observation"]["provenance"].update(allowed_uses=[])]
        for mutation in mutations:
            request = identified_ramp()
            mutation(request)
            with self.subTest(request=request), self.assertRaises(ValueError):
                compare(request)

    def test_source_descriptions_may_differ_without_aliasing_compared_system_identity(self):
        request = identified_ramp()
        request["evaluation_prediction"]["provenance"]["source_description"] = "Numerical model of the registered target"
        request["evaluation_observation"]["provenance"]["source_description"] = "Declared instrument observing the same target"
        result = compare(request)
        self.assertEqual(result["conditional_numeric_disposition"], "passed")
        self.assertNotEqual(request["synchronization_prediction"]["compared_system_id"],
                            request["evaluation_prediction"]["compared_system_id"])

    def test_lower_registered_coverage_applies_only_to_the_paired_point_metric(self):
        request = identified_ramp()
        request["protocol"]["minimum_evaluation_coverage_fraction"] = .5
        request["evaluation_observation"]["samples"].pop()
        result = compare(request)
        self.assertEqual(result["conditional_numeric_disposition"], "passed")
        self.assertEqual(result["metric_scope"], "paired_registered_evaluation_points_only")
        self.assertEqual(result["unpaired_registered_evaluation_samples"], 1)
        self.assertEqual(result["scheduled_grid_rmse_assessment"], "not_assessed")

    def test_numeric_and_chronological_admission_fail_closed(self):
        mutations = [lambda r: r["protocol"].update(offset_domain_s=[2., 0.]),
                     lambda r: r["protocol"].update(evaluation_sample_times_s=[6., 6.]),
                     lambda r: r["evaluation_observation"]["samples"].reverse(),
                     lambda r: r["evaluation_observation"]["samples"][0].update(time_s=7.),
                     lambda r: r["evaluation_observation"]["samples"][0].update(value_m=float("nan")),
                     lambda r: r["evaluation_observation"]["samples"][0].update(value_bound_m=-1.),
                     lambda r: r["evaluation_observation"]["samples"][0].update(timestamp_bound_s=True),
                     lambda r: r["evaluation_observation"]["samples"][0].update(value_bound_m=None),
                     lambda r: r["protocol"].update(allowed_rmse_m=10**400)]
        for mutation in mutations:
            request = identified_ramp()
            mutation(request)
            with self.subTest(request=request), self.assertRaises(ValueError):
                compare(request)

    def test_declared_measurement_never_promotes_physical_validation(self):
        request = identified_ramp()
        for name in ("synchronization_observation", "evaluation_observation"):
            request[name]["evidence_class"] = "declared_measurement"
        result = compare(request)
        self.assertEqual(result["conditional_numeric_disposition"], "passed")
        self.assertFalse(result["physical_validation"])
        self.assertEqual(result["empirical_acceptance"], "not_established")
        self.assertFalse(result["provenance_rights_campaign_independence_and_registration_verified"])

    def test_inputs_model_and_protocol_are_hash_bound_and_not_mutated(self):
        request = identified_ramp()
        saved = deepcopy(request)
        result = compare(request)
        self.assertEqual(request, saved)
        self.assertEqual(result["input_sha256"]["protocol"], digest(request["protocol"]))
        request["protocol"]["allowed_rmse_m"] *= 2
        changed = compare(request)
        self.assertNotEqual(result["calculation_sha256"], changed["calculation_sha256"])
        json.dumps(result, allow_nan=False)

    def test_closed_support_endpoints_and_exact_known_offset_are_supported(self):
        request = identified_ramp()
        request["protocol"]["offset_domain_s"] = [0., 0.]
        for name in ("synchronization_observation", "evaluation_observation"):
            for row in request[name]["samples"]:
                row["value_m"] = row["time_s"]
        request["evaluation_prediction"]["samples"] = [{"time_s": 6., "value_m": 6.}, {"time_s": 8., "value_m": 8.}]
        result = compare(request)
        self.assertEqual(result["offset_intervals_s"], [[0., 0.]])
        self.assertEqual(result["evaluation_coverage_fraction"], 1.)
        self.assertEqual(result["conditional_numeric_disposition"], "passed")

    def test_large_clock_origin_cannot_hide_subtraction_error_in_a_steep_curve(self):
        request = identified_ramp()
        request["protocol"]["offset_domain_s"] = [.1, .1]
        for row in request["synchronization_observation"]["samples"]:
            row["value_m"] = row["time_s"]-.1
        origin = 999999.
        points = [(origin, 0.), (origin+1e-6, 1e6), (origin+3e-6, 0.), (origin+1e-5, 0.)]
        times = [origin+.1+5e-7, origin+.1+2e-6]
        request["evaluation_prediction"] = _series("T2-evaluation", True, points)
        observed = []
        for time in times:
            exact = Fraction(time)-Fraction(.1)
            for (a, fa), (b, fb) in zip(points, points[1:]):
                if Fraction(a) <= exact <= Fraction(b):
                    value = Fraction(fa)+(exact-Fraction(a))*(Fraction(fb)-Fraction(fa))/(Fraction(b)-Fraction(a))
                    observed.append((time, float(value)))
                    break
        request["evaluation_observation"] = _series("T2-evaluation", False, observed)
        request["protocol"]["evaluation_sample_times_s"] = times
        result = compare(request)
        self.assertEqual(result["evaluation_coverage_fraction"], 1.)
        self.assertEqual(result["rmse_enclosure_m"][0], 0.)
        self.assertLess(result["rmse_enclosure_m"][1], 3e-8)


if __name__ == "__main__":
    unittest.main()

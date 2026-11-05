"""T2 authored synthetic fixtures; no services or operational data."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from coupled_flight.contracts import ContractError, graph, validate_graph, validate_signals, validate_scenario, ned_to_enu
from coupled_flight.evidence import disposition, import_artifact, compare_observations, validate_model, assess_use
from coupled_flight.model import simulate, rhs, battery
from coupled_flight.reference import derivative

ROOT = Path(__file__).resolve().parents[2]
read = lambda path: json.loads((ROOT/path).read_text())


class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.scenario = read("examples/scenario.json")
        self.card = read("model_cards/electric-vertical-v1.json")["parameters"]

    def test_edge_contract_rejects_incompatible_units_frames_clocks(self):
        for key, value in (("unit","kW"),("frame","NED"),("clock","wall"),("sample_s",0),("delay_s",-1)):
            candidate = graph(); candidate["edges"][0][key] = value
            with self.assertRaises(ContractError): validate_graph(candidate)
        candidate = graph(); candidate["edges"].pop()
        with self.assertRaises(ContractError): validate_graph(candidate)

    def test_signal_chronology_missingness_and_nonfinite(self):
        sample = {"time_s":0,"clock":"simulation","value":1,"unit":"m","frame":"ENU","quality":"good"}
        validate_signals([sample],graph()["edges"][0])
        with self.assertRaises(ContractError): validate_signals([sample,sample],graph()["edges"][0])
        for change in ({"value":None},{"value":float("nan")},{"quality":"unknown"},{"clock":"other"}):
            with self.assertRaises(ContractError): validate_signals([{**sample,**change}],graph()["edges"][0])
        validate_signals([{**sample,"value":None,"quality":"missing"}],graph()["edges"][0])

    def test_preflight_rejects_fault_order_and_bad_frames(self):
        self.scenario["faults"] = [{"time_s":40,"type":"delay","value":1},{"time_s":30,"type":"derate","value":.5}]
        with self.assertRaises(ContractError): simulate(self.scenario,self.card,graph())
        self.scenario["faults"] = [];self.scenario["frame"] = "NED"
        with self.assertRaises(ContractError): validate_scenario(self.scenario)

    def test_frame_transform_is_right_handed_and_invertible(self):
        self.assertEqual(ned_to_enu([4,7,2]),[7,4,-2])
        self.assertEqual(ned_to_enu(ned_to_enu([4,7,2])),[4,7,2])

    def test_reset_and_deterministic_replay(self):
        first = simulate(self.scenario,self.card,graph())
        other = deepcopy(self.scenario);other["initial"]["soc"] = .5
        simulate(other,self.card,graph())
        self.assertEqual(first,simulate(self.scenario,self.card,graph()))

    def test_sensor_dropout_holds_then_falls_back_without_future_data(self):
        self.scenario["faults"] = [{"time_s":1,"type":"sensor_dropout","value":1}]
        result = simulate(self.scenario,self.card,graph(),keep_trace=True)
        self.assertGreater(result["fallback_ticks"],0)
        self.assertIsNotNone(result["fault_detection_latency_s"])
        self.assertTrue(all(t["observation_time_s"] <= t["time_s"]-.5 for t in result["trace"]))
        self.assertTrue(all(t["command_m_s"] == 0 for t in result["trace"] if t["time_s"] > 5))

    def test_future_fault_does_not_change_prefix(self):
        baseline = simulate(self.scenario,self.card,graph(),keep_trace=True)
        self.scenario["faults"] = [{"time_s":100,"type":"derate","value":.1}]
        changed = simulate(self.scenario,self.card,graph(),keep_trace=True)
        self.assertEqual([t for t in baseline["trace"] if t["time_s"]<=100],[t for t in changed["trace"] if t["time_s"]<=100])

    def test_solver_failure_is_explicit(self):
        self.scenario["faults"] = [{"time_s":0,"type":"solver_failure","value":1}]
        with self.assertRaises(ArithmeticError): simulate(self.scenario,self.card,graph())

    def test_depleted_stop_is_not_success(self):
        self.scenario["initial"]["soc"] = .10001
        result = simulate(self.scenario,self.card,graph())
        self.assertEqual(result["stop_reason"],"depleted")
        self.assertFalse(result["completion"])

    def test_independent_equations_and_electrical_identity(self):
        for temp in (270,300,325):
            y = [100.,1.,.8,temp,temp]+[0.]*7
            force = {"ambient_K":300,"resistance_scale":1.6,"derate":.7,"gust":-.4}
            a,b = rhs(y,2,force,self.card,"coupled"),derivative(y,2,force,self.card)
            for x,z in zip(a,b): self.assertAlmostEqual(x,z,places=8)
            power,current,loss,ocv = battery(5000,.8,temp,self.card,1.6)
            self.assertAlmostEqual(ocv*current,power+loss,places=8)

    def test_claim_overlap_and_boundary_are_indeterminate(self):
        self.assertEqual(disposition([0,1],2),"passed")
        self.assertEqual(disposition([3,4],2),"failed")
        self.assertEqual(disposition([1,3],2),"indeterminate")
        self.assertEqual(disposition([1,2],2),"indeterminate")

    def test_observation_alignment_uses_separate_campaign_and_reports_uncertainty(self):
        o = read("examples/observation.json");p = read("examples/prediction.json")
        result = compare_observations(p,o,[],.3)
        self.assertEqual(result["offset_s"],1)
        self.assertEqual(result["rmse_m"],0)
        self.assertEqual(result["disposition"],"indeterminate")
        self.assertFalse(result["physical_validation"])
        with self.assertRaises(ContractError): compare_observations(p,o,[o["campaign_id"]],1)
        o["alignment_campaign_id"] = o["campaign_id"]
        with self.assertRaises(ContractError): compare_observations(p,o,[],1)

    def test_model_has_no_fabricated_validation(self):
        card = read("model_cards/electric-vertical-v1.json");validate_model(card)
        card["no_independent_validation_evidence"] = False
        with self.assertRaises(ContractError): validate_model(card)

    def test_typed_import_hash_and_path_confinement(self):
        with tempfile.TemporaryDirectory(prefix="ae06-unit-") as folder:
            data = json.dumps(graph()).encode();(Path(folder)/"graph.json").write_bytes(data)
            envelope = {"schema_version":"0.1.0","payload_path":"graph.json","payload_schema":"urn:ae06:graph:v1","payload_sha256":hashlib.sha256(data).hexdigest()}
            self.assertEqual(import_artifact(folder,envelope),graph())
            for change in ({"payload_sha256":"0"*64},{"payload_path":"../graph.json"},{"payload_schema":"urn:other:v1"}):
                with self.assertRaises(ContractError): import_artifact(folder,{**envelope,**change})

    def test_domain_reuse_gate(self):
        d = {"supported_uses":["software verification"],"dossiers":[{"domain":{"scenario_ids":["s1"]}}]}
        self.assertEqual(assess_use(d,"flight operations",["s1"])["disposition"],"failed")
        self.assertEqual(assess_use(d,"software verification",["new"])["disposition"],"indeterminate")
        self.assertEqual(assess_use(d,"software verification",["s1"])["disposition"],"passed")


if __name__ == "__main__": unittest.main()

"""FND-01 envelopes, immutable handoffs and linked experiment/result bundle."""

import argparse
import hashlib
from common import ROOT, read, write, encoded, sha, check_freeze
from coupled_flight.model import ARMS

LIMITS = ["Authored synthetic system; verified/cross-compared but not physically validated",
          "Finite vertical ENU toy domain only; no flight, design, safety or certification acceptance",
          "Two-node conductance uncalibrated; no independent observation campaign"]


def build():
    freeze = check_freeze("main")
    protocol = read("experiments/main-protocol.json")
    analysis = read("reports/main/dossier.json")
    scenarios = read("scenario_library/main.json")
    docs = {}
    def content_sha(path):
        return hashlib.sha256(encoded(docs[path])).hexdigest() if path in docs else sha(path)
    def ref(name, path, scope="payload"):
        return {"artifact_id":"ae06-"+name,"locator":path,"sha256":content_sha(path),"hash_scope":scope}
    paths = {"model":"model_cards/electric-vertical-v1.json", "graph":"examples/graph.json", "scenario":"examples/scenario.json",
             "scenarios":"scenario_library/main.json", "study":"results/main/study.json.gz", "dossier":"reports/main/dossier.json", "figure":"reports/main/interactions.svg"}
    for name,path in paths.items():
        docs[f"results/contracts/{name}.artifact.json"] = {"schema_version":"0.1.0","artifact_id":"ae06-"+name,"project_id":"AE-06",
            "artifact_type":"coupled-validation-"+name,"producer_version":"0.1.0","payload_path":path,"payload_sha256":sha(path),
            "payload_schema":"urn:ae06:"+name+":v1","evidence_class":"synthetic_fixture",
            "units":{"time_s":"s","energy_J":"J","temperature_K":"K","altitude_m":"m","charge_C":"C"},
            "provenance":{"source_refs":["docs/sources/AE-06-coupled-flight-validation.md","model_cards/electric-vertical-v1.json"],
                          "created_at":freeze["frozen_at"],"producer_revision":freeze["code_revision"],"parent_artifact_ids":[]},"limitations":LIMITS}
    dataset = {"schema_version":"0.1.0","dataset_id":"ae06-scenarios-v1","project_id":"AE-06","payload":ref("scenarios",paths["scenarios"]),
        "source_url":"urn:ae06:authored:scenario-grid-v1","source_version":"1","accessed_on":"2026-11-05","evidence_class":"synthetic_fixture",
        "rights":{"status":"permission_confirmed","basis":"Authored private research fixtures","allowed_uses":["private research","offline reproduction"],"redistribution":"requires_review"},
        "sensitivity":"synthetic_only","row_count":len(scenarios),"splits":[{"name":"evaluation","record_ids":[s["scenario_id"] for s in scenarios]}],
        "split_policy":{"grouping_key":"world block","time_policy":"simulation causal observations; no future-state control",
                        "deduplication_policy":"pilot world 0, main worlds 1..8 disjoint","holdout_access_policy":"no empirical fitting; frozen factorial grid"},
        "parent_dataset_ids":[],"limitations":LIMITS}
    docs["results/contracts/dataset.json"] = dataset
    experiment = {"schema_version":"0.1.0","experiment_id":"ae06-main-v1","project_id":"AE-06","study_stage":"fixture",
        "protocol_id":protocol["protocol_id"],"protocol_sha256":sha("experiments/main-protocol.json"),"code_revision":freeze["code_revision"],
        "dependency_lock_sha256":sha("environment.json"),"input_artifacts":[ref("scenarios",paths["scenarios"]),ref("model",paths["model"]),ref("graph",paths["graph"])],
        "input_manifests":[ref("dataset-manifest","results/contracts/dataset.json","manifest")],
        "arms":[{"arm_id":arm,"kind":"classical","configuration_ref":"experiments/main-protocol.json","configuration_sha256":sha("experiments/main-protocol.json"),
                 "budget":{"max_model_calls":0,"max_tool_calls":0,"max_input_tokens":0,"max_output_tokens":0,"max_wall_time_ms":120000,"max_spend":{"amount":0,"currency":"EUR"}}} for arm in ARMS],
        "scenario_ids":[s["scenario_id"] for s in scenarios],"seed_policy":"906000 + world; common jitter across arms and factorial cells","repetitions_per_scenario":1,
        "independent_unit":"synthetic world block","split_policy":protocol["split_policy"],
        "metrics":[{"metric_id":"hot-interaction","definition":"E11-E10-E01+E00 chemical energy within each hot_resistive world; all four cells required","unit":"J","direction":"descriptive","denominator":"complete hot_resistive world blocks","aggregation":"mean paired world interaction"}],
        "primary_metric_id":"hot-interaction","failure_policy":protocol["failure_policy"],"analysis_plan":protocol["analysis"],"stopping_rule":protocol["stopping"],"limitations":LIMITS}
    docs["results/contracts/experiment.json"] = experiment
    for arm in ARMS:
        contrast = next(r for r in analysis["interactions"] if r["arm"]==arm and r["family"]=="hot_resistive")
        docs[f"results/contracts/{arm}.result.json"] = {"schema_version":"0.1.0","result_id":"ae06-"+arm,"project_id":"AE-06",
            "experiment_id":"ae06-main-v1","arm_id":arm,"metric_id":"hot-interaction","evidence_class":"synthetic_fixture",
            "scheduled_count":8,"attempted_count":8,"unattempted_count":0,"unattempted_reasons":[],"valid_count":contrast["world_count"],"failed_count":8-contrast["world_count"],
            "independent_unit_count":contrast["world_count"],"estimate":{"status":"reported" if contrast["world_count"] else "not_estimated","value":contrast["mean_J"],"unit":"J","method":"paired per-world factorial contrast; descriptive finite grid"},
            "failures":[{"type":"incomplete_world","count":8-contrast["world_count"]}] if contrast["world_count"]<8 else [],
            "analysis_artifact":ref("dossier",paths["dossier"]),"limitations":LIMITS}
    docs["results/contracts/bundle.json"] = {"dataset":dataset,"experiment":experiment,"result":docs["results/contracts/coupled.result.json"],
        "bindings":{"protocol":{"locator":"experiments/main-protocol.json","sha256":sha("experiments/main-protocol.json")},
                    "dependency_lock":{"locator":"environment.json","sha256":sha("environment.json")}}}
    return docs


if __name__ == "__main__":
    p = argparse.ArgumentParser();p.add_argument("--check",action="store_true");args = p.parse_args()
    for path,obj in build().items():
        if args.check:
            assert (ROOT/path).read_bytes() == encoded(obj), path
        else: write(path,obj)
    print("FND-01 envelopes reproduced")

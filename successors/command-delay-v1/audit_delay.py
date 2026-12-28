"""Verify delayed command history, one-node ledgers and cross-code decisions."""

from collections import Counter

from run_delay import NATIVE_FIELDS, require, simulate, variants
from transport import HistoryCommand


def ledger_residual(sample, scenario, card):
    a = sample["final"]
    b = scenario["initial"]
    one = a["chemical_J"]-a["terminal_J"]-a["ohmic_J"]
    two = a["terminal_J"]-a["shaft_J"]-a["motor_heat_J"]
    heat = a["ohmic_J"]+card["motor_heat_fraction"]*a["motor_heat_J"]-a["rejected_J"]
    stored = (a["core_K"]-b["temperature_K"])*card["heat_capacity_J_K"]
    charge = (b["soc"]-a["soc"])*card["capacity_C"]-a["charge_C"]
    denom = max(1, abs(a["chemical_J"]), abs(a["rejected_J"]))
    return max(abs(one)/denom, abs(two)/denom, abs(heat-stored)/denom, abs(charge)/max(1,abs(a["charge_C"])))


def stable(states):
    return ("complete" if all(states) else "incomplete" if not any(states) else "numerically_mixed")


def audit(plan,card,cases,comparator,mark,saved):
    require(all(saved[k]==v for k,v in mark.items()),"same study and source")
    roster=tuple(variants(plan))
    count=Counter()
    families={}
    max_residual=max_ref_energy=max_ref_tracking=max_step_tracking=0.0
    for s,row in zip(cases,saved["rows"],strict=True):
        require(all(s[k]==row[k] for k in ("scenario_id","world","family")),"literal matched case roster")
        previous={}
        f=families.setdefault(s["family"],{})
        for (lag,policy),arm in zip(roster,row["arms"],strict=True):
            require((lag,policy)==(arm["delay_s"],arm["policy"]),"complete method roster")
            for step,v in zip(plan["physics_step_s"],arm["runs"],strict=True):
                require(v["step_s"]==step,"registered numerical step")
                count["scheduled"]+=1
                if v["status"]=="failed":
                    count["failed"]+=1
                    continue
                require(v["status"]=="valid","admitted record status")
                count["valid"]+=1
                balance=ledger_residual(v,s,card)
                require(balance<=1e-10,"electrical, thermal and charge balances")
                max_residual=max(max_residual,balance)
            coarse,fine=arm["runs"]
            if any(r["status"]=="failed" for r in arm["runs"]):
                f.setdefault(f"{lag}/{policy}",Counter())["unresolved_failure"]+=1
                continue
            dt=plan["cross_code_step_s"]
            independent=simulate(s,card,lag,policy,dt,transport=HistoryCommand)
            require(all(independent[k]==fine[k] for k in independent),"literal issue-time applied tape and output")
            count["fine_command_tapes_checked"]+=1
            ref=simulate(s,card,lag,policy,dt,transport=HistoryCommand,reference=True)
            ref_balance=ledger_residual(ref,s,card)
            require(ref_balance<=1e-10,"independent Heun balance")
            max_residual=max(max_residual,ref_balance)
            max_ref_energy=max(max_ref_energy,abs(ref["energy_J"]-fine["energy_J"])/max(1,abs(ref["energy_J"])))
            max_ref_tracking=max(max_ref_tracking,abs(ref["tracking_rmse_m"]-fine["tracking_rmse_m"]))
            max_step_tracking=max(max_step_tracking,abs(coarse["tracking_rmse_m"]-fine["tracking_rmse_m"]))
            count["heun_comparisons"]+=1
            decision=stable([coarse["completion"],fine["completion"],ref["completion"]])
            if lag==0:
                require(all(fine[k]==comparator[s["scenario_id"]][k] for k in NATIVE_FIELDS),"archived zero-delay match")
                count["native_zero_comparisons_passed"]+=1
            if policy=="local_neutral":
                require(all(x["fallback_non_neutral_request_integral_m"]==0 for x in (coarse,fine,ref)),
                        "zero requested climb throughout fallback with local cancellation")
                fifo=previous.get((lag,"fifo"))
                if fifo is not None and not fifo[1]["fallback_ticks"] and not fine["fallback_ticks"]:
                    require(fifo[1]==fine,"only actual fallback changes the policy")
                    count["nonfallback_policy_controls"]+=1
            previous[lag,policy]=decision,fine
            counts=f.setdefault(f"{lag}/{policy}",Counter())
            counts[decision]+=1
            before=previous.get((0,"fifo"))
            if before is not None and lag:
                if before[0]=="complete" and decision=="incomplete":
                    counts["stable_completion_losses"]+=1
                if before[0]=="incomplete" and decision=="complete":
                    counts["stable_completion_gains"]+=1
                if policy=="local_neutral" and (lag,"fifo") in previous:
                    old=previous[lag,"fifo"][0]
                    counts["stable_local_completion_gains"]+=int(old=="incomplete" and decision=="complete")
                    counts["stable_local_completion_losses"]+=int(old=="complete" and decision=="incomplete")
    require(all(saved["counts"][k]==count[k] for k in saved["counts"]),"same execution denominators")
    return {"status":"PASS",**count,"families":families,"maximum_normalized_balance_residual":max_residual,
            "maximum_heun_rk4_energy_relative":max_ref_energy,"maximum_heun_rk4_tracking_m":max_ref_tracking,
            "maximum_step_tracking_m":max_step_tracking}

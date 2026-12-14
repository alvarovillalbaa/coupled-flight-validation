# Core-capacity separation with zero net sensor heat

Use the 1,328 [core-capacity pairs](../core-capacity-peak-v1/README.md),
the 1 mW signed sensor-port peak and both inherited error bounds.
Require the time integral of the signed port power to equal zero
at the terminal reading. This constraint permits the cumulative
heat to change before the read.

For a parent witness ending at time T, let d be its signed
full-power-equivalent duration. Prepend a pulse of length |d|
and the opposite sign, separated by an optional zero-power
wait g. For the inherited unit step difference q, the extra
pulse contributes its sign times

    q(T + g + |d|) − q(T + g)

to the terminal gap per unit peak power. The parent contribution
is unchanged because its lags relative to the terminal read are
unchanged. The passive thermal model has the same steady sensor
response when only the core capacity changes. Consequently q
tends to zero and the extra term tends to zero as g grows.
Any strict finite parent separation survives at some finite wait.
Every all-horizon parent exclusion also applies under zero net
heat. The finite existence classification is therefore identical.

For concrete time bounds, try zero wait and then 1, 2, 4 and so on
seconds up to the registered limit. Reuse the parent's directed
step evaluation. The independent signed state solver reconstructs
the terminal gap by integrating the chronological holds through
their response lags. It verifies both zero net heat and the
total absolute port heat for every published waveform.

The unrestricted failure time remains a lower bound on the
first balanced success. The search gives an upper witness and
can leave intermediate deadlines indeterminate. The result
applies to the named alternatives in the passive model. Physical
actuation, energy cost of cooling, error calibration and full
parameter recovery remain open.

```sh
python3.12 -B -m unittest discover -s tests
python3.11 -B run_balance.py replay --freeze-sha256 <pin> --study-sha256 <pin>
python3.12 -B audit_balance.py --freeze-sha256 <pin> --study-sha256 <pin>
```

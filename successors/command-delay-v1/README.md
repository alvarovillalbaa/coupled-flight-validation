# Command delay in the coupled vertical proxy

The [native model](../../docs/references/model.md) uses a delayed age-tagged
sensor but applies the controller's climb command immediately. This
successor keeps the 224 main cases, jitter tapes, one-node equations,
power clamps, faults and completion criteria. Its new edge delays the
requested climb command before the power demand is calculated. The
applied command starts neutral without prehistory. Physical power
limits and derating still act on the current state at every solver step.

The FIFO policy delays every command, including a zero requested by
the stale-sensor fallback. The local-neutral policy cancels all pending
commands and sets the applied value to zero at the first fallback tick.
It stays neutral during fallback. When a fresh observation clears
fallback, the next request travels through the same delay. A fallback
tick takes precedence over any command due at that tick.

Use the native RK4 stepper at 0.25 s and 0.125 s. Match every fine
zero-delay run to the original RK4 comparator. The independent audit
reconstructs the delayed command from its issue history and the last
invalidation time. A separate Heun/RHS replay at 0.125 s checks the
sensitivity of numerical decisions under the same controller tape.
The first outcome retains stops, failures and step-dependent cases.

Comparisons are paired over the frozen finite roster. A neutral command
requests zero climb and still goes through the original electrical
and motion equations. These are software timing sensitivities of the
authored vertical proxy. Actual command delays, sensor integrity and
the response of aircraft and power electronics remain unmeasured.

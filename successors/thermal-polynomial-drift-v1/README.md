# Balanced thermal readout under quadratic and cubic sensor drift

The four-read and five-read protocols use the same balanced heat
waveform as the earlier calibrated-terminal and affine-drift studies.
They retain the thermal state throughout each experiment. Readings are
equally spaced at the block ends, with the same zero-input wait between
successive blocks. Binomial finite differences have zero moments through
degree two or three, respectively, and their absolute weights sum to
two. A contrast gap exceeding four times the individual reading error
strictly separates the two hypotheses.

The study compares alternating block polarities with every possible
polarity assignment up to a global reversal. For a given wait, each
response is a linear combination of shifted copies of the prototype
waveform. The numerical interval combines coefficients for repeated
shifts before enclosing the contrast. The verification solver also
integrates the full signed history for each chosen witness. Time bounds
refer to the retained tests.

At large waits, contributions from earlier blocks vanish in the
inherited passive thermal model. Alternating signs make every immediate
block contribution agree with the sign of its reading weight. The
limiting contrast is twice the single balanced-block response, which
gives finite witnesses for the previously separable pairs. The
inherited all-duration obstruction applies with identically zero
polynomial drift.

For the archived three-read contrast with spacing `step`, a bias with
absolute second derivative at most `curvature` shifts the contrast by
at most `curvature * step² / 2` per hypothesis. Integrating the three-read
difference against its triangular kernel gives the bound, and a
quadratic attains it. The two hypotheses can take opposite signs.
This yields the exact overlap criterion up to the retained response
interval. Arbitrary constants and slopes remain free.

Run `run_poly.py seal` once before capture. The resulting method digest
is required by capture, replay and audit. Replay and audit also need
the study digest printed after capture.

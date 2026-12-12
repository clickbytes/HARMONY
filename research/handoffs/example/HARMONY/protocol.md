# Half-life pair · local synthetic protocol 1

HARMONY example. Treat a closed synthetic amount as two isolated portions. Each undergoes irreversible first-order conversion from A to B. The initial total A is 1 mol and B is 0 mol. A fraction f in [0, 1] starts in the first portion. Its half-life is 1 s. The second half-life is 1/2 s. Treat those inputs as exact. Predict total remaining A in mol at 1 s. Both portions retain their own A plus B. No stochastic mechanism, interaction or exchange between portions.

## Pooled observation

Give one point prediction from total A, total B, the two half-lives and elapsed time. The initial split is hidden. Require the supremum of absolute error over all permitted splits to be at most 1/16 mol. A common forecast must meet both endpoint bands. A disjoint pair of bands refutes that possibility. A set of admissible values is useful evidence but does not satisfy this point criterion.

## Additional observation

This is a distinct question. Supply an independent reading g in [0, 1] of f with an assumed absolute error at most 1/4. Use the same point criterion. Require a construction and uniform error argument for this enlarged input. Do not assign such a reading to the pooled case. A sensor calibration would need new evidence. No measurement is asserted here.

## Controls and resource cap

Check f = 0, 1/2 and 1, equal half-lives, A plus B in each portion, and an error allowance on g of 1/2. Keep any failed controls. The formula for one portion is initial amount times 2 raised to minus elapsed time divided by half-life. The calculation uses no rounded data. Verify with exact fractions or with at least 70 decimal digits to 1e−60 mol.

The local review copy permits 120 seconds of CPU wall time and at most 2 GiB sampled process-tree memory per command. Stop after a bounded answer, a missing premise or budget exhaustion. External writes, transmission and automatic execution are prohibited. The response is a proposal for human review and separate replay.

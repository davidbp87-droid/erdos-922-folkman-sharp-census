# Adversarial verification — #922

Second implementation: `code/verify.py` (pure Python; α by
independent-set enumeration, χ by colouring enumeration), independent
of the C census (`code/census.c`, α by subset DP, sharpness by
(k−1)-colourability backtracking using Folkman's χ ≤ k).

Checks performed (all PASS, see `logs/verify.log`):

- Full Python census for n ≤ 6 agrees with `data/results.json`
  (graphs by k, sharp by k, sharp by edges).
- n = 7, 8 totals: sum over k equals 2^(n choose 2); sharp ≤ graphs
  for every k.
- Deterministic random sample (seed 922): 300 labelled graphs at
  n = 7 and 150 at n = 8, Python (k, χ, sharp) vs C `eval` mode —
  all agree.
- Known examples / negative controls:
  - Petersen graph: χ = 3, k ≥ 4, not sharp (West REGS).
  - C₅, K₄, K₃,₃: sharp with k = χ = 3, 4, 2.
  - Mycielski M(C₅): χ = 4, k = 4, sharp.
  - Tampered sharp_total in the data is detected by internal
    consistency check.
- Edge cases: empty graph (k = χ = 1), complete graph (k = χ = n),
  labelled (not unlabelled) counting throughout; chunk boundaries
  at n = 8 partition [0, 2^28) exactly.

Limitations: sharpness at n = 7, 8 relies on Folkman's theorem
χ(G) ≤ k(G) to reduce χ = k to non-(k−1)-colourability; the Python
check computes χ directly but only exhaustively for n ≤ 6 and on
samples above that. No characterisation of Folkman-sharp graphs is
claimed.

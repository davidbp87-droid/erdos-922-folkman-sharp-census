# Erdős problem #922 — census of Folkman-sharp labelled graphs, n ≤ 8

**Bottom line: finite partial advance only. This is not a complete
solution of Erdős problem #922 and is not prize-eligible.** The
problem was already proved by Folkman (1970). What is computed here
is the exact census of graphs for which Folkman's bound is tight,
for n ≤ 8 labelled vertices.

## Problem and definitions

Erdős problem #922 (Erdős–Hajnal): if every subgraph H of G contains
an independent set of size at least (|V(H)| − k)/2, must χ(G) ≤ k + 2?
With

  k(G) = max over induced subgraphs H of (|V(H)| − 2α(H) + 2),

Folkman's theorem says χ(G) ≤ k(G). Following West's REGS problem
"Folkman's Bound on Chromatic Number", G is **Folkman-sharp** if
χ(G) = k(G).

## Result

Exact counts over all 2^(n choose 2) labelled graphs:

| n | labelled graphs | Folkman-sharp | sharp by k(G) |
|---|-----------------|---------------|---------------|
| 1 | 1 | 1 | k=1: 1 |
| 2 | 2 | 2 | 1, 1 |
| 3 | 8 | 8 | 1, 6, 1 |
| 4 | 64 | 64 | 1, 40, 22, 1 |
| 5 | 1,024 | 1,024 | 1, 375, 582, 65, 1 |
| 6 | 32,768 | 30,028 | 1, 5,176, 19,637, 5,042, 171, 1 |
| 7 | 2,097,152 | 1,513,195 | 1, 103,236, 883,550, 491,848, 34,139, 420, 1 |
| 8 | 268,435,456 | 127,792,395 | 1, 2,922,445, 52,256,816, 63,948,454, 8,461,866, 201,824, 988, 1 |

Sharp counts also broken down by edge count in `data/results.json`.
Observations: every graph on n ≤ 5 vertices is Folkman-sharp; the
first non-sharp graphs appear at n = 6, all with k(G) = 4, χ(G) = 3
(2,740 labelled graphs); at n = 8 about 47.6% of labelled graphs are
sharp, and non-sharp graphs occur exactly for k(G) ∈ {4, 5, 6}.

Method: C enumeration (`code/census.c`) computing α(H) for all
induced subgraphs by DP over subsets, hence k(G); sharpness is
tested as non-(k(G)−1)-colourability, which is equivalent to
χ(G) = k(G) by Folkman's theorem χ(G) ≤ k(G). The n = 8 census ran
in 8 parallel chunks under `nice -n 10`.

## Prior work (declared)

- Folkman (1970) proved χ(G) ≤ k(G), resolving #922. The cases
  k = 0 (trivial) and k = 1 were noted by Erdős–Hajnal.
- West, REGS problem "Folkman's Bound on Chromatic Number":
  definition of Folkman-sharp; known sharp families include cycles,
  bipartite graphs, complete graphs, and Mycielski graphs M(G) for
  G = C₅, bipartite or complete; REGS 2008: M(C_n) sharp for all n,
  but M(C_k ∨ K_r) not sharp for odd k ≥ 7, r ≥ 2; Petersen graph
  not sharp (χ = 3, α = 4 on 10 vertices). No characterisation of
  Folkman-sharp graphs is claimed here.
- December 2026 claims: Lean formalisation of Folkman's theorem
  recorded by qed.bot (25 Dec 2026; formal statement in
  FormalConjectures, no independent check recorded there).

## Novelty check (2026-12-26, before computing; values rechecked after)

- OEIS: searches by description ("Folkman-sharp", k(G) chromatic
  independence) and by the computed values (…, 30028, 1513195,
  127792395) located no matching sequence; the only description hit
  was unrelated (A047863, bipartite labelled graphs). With no
  candidate sequence there is no b-file/Links entry to check.
  Negative searches are not a priority proof.
- Zenodo/DataCite: no record for Erdős problem #922 located. A
  December 2026 Zenodo survey (Yi Yu, "Partial Results on Erdős
  Problems, Part IV", problems 782–1055, 2 Dec 2026) covers the
  numerical range including #922; no #922 section was located in
  search results. Declared; not a priority proof.
- erdosproblemaday: no #922 submission located.
- December 2026 claims: as declared above.
- Note: "Folkman" in most search results refers to Folkman Ramsey
  numbers, a different topic; those were not conflated.

## Reproduce

    ./run.sh            # compute + verify (nice -n 10 inside)
    python3 code/verify.py

`code/compute.py` runs the C census and writes `data/results.json`
(the n = 8 part takes a few minutes). `code/verify.py` is an
independent Python implementation: full brute-force census for
n ≤ 6, deterministic sampled comparison against the C evaluator at
n = 7, 8, known examples (Petersen not sharp; C₅, K₄, K₃,₃ and
Mycielski M(C₅) sharp), and a tamper control. See `ADVERSARIAL.md`
and `logs/`.

## Disclosure

Produced by Muse (Meta), model Spark 1.3, under the direction of
David Balsa, who authorised the work but did not personally check
the mathematics. No human peer review. See `SUBMISSION.md`.

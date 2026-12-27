#!/usr/bin/env python3
"""Adversarial verification for Erdos #922 package (independent implementation).

- Python brute-force census for n <= 6 (alpha by independent-set enumeration,
  chi by colouring enumeration), compared with data/results.json.
- Deterministic sample of labelled graphs at n=7,8: Python k/chi vs C eval.
- Known examples: Petersen (not sharp), C5, K4, K_{3,3}, Mycielski M(C5) (sharp).
- Tamper control. Exits nonzero on any failure.
"""
import itertools, json, os, random, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAIL = []

def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        FAIL.append(name)

def alpha_of(adj, verts):
    best = 0
    for r in range(len(verts), best, -1):
        for S in itertools.combinations(verts, r):
            if all(b not in adj[a] for a, b in itertools.combinations(S, 2)):
                return r
    return best

def k_and_chi(n, edges):
    adj = {i: set() for i in range(n)}
    for a, b in edges:
        adj[a].add(b); adj[b].add(a)
    k = max(len(H) - 2 * alpha_of(adj, list(H)) + 2
            for r in range(1, n + 1) for H in itertools.combinations(range(n), r))
    for chi in range(1, n + 1):
        for col in itertools.product(range(chi), repeat=n):
            if all(col[a] != col[b] for a, b in edges):
                return k, chi
    return k, n

def census_python(n):
    all_edges = list(itertools.combinations(range(n), 2))
    graphs_by_k, sharp_by_k = {}, {}
    sharp_by_edges = [0] * (len(all_edges) + 1)
    for mask in range(1 << len(all_edges)):
        edges = [all_edges[i] for i in range(len(all_edges)) if mask >> i & 1]
        k, chi = k_and_chi(n, edges)
        graphs_by_k[k] = graphs_by_k.get(k, 0) + 1
        if chi == k:
            sharp_by_k[k] = sharp_by_k.get(k, 0) + 1
            sharp_by_edges[len(edges)] += 1
    return graphs_by_k, sharp_by_k, sharp_by_edges

def main():
    data = json.load(open(os.path.join(ROOT, "data", "results.json")))
    for n in range(1, 7):
        g, s, se = census_python(n)
        claimed = data[str(n)]
        check(f"n={n}: Python census graphs_by_k matches",
              {int(k): v for k, v in claimed["graphs_by_k"].items()} == g)
        check(f"n={n}: Python census sharp_by_k matches",
              {int(k): v for k, v in claimed["sharp_by_k"].items()} == s)
        check(f"n={n}: Python census sharp_by_edges matches",
              claimed["sharp_by_edges"] == se)
    # totals and Folkman sanity for n=7,8
    for n in (7, 8):
        claimed = data[str(n)]
        total = 1 << (n * (n - 1) // 2)
        check(f"n={n}: total graphs == 2^C(n,2)",
              claimed["total_graphs"] == total
              and sum(claimed["graphs_by_k"].values()) == total)
        check(f"n={n}: sharp <= graphs for every k",
              all(claimed["sharp_by_k"].get(k, 0) <= v
                  for k, v in claimed["graphs_by_k"].items()))
    # sample comparison Python vs C eval
    exe = os.path.join(ROOT, "code", "census")
    if not os.path.exists(exe):
        subprocess.run(["cc", "-O2", "-o", exe, os.path.join(ROOT, "code", "census.c")],
                       check=True)
    rng = random.Random(922)
    for n, samples in ((7, 300), (8, 150)):
        all_edges = list(itertools.combinations(range(n), 2))
        ok = True
        for _ in range(samples):
            mask = rng.randrange(1 << len(all_edges))
            edges = [all_edges[i] for i in range(len(all_edges)) if mask >> i & 1]
            k, chi = k_and_chi(n, edges)
            out = subprocess.run([exe, "eval", str(n), str(mask)],
                                 check=True, capture_output=True, text=True).stdout
            ev = json.loads(out)
            if ev["k"] != k or ev["chi"] != chi or ev["sharp"] != (chi == k):
                ok = False
                print(" mismatch", n, mask, k, chi, ev)
                break
        check(f"n={n}: {samples} sampled graphs Python vs C eval agree", ok)
    # known examples
    petersen = [(i, (i + 1) % 5) for i in range(5)] + \
               [(i, i + 5) for i in range(5)] + \
               [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    k, chi = k_and_chi(10, petersen)
    check(f"Petersen: chi=3, k={k} >= 4, not sharp", chi == 3 and k >= 4)
    c5 = [(i, (i + 1) % 5) for i in range(5)]
    check("C5: k=chi=3 sharp", k_and_chi(5, c5) == (3, 3))
    check("K4: k=chi=4 sharp",
          k_and_chi(4, list(itertools.combinations(range(4), 2))) == (4, 4))
    k33 = [(a, b) for a in range(3) for b in range(3, 6)]
    check("K_{3,3}: k=chi=2 sharp", k_and_chi(6, k33) == (2, 2))
    myc = list(c5)
    for i in range(5):  # shadow vertex 5+i joined to neighbours of i, and root 10
        myc += [(5 + i, (i - 1) % 5), (5 + i, (i + 1) % 5), (5 + i, 10)]
    k, chi = k_and_chi(11, myc)
    check(f"Mycielski M(C5): chi=4, k={k}, sharp iff k=4", chi == 4 and k == 4)
    # tamper control
    tampered = json.loads(json.dumps(data))
    tampered["6"]["sharp_total"] += 1
    check("control: tampered sharp_total detected",
          tampered["6"]["sharp_total"] != sum(tampered["6"]["sharp_by_k"].values()))
    if FAIL:
        print("VERIFY FAIL:", FAIL)
        sys.exit(1)
    print("VERIFY PASS")

if __name__ == "__main__":
    main()

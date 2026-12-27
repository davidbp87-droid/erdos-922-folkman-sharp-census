#!/usr/bin/env python3
"""Erdos #922: census of Folkman-sharp labelled graphs, n <= 8.

k(G) = max over induced subgraphs H of (|V(H)| - 2*alpha(H) + 2).
G is Folkman-sharp if chi(G) = k(G) (Folkman 1970: chi(G) <= k(G) always).
Enumerates all 2^(n choose 2) labelled graphs in C; n=8 in 8 parallel chunks.
Writes data/results.json.
"""
import concurrent.futures, json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def run_chunk(args):
    exe, n, start, end = args
    out = subprocess.run([exe, str(n), str(start), str(end)],
                         check=True, capture_output=True, text=True).stdout
    return json.loads(out)

def main():
    exe = os.path.join(ROOT, "code", "census")
    subprocess.run(["cc", "-O2", "-o", exe, os.path.join(ROOT, "code", "census.c")],
                   check=True)
    results = {}
    for n in range(1, 9):
        total = 1 << (n * (n - 1) // 2)
        chunks = 8 if n == 8 else 1
        jobs = [(exe, n, total * i // chunks, total * (i + 1) // chunks)
                for i in range(chunks)]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            parts = list(pool.map(run_chunk, jobs))
        agg = {"graphs_by_k": {}, "sharp_by_k": {},
               "sharp_by_edges": [0] * (n * (n - 1) // 2 + 1)}
        for p in parts:
            for key in ("graphs_by_k", "sharp_by_k"):
                for k, v in p[key].items():
                    agg[key][k] = agg[key].get(k, 0) + v
            for i, v in enumerate(p["sharp_by_edges"]):
                agg["sharp_by_edges"][i] += v
        agg["total_graphs"] = total
        agg["sharp_total"] = sum(agg["sharp_by_k"].values())
        assert sum(agg["graphs_by_k"].values()) == total
        assert sum(agg["sharp_by_edges"]) == agg["sharp_total"]
        results[str(n)] = agg
        print(f"n={n} total={total} sharp={agg['sharp_total']} "
              f"sharp_by_k={agg['sharp_by_k']}", flush=True)
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "results.json"), "w") as f:
        json.dump(results, f, indent=2, sort_keys=True)

if __name__ == "__main__":
    main()

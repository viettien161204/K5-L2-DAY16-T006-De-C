"""Step 3: run baseline (random) and proposed (k-means medoids on embeddings)
with the same K on the same pool, fill evidence/*.csv and compute metrics.

Neither method sees GT labels. Scene groups and the hard flag come from COCO GT
(work/gt_facts.csv) and are only used afterwards for verification.
"""
import csv, json, itertools
import numpy as np
from PIL import Image, ImageDraw
from common import *

facts = list(csv.DictReader(open(WORK / "gt_facts.csv", encoding="utf-8")))
E = np.load(WORK / "embeddings.npz")
X, H, ids = E["X"], E["dhash"], list(E["sample_id"])
assert ids == [r["sample_id"] for r in facts]
N = len(ids)
fact = {r["sample_id"]: r for r in facts}

NEAR_DUP_COS = 0.90   # screening thresholds; final decision recorded after visual check
NEAR_DUP_HAMMING = 10


# ---------------------------------------------------------------- methods
def baseline_random(seed):
    return list(np.random.default_rng(seed).choice(N, K, replace=False))


def kmeans(X, k, seed, iters=100):
    rng = np.random.default_rng(seed)
    # k-means++ init (cosine space: X is L2-normalised so euclid ~ cosine)
    C = [X[rng.integers(len(X))]]
    for _ in range(k - 1):
        d = np.min(((X[:, None] - np.array(C)[None]) ** 2).sum(-1), 1)
        C.append(X[rng.choice(len(X), p=d / d.sum())])
    C = np.array(C)
    for _ in range(iters):
        lab = ((X[:, None] - C[None]) ** 2).sum(-1).argmin(1)
        newC = np.array([X[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
        if np.allclose(newC, C):
            break
        C = newC
    return C, lab


def proposed_kmeans_medoid(seed):
    """One image per cluster: the member closest to its centroid.
    Ranked by cluster size (largest cluster first = most representative)."""
    C, lab = kmeans(X, K, seed)
    picks = []
    for j in range(K):
        m = np.where(lab == j)[0]
        if len(m) == 0:
            continue
        picks.append((len(m), m[((X[m] - C[j]) ** 2).sum(1).argmin()]))
    picks.sort(key=lambda t: -t[0])
    return [p for _, p in picks]


def ablation_kcenter(seed):
    """Ablation only (not submitted): greedy k-center / farthest-point sampling."""
    rng = np.random.default_rng(seed)
    sel = [int(rng.integers(N))]
    d = 1 - X @ X[sel[0]]
    while len(sel) < K:
        i = int(d.argmax()); sel.append(i); d = np.minimum(d, 1 - X @ X[i])
    return sel


# ---------------------------------------------------------------- metrics
def hamming(a, b):
    return int(np.unpackbits(np.bitwise_xor(H[a], H[b])).sum())


def review_pairs(sel):
    """Pair rule (same for both methods): each selected image with its nearest
    neighbour (cosine) inside the same selection; each unordered pair once."""
    S = X[sel] @ X[sel].T
    np.fill_diagonal(S, -1)
    pairs = {tuple(sorted((sel[i], sel[int(S[i].argmax())]))) for i in range(len(sel))}
    return sorted(pairs)


def metrics(sel):
    S = X[sel] @ X[sel].T
    iu = np.triu_indices(len(sel), 1)
    cover = (1 - (X @ X[sel].T).max(1)).mean()          # pool -> nearest selected
    pairs = review_pairs(sel)
    flagged = sum(float(X[a] @ X[b]) >= NEAR_DUP_COS or hamming(a, b) <= NEAR_DUP_HAMMING
                  for a, b in pairs)
    scenes = {fact[ids[i]]["scene_id"] for i in sel} - {"unknown"}
    hard = sum(fact[ids[i]]["hard"] == "true" for i in sel)
    return dict(k=len(sel), scene_groups=len(scenes), hard=hard,
                mean_pairwise_cos=float(S[iu].mean()), max_pairwise_cos=float(S[iu].max()),
                coverage_dist=float(cover), pairs_reviewed=len(pairs), pairs_flagged=flagged)


# ---------------------------------------------------------------- main run (seed 16)
runs = {"baseline": baseline_random(SEED), "proposed": proposed_kmeans_medoid(SEED)}
assert all(len(v) == K for v in runs.values())
EVID.mkdir(exist_ok=True)

with open(EVID / "selected.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["method", "rank", "sample_id", "verified", "reference", "scene_id"])
    for m, sel in runs.items():
        for r, i in enumerate(sel, 1):
            s = ids[i]
            w.writerow([m, r, s, fact[s]["hard"], f"evidence/gt_check.csv#{s}", fact[s]["scene_id"]])

# auto screening; visual verdicts (evidence/pair_review.json) override if present
review_file = EVID / "pair_review.json"
visual = json.loads(review_file.read_text()) if review_file.exists() else {}
with open(EVID / "pairs.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["method", "left_id", "right_id", "near_duplicate", "reference"])
    pair_detail = []
    for m, sel in runs.items():
        for n, (a, b) in enumerate(review_pairs(sel), 1):
            cos, ham = float(X[a] @ X[b]), hamming(a, b)
            key = f"{ids[a]}|{ids[b]}"
            nd = visual.get(key, cos >= NEAR_DUP_COS or ham <= NEAR_DUP_HAMMING)
            w.writerow([m, ids[a], ids[b], str(bool(nd)).lower(), f"evidence/pairs_{m}.jpg#pair-{n}"])
            pair_detail.append(dict(method=m, pair=n, left_id=ids[a], right_id=ids[b],
                                    cosine=round(cos, 4), dhash_hamming=ham,
                                    auto_flag=cos >= NEAR_DUP_COS or ham <= NEAR_DUP_HAMMING,
                                    near_duplicate_final=bool(nd)))

with open(EVID / "pair_scores.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(pair_detail[0]))
    w.writeheader(); w.writerows(pair_detail)

# GT check table for every selected image
with open(EVID / "gt_check.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["sample_id", "methods", "scene_id", "n_objects", "n_small_person", "hard"])
    chosen = sorted({ids[i] for sel in runs.values() for i in sel})
    for s in chosen:
        ms = "+".join(m for m, sel in runs.items() if s in {ids[i] for i in sel})
        r = fact[s]
        w.writerow([s, ms, r["scene_id"], r["n_objects"], r["n_small_person"], r["hard"]])

# Metrics, final near-dup counts use the recorded pairs.csv decisions
final_nd = {m: sum(p["near_duplicate_final"] for p in pair_detail if p["method"] == m) for m in runs}
pool_scenes = len({r["scene_id"] for r in facts} - {"unknown"})
pool_hard = sum(r["hard"] == "true" for r in facts)
summary = {"pool": {"n": N, "scene_groups": pool_scenes, "hard": pool_hard}}
for m, sel in runs.items():
    summary[m] = metrics(sel) | {"pairs_near_duplicate": final_nd[m]}

# ---------------------------------------------------------------- robustness: 30 seeds
rob = []
for s in range(30):
    for m, fn in (("baseline", baseline_random), ("proposed", proposed_kmeans_medoid),
                  ("ablation_kcenter", ablation_kcenter)):
        rob.append(dict(method=m, seed=s) | metrics(fn(s)))
with open(EVID / "robustness_30seeds.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rob[0]))
    w.writeheader(); w.writerows(rob)
summary["robustness_30seeds"] = {
    m: {k: [round(float(np.mean([r[k] for r in rob if r["method"] == m])), 4),
            round(float(np.std([r[k] for r in rob if r["method"] == m])), 4)]
        for k in ("scene_groups", "hard", "mean_pairwise_cos", "coverage_dist", "pairs_flagged")}
    for m in ("baseline", "proposed", "ablation_kcenter")}
(EVID / "metrics.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
print(json.dumps(summary, indent=2, ensure_ascii=False))


# ---------------------------------------------------------------- contact sheets
def thumb(sid, size=200):
    im = Image.open(IMG_DIR / f"{image_id_from_sample(sid):012d}.jpg").convert("RGB")
    im.thumbnail((size, size))
    canvas = Image.new("RGB", (size, size + 34), "white")
    canvas.paste(im, ((size - im.width) // 2, 0))
    d = ImageDraw.Draw(canvas)
    r = fact[sid]
    d.text((4, size + 2), sid.replace("coco-", "").lstrip("0"), fill="black")
    d.text((4, size + 17), f"{r['scene_id']}{'  HARD' if r['hard']=='true' else ''}",
           fill="red" if r["hard"] == "true" else "black")
    return canvas


for m, sel in runs.items():
    tiles = [thumb(ids[i]) for i in sel]
    sheet = Image.new("RGB", (5 * 200, 4 * 234), "white")
    for n, t in enumerate(tiles):
        sheet.paste(t, ((n % 5) * 200, (n // 5) * 234))
    sheet.save(EVID / f"selected_{m}.jpg", quality=85)

    ps = [p for p in pair_detail if p["method"] == m]
    sheet = Image.new("RGB", (4 * 200 + 40, ((len(ps) + 1) // 2) * 254), "white")
    d = ImageDraw.Draw(sheet)
    for n, p in enumerate(ps):
        x, y = (n % 2) * 420, (n // 2) * 254
        d.text((x + 4, y + 2), f"pair-{p['pair']}  cos={p['cosine']:.2f}  ham={p['dhash_hamming']}"
                               f"  near_dup={str(p['near_duplicate_final']).lower()}", fill="black")
        sheet.paste(thumb(p["left_id"]), (x, y + 18))
        sheet.paste(thumb(p["right_id"]), (x + 200, y + 18))
    sheet.save(EVID / f"pairs_{m}.jpg", quality=85)
print("sheets written")

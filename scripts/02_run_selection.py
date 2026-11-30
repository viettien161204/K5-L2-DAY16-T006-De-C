"""
02_run_selection.py
Run baseline (Low-Confidence Uncertainty Sampling) vs proposed (Embedding K-Means + Uncertainty Diversity Sampling)
on the same image pool using pretrained MobileNetV3-Small.

Outputs:
  - data/selection_results.json (ranks, scores, embeddings cosine similarities, top-N candidate pairs)
  - figures/selected_baseline_grid.jpg (4x5 contact sheet of baseline K=20 images)
  - figures/selected_proposed_grid.jpg (4x5 contact sheet of proposed K=20 images)
"""

import json
import math
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image, ImageOps
from sklearn.cluster import KMeans
from torchvision import models

ROOT = Path(__file__).resolve().parent.parent
POOL_DIR = ROOT / "data" / "pool"
META_PATH = ROOT / "data" / "pool_metadata.json"
OUT_PATH = ROOT / "data" / "selection_results.json"
FIG_DIR = ROOT / "figures"

K = 20
SEED = 16
TOP_PAIRS_PER_METHOD = 15  # Same pair selection rule for both methods: top-15 highest cosine similarity pairs


def extract_features_and_uncertainty(records: List[Dict]) -> Tuple[np.ndarray, np.ndarray, List[str]]:
    weights = models.MobileNet_V3_Small_Weights.DEFAULT
    model = models.mobilenet_v3_small(weights=weights)
    model.eval()
    preprocess = weights.transforms()
    categories = weights.meta["categories"]

    embeddings = []
    uncertainties = []
    top1_labels = []

    with torch.no_grad():
        for rec in records:
            img_path = POOL_DIR / rec["filename"]
            img = Image.open(img_path).convert("RGB")
            x = preprocess(img).unsqueeze(0)

            # Extract penultimate embedding (before final linear classifier)
            feat = model.features(x)
            feat = model.avgpool(feat)
            feat = torch.flatten(feat, 1)
            # MobileNetV3 classifier: [Linear(576, 1024), Hardswish, Dropout, Linear(1024, 1000)]
            emb = model.classifier[0](feat)
            emb = model.classifier[1](emb)
            logits = model.classifier[3](emb)

            probs = F.softmax(logits, dim=1)[0]
            max_prob, pred_idx = torch.max(probs, dim=0)
            # Least-confidence uncertainty in [0, 1]
            uncertainty = float(1.0 - max_prob.item())

            emb_norm = F.normalize(feat, p=2, dim=1)[0].cpu().numpy()
            embeddings.append(emb_norm)
            uncertainties.append(uncertainty)
            top1_labels.append(f"{categories[int(pred_idx)]} ({max_prob.item():.2f})")

    return np.vstack(embeddings), np.array(uncertainties), top1_labels


def select_baseline(uncertainties: np.ndarray, k: int) -> List[int]:
    """Top-K least-confidence (highest uncertainty) deterministic selection."""
    order = np.argsort(-uncertainties, kind="mergesort")
    return [int(i) for i in order[:k]]


def select_proposed(embeddings: np.ndarray, uncertainties: np.ndarray, k: int, seed: int) -> List[int]:
    """
    Uncertainty-Guided K-Means Diversity Selection:
    1. Cluster L2-normalized visual embeddings into K clusters.
    2. From each cluster, select the sample with highest uncertainty score.
    3. Rank selected K samples by uncertainty descending.
    """
    km = KMeans(n_clusters=k, random_state=seed, n_init=20)
    labels = km.fit_predict(embeddings)

    chosen = []
    for cluster_id in range(k):
        members = np.where(labels == cluster_id)[0]
        best_in_cluster = members[int(np.argmax(uncertainties[members]))]
        chosen.append(int(best_in_cluster))

    chosen.sort(key=lambda idx: -uncertainties[idx])
    return chosen


def get_top_pairs(indices: List[int], embeddings: np.ndarray, records: List[Dict], top_n: int) -> List[Dict]:
    """
    Same deterministic pair selection rule for both methods:
    Compute cosine similarity for all C(K, 2) unordered pairs and pick the top_n most similar pairs
    for human near-duplicate inspection.
    """
    pairs = []
    n = len(indices)
    for i in range(n):
        for j in range(i + 1, n):
            idx_a, idx_b = indices[i], indices[j]
            sim = float(np.dot(embeddings[idx_a], embeddings[idx_b]))
            id_a, id_b = records[idx_a]["sample_id"], records[idx_b]["sample_id"]
            if id_a > id_b:
                id_a, id_b = id_b, id_a
            pairs.append({"left_id": id_a, "right_id": id_b, "cosine_sim": round(sim, 4)})
    pairs.sort(key=lambda p: (-p["cosine_sim"], p["left_id"], p["right_id"]))
    return pairs[:top_n]


def save_contact_sheet(
    indices: List[int],
    records: List[Dict],
    uncertainties: np.ndarray,
    title: str,
    out_path: Path,
) -> None:
    cols = 5
    rows = math.ceil(len(indices) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(15, rows * 3.1), dpi=130)
    axes = np.array(axes).reshape(rows, cols)

    for pos in range(rows * cols):
        ax = axes[pos // cols, pos % cols]
        ax.axis("off")
        if pos >= len(indices):
            continue
        idx = indices[pos]
        rec = records[idx]
        img = Image.open(POOL_DIR / rec["filename"]).convert("RGB")
        img = ImageOps.fit(img, (320, 220), method=Image.Resampling.LANCZOS)
        ax.imshow(img)
        ax.set_title(
            f"#{pos + 1} {rec['sample_id']} (u={uncertainties[idx]:.2f})\n{rec['category']}",
            fontsize=8.5,
            pad=4,
        )

    fig.suptitle(title, fontsize=13, fontweight="bold", y=0.995)
    plt.tight_layout(rect=[0, 0, 1, 0.97])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pil_kwargs = {"quality": 88} if out_path.suffix.lower() in (".jpg", ".jpeg") else {}
    fig.savefig(out_path, pil_kwargs=pil_kwargs)
    plt.close(fig)


def main() -> None:
    records = json.loads(META_PATH.read_text(encoding="utf-8"))
    assert len(records) >= K * 2, f"Pool too small: {len(records)} images"

    print(f"Extracting MobileNetV3-Small embeddings & uncertainty for {len(records)} pool images...")
    embeddings, uncertainties, top1_labels = extract_features_and_uncertainty(records)

    base_idx = select_baseline(uncertainties, K)
    prop_idx = select_proposed(embeddings, uncertainties, K, SEED)

    base_pairs = get_top_pairs(base_idx, embeddings, records, TOP_PAIRS_PER_METHOD)
    prop_pairs = get_top_pairs(prop_idx, embeddings, records, TOP_PAIRS_PER_METHOD)

    # Save contact sheets for human verification and report visualization
    save_contact_sheet(
        base_idx,
        records,
        uncertainties,
        f"Baseline: Top-{K} Low-Confidence Uncertainty Sampling (MobileNetV3-Small)",
        FIG_DIR / "selected_baseline_grid.jpg",
    )
    save_contact_sheet(
        prop_idx,
        records,
        uncertainties,
        f"Proposed: Uncertainty-Guided K-Means Diversity Sampling (K={K}, seed={SEED})",
        FIG_DIR / "selected_proposed_grid.jpg",
    )

    def pack(indices: List[int]) -> List[Dict]:
        out = []
        for rank, idx in enumerate(indices, start=1):
            rec = records[idx]
            out.append(
                {
                    "rank": rank,
                    "sample_id": rec["sample_id"],
                    "filename": rec["filename"],
                    "category": rec["category"],
                    "group_id": rec["group_id"],
                    "uncertainty": round(float(uncertainties[idx]), 4),
                    "top1_pred": top1_labels[idx],
                }
            )
        return out

    result = {
        "pool_size": len(records),
        "k": K,
        "seed": SEED,
        "top_pairs_per_method": TOP_PAIRS_PER_METHOD,
        "baseline": {
            "selected": pack(base_idx),
            "candidate_pairs": base_pairs,
            "unique_categories": len({records[i]["category"] for i in base_idx}),
            "mean_uncertainty": round(float(np.mean(uncertainties[base_idx])), 4),
        },
        "proposed": {
            "selected": pack(prop_idx),
            "candidate_pairs": prop_pairs,
            "unique_categories": len({records[i]["category"] for i in prop_idx}),
            "mean_uncertainty": round(float(np.mean(uncertainties[prop_idx])), 4),
        },
    }

    OUT_PATH.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Baseline unique categories: {result['baseline']['unique_categories']}/{K}, mean uncertainty: {result['baseline']['mean_uncertainty']}")
    print(f"Proposed unique categories: {result['proposed']['unique_categories']}/{K}, mean uncertainty: {result['proposed']['mean_uncertainty']}")
    print(f"Saved results to {OUT_PATH}")


if __name__ == "__main__":
    main()

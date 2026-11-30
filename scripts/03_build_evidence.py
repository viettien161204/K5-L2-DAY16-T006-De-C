"""
03_build_evidence.py
Build final UTF-8 submission files from pool metadata, model selection results,
and independent human visual verification:
  - data_manifest.csv
  - evidence/selected.csv
  - evidence/pairs.csv
  - figures/comparison_chart.png
"""

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
META_PATH = ROOT / "data" / "pool_metadata.json"
SEL_JSON_PATH = ROOT / "data" / "selection_results.json"
FIG_DIR = ROOT / "figures"

# Independent visual verification of all 30 unique selected images
# Format: sample_id -> (verified_hard_sample: bool, visual_scene_id: str)
HUMAN_VERIFICATION = {
    # Shared between baseline and proposed (10 images)
    "img-088": (True, "scene-hwy-accident-01"),
    "img-016": (True, "scene-tokyo-crosswalk-01"),
    "img-066": (True, "scene-hanoi-old-corner-01"),
    "img-043": (True, "scene-nyc-bw-truck-01"),
    "img-076": (False, "scene-hcmc-day-street-01"),
    "img-037": (True, "scene-nyc-debris-01"),
    "img-111": (True, "scene-amsterdam-vintage-bike-01"),
    "img-017": (True, "scene-tokyo-bw-alley-01"),
    "img-136": (True, "scene-singapore-wet-street-01"),
    "img-080": (True, "scene-hcmc-basket-vendor-01"),
    # Baseline-only (10 images)
    "img-065": (True, "scene-hanoi-old-corner-01"),   # Near-duplicate of img-066
    "img-032": (True, "scene-paris-courtyard-01"),
    "img-021": (True, "scene-tokyo-vintage-road-01"),
    "img-126": (True, "scene-seoul-night-alley-01"),
    "img-120": (False, "scene-london-day-road-01"),
    "img-025": (False, "scene-paris-side-street-01"),
    "img-020": (True, "scene-tokyo-night-underpass-01"),
    "img-036": (True, "scene-nyc-debris-01"),         # Near-duplicate of img-037
    "img-052": (True, "scene-vn-intersection-01"),
    "img-089": (True, "scene-hwy-accident-01"),       # Same highway incident scene as img-088
    # Proposed-only (10 images)
    "img-071": (False, "scene-hcmc-skyscrapers-01"),
    "img-008": (True, "scene-london-vintage-bus-01"),
    "img-099": (True, "scene-parade-crossing-01"),
    "img-035": (True, "scene-nyc-steam-manhole-01"),
    "img-091": (False, "scene-day-red-crosswalk-01"),
    "img-078": (False, "scene-hcmc-flower-outlier-01"),
    "img-104": (True, "scene-nyc-vintage-taxi-01"),
    "img-101": (False, "scene-nyc-taxi-sticker-01"),
    "img-051": (False, "scene-vn-storefront-01"),
    "img-094": (False, "scene-park-crosswalk-pole-01"),
}

# Verified near-duplicate pairs among top-15 candidate pairs per method
NEAR_DUPLICATE_PAIRS = {
    ("img-036", "img-037"),
    ("img-065", "img-066"),
}


def write_manifest(pool_records: list[dict]) -> None:
    cols = [
        "sample_id", "source_name", "source_url", "source_version", "source_item_id",
        "access_date", "license_ref", "rights_status", "approved_use",
        "rights_checked_on", "rights_checked_by", "share_allowed",
        "transformations", "checksum", "role", "group_id",
    ]
    out_path = ROOT / "data_manifest.csv"
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        for rec in pool_records:
            sid = rec["sample_id"]
            gid = HUMAN_VERIFICATION[sid][1] if sid in HUMAN_VERIFICATION else rec["group_id"]
            row = {c: rec[c] for c in cols}
            row["group_id"] = gid
            writer.writerow(row)
    print(f"Wrote {len(pool_records)} rows to {out_path}")


def write_selected_csv(sel_data: dict) -> dict:
    out_path = ROOT / "evidence" / "selected.csv"
    cols = ["method", "rank", "sample_id", "verified", "reference", "scene_id"]
    summary = {}
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        for method in ("baseline", "proposed"):
            ref_file = f"figures/selected_{method}_grid.jpg"
            scenes = set()
            hard_count = 0
            items = sel_data[method]["selected"]
            for item in items:
                sid = item["sample_id"]
                verified, scene_id = HUMAN_VERIFICATION[sid]
                scenes.add(scene_id)
                if verified:
                    hard_count += 1
                writer.writerow(
                    {
                        "method": method,
                        "rank": item["rank"],
                        "sample_id": sid,
                        "verified": "true" if verified else "false",
                        "reference": ref_file,
                        "scene_id": scene_id,
                    }
                )
            summary[method] = {
                "k": len(items),
                "unique_scenes": len(scenes),
                "hard_samples": hard_count,
            }
    print(f"Wrote {out_path}")
    return summary


def write_pairs_csv(sel_data: dict, summary: dict) -> None:
    out_path = ROOT / "evidence" / "pairs.csv"
    cols = ["method", "left_id", "right_id", "near_duplicate", "reference"]
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        for method in ("baseline", "proposed"):
            ref_file = f"figures/selected_{method}_grid.jpg"
            pairs = sel_data[method]["candidate_pairs"]
            dup_count = 0
            for p in pairs:
                l_id, r_id = p["left_id"], p["right_id"]
                pair_key = tuple(sorted((l_id, r_id)))
                is_dup = pair_key in NEAR_DUPLICATE_PAIRS
                if is_dup:
                    dup_count += 1
                writer.writerow(
                    {
                        "method": method,
                        "left_id": l_id,
                        "right_id": r_id,
                        "near_duplicate": "true" if is_dup else "false",
                        "reference": ref_file,
                    }
                )
            summary[method]["pairs_reviewed"] = len(pairs)
            summary[method]["near_duplicates"] = dup_count
    print(f"Wrote {out_path}")


def plot_comparison(summary: dict) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.0), dpi=150)
    methods = ["Baseline\n(Low-Confidence)", "Proposed\n(K-Means + Uncertainty)"]
    colors = ["#5B8FF9", "#5AD8A6"]

    vals1 = [summary["baseline"]["unique_scenes"], summary["proposed"]["unique_scenes"]]
    bars1 = axes[0].bar(methods, vals1, color=colors, width=0.52)
    axes[0].set_ylim(0, 23)
    axes[0].set_title("Số nhóm cảnh duy nhất\n(cao hơn = đa dạng hơn)", fontsize=10.5, fontweight="bold")
    axes[0].set_ylabel("Số cảnh (trên K=20)")
    for b, v in zip(bars1, vals1):
        axes[0].text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v}/20", ha="center", fontweight="bold")

    vals2 = [summary["baseline"]["near_duplicates"], summary["proposed"]["near_duplicates"]]
    bars2 = axes[1].bar(methods, vals2, color=["#F4664A", "#5AD8A6"], width=0.52)
    axes[1].set_ylim(0, 4)
    axes[1].set_title("Cặp ảnh gần trùng\n(thấp hơn = ít dư thừa hơn)", fontsize=10.5, fontweight="bold")
    axes[1].set_ylabel("Số cặp (trên 15 cặp đã kiểm)")
    for b, v in zip(bars2, vals2):
        pct = 100.0 * v / 15.0
        axes[1].text(b.get_x() + b.get_width() / 2, v + 0.12, f"{v}/15 ({pct:.1f}%)", ha="center", fontweight="bold")

    vals3 = [summary["baseline"]["hard_samples"], summary["proposed"]["hard_samples"]]
    bars3 = axes[2].bar(methods, vals3, color=colors, width=0.52)
    axes[2].set_ylim(0, 23)
    axes[2].set_title("Mẫu khó được giữ lại\n(xác minh bằng mắt)", fontsize=10.5, fontweight="bold")
    axes[2].set_ylabel("Số ảnh khó (trên K=20)")
    for b, v in zip(bars3, vals3):
        pct = 100.0 * v / 20.0
        axes[2].text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v}/20 ({pct:.0f}%)", ha="center", fontweight="bold")

    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", linestyle="--", alpha=0.35)

    fig.suptitle("Day 16 · Đề C — So sánh Baseline vs. Proposed (Pool=140 ảnh, K=20)", fontsize=12, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    out_path = FIG_DIR / "comparison_chart.png"
    fig.savefig(out_path)
    plt.close(fig)
    print(f"Saved chart to {out_path}")


def main() -> None:
    pool_records = json.loads(META_PATH.read_text(encoding="utf-8"))
    sel_data = json.loads(SEL_JSON_PATH.read_text(encoding="utf-8"))

    write_manifest(pool_records)
    summary = write_selected_csv(sel_data)
    write_pairs_csv(sel_data, summary)
    plot_comparison(summary)

    print("\n=== SUMMARY METRICS ===")
    for m in ("baseline", "proposed"):
        s = summary[m]
        print(
            f"{m:8s} | scenes: {s['unique_scenes']}/{s['k']} | "
            f"near_dup: {s['near_duplicates']}/{s['pairs_reviewed']} ({100*s['near_duplicates']/s['pairs_reviewed']:.1f}%) | "
            f"hard: {s['hard_samples']}/{s['k']} ({100*s['hard_samples']/s['k']:.1f}%)"
        )


if __name__ == "__main__":
    main()

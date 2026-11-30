"""
04_verify_submission.py
Automated QA validator for Day 16 Track C submission.
Checks schema, headers, referential integrity, rights compliance, and pair rules.
"""

import csv
import json
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parent.parent


def read_csv_rows(path: Path) -> tuple[List[str], List[dict]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def main() -> None:
    errors: List[str] = []

    sub_path = ROOT / "submission.json"
    sub = json.loads(sub_path.read_text(encoding="utf-8"))
    if sub.get("schema") != "day16-codex-v1":
        errors.append("submission.json: schema must be 'day16-codex-v1'")
    if sub.get("track") != "C":
        errors.append("submission.json: track must be 'C'")
    if not sub.get("group_id"):
        errors.append("submission.json: group_id is empty")
    if sub.get("status") not in ("completed", "partial"):
        errors.append(f"submission.json: status should be completed/partial, got {sub.get('status')}")

    proto = sub.get("protocol", {})
    k = proto.get("k")
    if not isinstance(k, int) or not (15 <= k <= 25):
        errors.append(f"submission.json: protocol.k must be int in [15, 25], got {k}")

    expected_manifest_cols = [
        "sample_id", "source_name", "source_url", "source_version", "source_item_id",
        "access_date", "license_ref", "rights_status", "approved_use",
        "rights_checked_on", "rights_checked_by", "share_allowed",
        "transformations", "checksum", "role", "group_id",
    ]
    m_cols, m_rows = read_csv_rows(ROOT / "data_manifest.csv")
    if m_cols != expected_manifest_cols:
        errors.append(f"data_manifest.csv: header mismatch: {m_cols}")

    manifest_by_id = {}
    for idx, row in enumerate(m_rows, start=2):
        sid = row["sample_id"]
        if sid in manifest_by_id:
            errors.append(f"data_manifest.csv line {idx}: duplicate sample_id {sid}")
        manifest_by_id[sid] = row
        if row["rights_status"] not in ("allowed", "review", "blocked"):
            errors.append(f"data_manifest.csv line {idx}: invalid rights_status {row['rights_status']}")
        if row["share_allowed"] not in ("yes", "no", "review"):
            errors.append(f"data_manifest.csv line {idx}: invalid share_allowed {row['share_allowed']}")
        if row["role"] not in ("train", "dev", "pool", "test", "excluded"):
            errors.append(f"data_manifest.csv line {idx}: invalid role {row['role']}")

    expected_sel_cols = ["method", "rank", "sample_id", "verified", "reference", "scene_id"]
    s_cols, s_rows = read_csv_rows(ROOT / "evidence" / "selected.csv")
    if s_cols != expected_sel_cols:
        errors.append(f"evidence/selected.csv: header mismatch: {s_cols}")

    selected_by_method = {"baseline": set(), "proposed": set()}
    ranks_by_method = {"baseline": [], "proposed": []}
    for idx, row in enumerate(s_rows, start=2):
        m = row["method"]
        if m not in ("baseline", "proposed"):
            errors.append(f"selected.csv line {idx}: invalid method {m}")
            continue
        rank = int(row["rank"])
        ranks_by_method[m].append(rank)
        sid = row["sample_id"]
        if sid in selected_by_method[m]:
            errors.append(f"selected.csv line {idx}: duplicate sample_id {sid} in {m}")
        selected_by_method[m].add(sid)

        if sid not in manifest_by_id:
            errors.append(f"selected.csv line {idx}: sample_id {sid} missing from data_manifest.csv")
        else:
            m_row = manifest_by_id[sid]
            if m_row["role"] != "pool":
                errors.append(f"selected.csv line {idx}: sample_id {sid} has role={m_row['role']} (must be pool)")
            if m_row["rights_status"] != "allowed":
                errors.append(f"selected.csv line {idx}: sample_id {sid} has rights_status={m_row['rights_status']}")

        if row["verified"] not in ("true", "false"):
            errors.append(f"selected.csv line {idx}: verified must be true/false, got {row['verified']}")
        if not row["scene_id"]:
            errors.append(f"selected.csv line {idx}: empty scene_id")

    for m in ("baseline", "proposed"):
        if sorted(ranks_by_method[m]) != list(range(1, (k or 0) + 1)):
            errors.append(f"selected.csv: {m} ranks must be 1..{k}, got {ranks_by_method[m]}")

    expected_pair_cols = ["method", "left_id", "right_id", "near_duplicate", "reference"]
    p_cols, p_rows = read_csv_rows(ROOT / "evidence" / "pairs.csv")
    if p_cols != expected_pair_cols:
        errors.append(f"evidence/pairs.csv: header mismatch: {p_cols}")

    seen_pairs = {"baseline": set(), "proposed": set()}
    for idx, row in enumerate(p_rows, start=2):
        m = row["method"]
        if m not in ("baseline", "proposed"):
            errors.append(f"pairs.csv line {idx}: invalid method {m}")
            continue
        l_id, r_id = row["left_id"], row["right_id"]
        if l_id == r_id:
            errors.append(f"pairs.csv line {idx}: self-pair {l_id}")
        if l_id not in selected_by_method[m] or r_id not in selected_by_method[m]:
            errors.append(f"pairs.csv line {idx}: pair ({l_id}, {r_id}) not both in selected.csv for {m}")
        pair_key = tuple(sorted((l_id, r_id)))
        if pair_key in seen_pairs[m]:
            errors.append(f"pairs.csv line {idx}: duplicate pair {pair_key} in {m}")
        seen_pairs[m].add(pair_key)
        if row["near_duplicate"] not in ("true", "false"):
            errors.append(f"pairs.csv line {idx}: near_duplicate must be true/false, got {row['near_duplicate']}")

    if len(seen_pairs["baseline"]) != len(seen_pairs["proposed"]):
        errors.append(
            f"pairs.csv: unequal pair count (baseline={len(seen_pairs['baseline'])}, proposed={len(seen_pairs['proposed'])})"
        )

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        raise SystemExit(1)

    print("ALL VALIDATION CHECKS PASSED!")
    print(f"  - Manifest samples : {len(manifest_by_id)}")
    print(f"  - Selected / method: baseline={len(selected_by_method['baseline'])}, proposed={len(selected_by_method['proposed'])}")
    print(f"  - Pairs / method   : baseline={len(seen_pairs['baseline'])}, proposed={len(seen_pairs['proposed'])}")


if __name__ == "__main__":
    main()

"""
01_fetch_pool.py
Fetch an open-licensed pool of urban/traffic/street images from Wikimedia Commons API.
Only images with explicit open licenses (CC0, Public Domain, CC BY, CC BY-SA) are included.
Saves images to data/pool/ and metadata to data/pool_metadata.json.
"""

import hashlib
import json
import os
import re
import time
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional

import requests

ROOT = Path(__file__).resolve().parent.parent
POOL_DIR = ROOT / "data" / "pool"
META_PATH = ROOT / "data" / "pool_metadata.json"

API_URL = "https://commons.wikimedia.org/w/api.php"
HEADERS = {
    "User-Agent": "VinUni-AI-Lab-Day16-Group2A202603140/1.0 (educational research; contact: student-lab@vinuni.edu.vn)"
}

# Categories with varying target counts to simulate real-world unlabeled pools
# (some repeated scenes/conditions with more images, others sparser).
CATEGORIES = [
    ("Buses_in_London", 12),
    ("Streets_in_Tokyo", 12),
    ("Streets_in_Paris", 10),
    ("Streets_in_New_York_City", 10),
    ("Motorcycles_in_Vietnam", 10),
    ("Traffic_in_Bangkok", 10),
    ("Streets_in_Hanoi", 10),
    ("Streets_in_Ho_Chi_Minh_City", 10),
    ("Traffic_congestion", 10),
    ("Pedestrian_crossings", 10),
    ("Taxis_in_New_York_City", 8),
    ("Bicycles_in_Amsterdam", 8),
    ("Streets_in_London", 8),
    ("Streets_in_Seoul", 8),
    ("Streets_in_Singapore", 8),
]

ALLOWED_LICENSE_PATTERNS = [
    r"cc[- ]?by",
    r"cc0",
    r"public domain",
    r"pd[- ]",
]


def is_open_license(license_str: str) -> bool:
    s = license_str.lower().strip()
    if not s:
        return False
    if "non-commercial" in s or "nc" in re.split(r"[^a-z]+", s):
        return False
    if "no derivatives" in s or "nd" in re.split(r"[^a-z]+", s):
        return False
    return any(re.search(pat, s) for pat in ALLOWED_LICENSE_PATTERNS)


def fetch_category_files(category: str, limit: int = 35) -> List[str]:
    params = {
        "action": "query",
        "list": "categorymembers",
        "cmtitle": f"Category:{category}",
        "cmtype": "file",
        "cmlimit": limit,
        "format": "json",
    }
    resp = requests.get(API_URL, params=params, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    return [m["title"] for m in data.get("query", {}).get("categorymembers", [])]


def fetch_file_info(titles: List[str]) -> List[Dict]:
    if not titles:
        return []
    params = {
        "action": "query",
        "titles": "|".join(titles[:20]),
        "prop": "imageinfo",
        "iiprop": "url|mime|extmetadata|size",
        "iiurlwidth": 400,
        "format": "json",
    }
    resp = requests.get(API_URL, params=params, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    pages = resp.json().get("query", {}).get("pages", {})
    results = []
    for page_id, page in pages.items():
        if int(page_id) < 0:
            continue
        infos = page.get("imageinfo", [])
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png"):
            continue
        ext = info.get("extmetadata", {})
        lic_short = ext.get("LicenseShortName", {}).get("value", "")
        lic_url = ext.get("LicenseUrl", {}).get("value", "")
        if not is_open_license(lic_short):
            continue
        thumb_url = info.get("thumburl") or info.get("url")
        desc_url = info.get("descriptionurl", "")
        if not thumb_url or not desc_url:
            continue
        results.append(
            {
                "page_id": str(page_id),
                "title": page.get("title", ""),
                "description_url": desc_url,
                "thumb_url": thumb_url,
                "license_short": re.sub(r"<[^>]+>", "", lic_short).strip(),
                "license_url": lic_url,
                "mime": mime,
                "orig_width": info.get("width", 0),
                "orig_height": info.get("height", 0),
            }
        )
    return results


def download_image(url: str, dest: Path) -> Optional[str]:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=25)
        resp.raise_for_status()
        content = resp.content
        if len(content) < 3000:
            return None
        dest.write_bytes(content)
        return hashlib.sha256(content).hexdigest()[:16]
    except Exception as exc:
        print(f"  [warn] Failed to download {url}: {exc}")
        return None


def main() -> None:
    POOL_DIR.mkdir(parents=True, exist_ok=True)
    today_str = date.today().isoformat()
    seen_page_ids = set()
    records = []
    sample_idx = 1

    for cat, target_count in CATEGORIES:
        print(f"Fetching category: {cat} (target={target_count})")
        try:
            titles = fetch_category_files(cat, limit=max(30, target_count * 3))
        except Exception as exc:
            print(f"  [warn] Category fetch failed for {cat}: {exc}")
            continue

        # Batch fetch metadata
        candidates = []
        for i in range(0, len(titles), 20):
            try:
                candidates.extend(fetch_file_info(titles[i : i + 20]))
            except Exception as exc:
                print(f"  [warn] imageinfo failed: {exc}")
            time.sleep(0.2)

        added = 0
        for item in candidates:
            if added >= target_count:
                break
            pid = item["page_id"]
            if pid in seen_page_ids:
                continue
            ext = ".jpg" if item["mime"] == "image/jpeg" else ".png"
            sample_id = f"img-{sample_idx:03d}"
            filename = f"{sample_id}{ext}"
            dest = POOL_DIR / filename

            checksum = download_image(item["thumb_url"], dest)
            if not checksum:
                continue

            seen_page_ids.add(pid)
            license_ref = item["license_short"]
            if item["license_url"]:
                license_ref = f"{item['license_short']} ({item['license_url']})"

            records.append(
                {
                    "sample_id": sample_id,
                    "filename": filename,
                    "category": cat,
                    "source_name": "Wikimedia Commons",
                    "source_url": item["description_url"],
                    "source_version": f"commons-api-{today_str}",
                    "source_item_id": f"pageid:{pid}",
                    "access_date": today_str,
                    "license_ref": license_ref,
                    "rights_status": "allowed",
                    "approved_use": "academic-lab",
                    "rights_checked_on": today_str,
                    "rights_checked_by": "Pham Lam Anh (03029)",
                    "share_allowed": "yes",
                    "transformations": "wikimedia_thumb_400px",
                    "checksum": f"sha256:{checksum}",
                    "role": "pool",
                    "group_id": f"cat-{cat.lower().replace('_', '-')}",
                }
            )
            sample_idx += 1
            added += 1
            time.sleep(0.15)
        print(f"  -> added {added} images (total={len(records)})")

    META_PATH.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Done! Saved {len(records)} images and metadata to {META_PATH}")


if __name__ == "__main__":
    main()

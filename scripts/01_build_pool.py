"""Step 1: sample the candidate pool from COCO val2017, download images,
derive independent GT facts (scene group, hard flag) and write data_manifest.csv."""
import csv, hashlib, random, sys, urllib.request
from collections import defaultdict
from datetime import date
from common import *

coco = load_coco()
lic = {l["id"]: l for l in coco["licenses"]}
supercat = {c["id"]: c["supercategory"] for c in coco["categories"]}

cands = sorted((im for im in coco["images"] if im["license"] in ALLOWED_LICENSES),
               key=lambda im: im["id"])
rng = random.Random(SEED)
pool = sorted(rng.sample(cands, POOL_SIZE), key=lambda im: im["id"])
print(f"candidates with license {sorted(ALLOWED_LICENSES)}: {len(cands)} -> pool {len(pool)}")

anns = defaultdict(list)
for a in coco["annotations"]:
    anns[a["image_id"]].append(a)

IMG_DIR.mkdir(parents=True, exist_ok=True)
WORK.mkdir(parents=True, exist_ok=True)
today = date.today().isoformat()

facts_rows, manifest_rows = [], []
for i, im in enumerate(pool):
    dst = IMG_DIR / im["file_name"]
    if not dst.exists():
        urllib.request.urlretrieve(im["coco_url"], dst)
    sha = hashlib.sha256(dst.read_bytes()).hexdigest()

    # Independent GT facts (never used by either selection method)
    area_by_sc = defaultdict(float)
    small_person = 0
    for a in anns[im["id"]]:
        area_by_sc[supercat[a["category_id"]]] += a["area"]
        if a["category_id"] == PERSON_CAT and not a["iscrowd"] and a["area"] < SMALL_AREA:
            small_person += 1
    scene = max(area_by_sc, key=area_by_sc.get) if area_by_sc else "unknown"
    sid = sample_id(im["id"])
    facts_rows.append(dict(sample_id=sid, file_name=im["file_name"], scene_id=scene,
                           n_objects=len(anns[im["id"]]), n_small_person=small_person,
                           hard=str(small_person > 0).lower()))
    L = lic[im["license"]]
    manifest_rows.append(dict(
        sample_id=sid, source_name="COCO val2017", source_url=im["flickr_url"],
        source_version="2017", source_item_id=str(im["id"]), access_date=today,
        license_ref=f"{L['name']} ({L['url']}); COCO annotations CC BY 4.0",
        rights_status="allowed", approved_use="lab-research-education",
        rights_checked_on=today, rights_checked_by="T006", share_allowed="yes",
        transformations="none (thumbnails resized only for evidence sheets)",
        checksum=f"sha256:{sha}", role="pool", group_id=scene))
    if (i + 1) % 50 == 0:
        print(f"  downloaded {i+1}/{len(pool)}", file=sys.stderr)

with open(WORK / "gt_facts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(facts_rows[0]))
    w.writeheader(); w.writerows(facts_rows)

with open(ROOT / "data_manifest.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(manifest_rows[0]))
    w.writeheader(); w.writerows(manifest_rows)

n_hard = sum(r["hard"] == "true" for r in facts_rows)
print(f"pool hard prevalence: {n_hard}/{len(facts_rows)}; scenes: {len({r['scene_id'] for r in facts_rows})}")

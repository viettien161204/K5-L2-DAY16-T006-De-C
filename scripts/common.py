"""Shared config + helpers for Day 16 · Đề C."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
IMG_DIR = DATA / "images"
ANN = DATA / "annotations" / "instances_val2017.json"
EVID = ROOT / "evidence"
WORK = DATA / "work"  # intermediate artefacts (embeddings, pool list)

SEED = 16
POOL_SIZE = 500
K = 20
ALLOWED_LICENSES = {4, 5}  # CC BY 2.0, CC BY-SA 2.0 -> share with attribution
SMALL_AREA = 32 * 32       # COCO "small" object threshold (pixels^2)
PERSON_CAT = 1


def load_coco():
    return json.loads(ANN.read_text())


def sample_id(image_id: int) -> str:
    return f"coco-{image_id:012d}"


def image_id_from_sample(sid: str) -> int:
    return int(sid.split("-")[1])

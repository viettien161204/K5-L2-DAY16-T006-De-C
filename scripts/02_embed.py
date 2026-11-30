"""Step 2: image embeddings (ResNet-50 ImageNet, penultimate layer, L2-normalised)
plus a 64-bit dHash per image for near-duplicate screening."""
import csv
import numpy as np, torch, torchvision
from PIL import Image
from common import *

torch.manual_seed(SEED)
rows = list(csv.DictReader(open(WORK / "gt_facts.csv", encoding="utf-8")))

w = torchvision.models.ResNet50_Weights.IMAGENET1K_V2
model = torchvision.models.resnet50(weights=w)
model.fc = torch.nn.Identity()
model.eval()
tf = w.transforms()


def dhash(img, n=8):
    g = np.asarray(img.convert("L").resize((n + 1, n), Image.BILINEAR), dtype=np.int16)
    return np.packbits((g[:, 1:] > g[:, :-1]).flatten())


feats, hashes = [], []
with torch.no_grad():
    for i in range(0, len(rows), 32):
        imgs = [Image.open(IMG_DIR / r["file_name"]).convert("RGB") for r in rows[i:i + 32]]
        feats.append(model(torch.stack([tf(im) for im in imgs])).numpy())
        hashes += [dhash(im) for im in imgs]
        print(f"  embedded {min(i+32, len(rows))}/{len(rows)}")

X = np.concatenate(feats).astype(np.float32)
X /= np.linalg.norm(X, axis=1, keepdims=True)
np.savez(WORK / "embeddings.npz", X=X, dhash=np.stack(hashes),
         sample_id=np.array([r["sample_id"] for r in rows]))
print("saved", X.shape, "torch", torch.__version__, "torchvision", torchvision.__version__)

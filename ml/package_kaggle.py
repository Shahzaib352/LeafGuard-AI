"""Builds the Kaggle training package: <split>/<class>/<file>.jpg at 320 px short side.

Adds a "not_leaf" class from Caltech-101 (CC BY 4.0), leaving out plant categories.
"""
import csv, os, random, sys, zipfile
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(sys.argv[1]); OUT = ROOT / "kaggle_pkg"
SIDE = 320
random.seed(2026)

def save(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w, h = im.size; s = SIDE / min(w, h)
        if s < 1:
            im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
        im.save(dst, "JPEG", quality=88)

rows = []
for r in csv.DictReader(open(ROOT / "clean/manifest.csv")):
    dst = OUT / r["split"] / r["class"] / Path(r["path"]).name
    save(ROOT / "clean" / r["path"], dst)
    rows.append((r["split"], r["class"], r["crop"], r["source"], r["licence"]))

PLANTS = {"bonsai", "lotus", "sunflower", "water_lilly", "joshua_tree", "strawberry", "BACKGROUND_Google", "Faces_easy"}
cal = ROOT / "raw/caltech101/101_ObjectCategories"
files = [p for d in sorted(cal.iterdir()) if d.is_dir() and d.name not in PLANTS for p in sorted(d.glob("*.jpg"))]
random.shuffle(files)
files = files[:1600]
for i, p in enumerate(files):
    split = "train" if i < 1120 else "val" if i < 1360 else "test"
    save(p, OUT / split / "not_leaf" / f"caltech_{p.parent.name}_{p.stem}.jpg")
    rows.append((split, "not_leaf", "none", "caltech101", "CC BY 4.0"))

with open(OUT / "labels.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["split", "class", "crop", "source", "licence"]); w.writerows(rows)

counts = {}
for s, c, *_ in rows:
    counts.setdefault(s, 0); counts[s] += 1
print("images per split:", counts, "classes:", len({c for _, c, *_ in rows}))
for split in ("train", "val", "test"):
    z = ROOT / f"leafguard_{split}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:
        for p in sorted((OUT / split).rglob("*.jpg")):
            zf.write(p, p.relative_to(OUT))
        if split == "train":
            zf.write(OUT / "labels.csv", "labels.csv")
    print(z.name, round(z.stat().st_size / 1e6), "MB")

"""
Builds the cleaned LeafGuard AI training dataset from the extracted sources.

For every source folder that maps to one of our classes (mapping.json):
  1. Open the image; skip it if it is broken or smaller than 128 px.
  2. Turn it upright (EXIF), convert to RGB, resize so the SHORT side is 512 px
     (models train at 224-384 px; 512 leaves room for cropping), save as JPEG.
  3. Compute a perceptual hash. Near-identical photos (Hamming distance <= 4)
     inside one class are kept once. If the same photo appears in two different
     classes, all copies are dropped (the label is uncertain).
  4. Split into train / val / test (70 / 15 / 15) per class, with a fixed seed,
     so the split is the same every time.

Outputs in ../clean/:
  images/<class>/<source>__<n>.jpg
  manifest.csv   one row per image: path, class, crop, source, licence, split, size, hash
  summary.json   counts per class, per source and per split, plus what was dropped
Usage: python3 build_dataset.py
"""
import csv, hashlib, json, os, random, sys
from collections import Counter, defaultdict

import imagehash
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
EXTRACTED = os.path.join(HERE, "..", "extracted")
CLEAN = os.path.join(HERE, "..", "clean")
IMAGES = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp")
SHORT_SIDE, MIN_SIDE, NEAR = 512, 128, 4
SEED = 2026
Image.MAX_IMAGE_PIXELS = 120_000_000

config = json.load(open(os.path.join(HERE, "mapping.json")))
sources, classes = config["sources"], config["classes"]

def class_for(source, rel_dir):
    """First matching rule wins. A rule is [folder-substring, class or null]."""
    low = rel_dir.lower().replace("\\", "/")
    for must in sources[source].get("exclude", []):
        if must.lower() in low:
            return None
    for pattern, cls in sources[source]["rules"]:
        if pattern.lower() in low:
            return cls
    return None

def main():
    out_dir = os.path.join(CLEAN, "images")
    os.makedirs(out_dir, exist_ok=True)
    rows, dropped = [], Counter()
    unmapped = Counter()
    seen_exact = {}
    n = Counter()
    for source in sources:
        root = os.path.join(HERE, "..", sources[source]["root"]) if "root" in sources[source] else os.path.join(EXTRACTED, source)
        if not os.path.isdir(root):
            print("missing source (not downloaded yet):", source)
            continue
        for d, _, files in os.walk(root):
            rel = "/" + os.path.relpath(d, root)
            imgs = sorted(f for f in files if f.lower().endswith(IMAGES))
            if not imgs:
                continue
            cls = class_for(source, rel)
            if cls is None:
                unmapped[f"{source}/{rel}"] += len(imgs)
                continue
            assert cls in classes, cls
            skip_names = [x.lower() for x in sources[source].get("exclude_files", [])]
            for f in imgs:
                if any(x in f.lower() for x in skip_names):
                    dropped["augmented copy (skipped)"] += 1
                    continue
                path = os.path.join(d, f)
                raw = open(path, "rb").read()
                digest = hashlib.sha1(raw).hexdigest()
                if digest in seen_exact:
                    dropped["exact duplicate file"] += 1
                    if seen_exact[digest] != cls:
                        dropped["exact duplicate in another class"] += 1
                        rows.append({"conflict": digest})
                    continue
                seen_exact[digest] = cls
                try:
                    with Image.open(path) as im:
                        im = ImageOps.exif_transpose(im).convert("RGB")
                except Exception:
                    dropped["broken file"] += 1
                    continue
                if min(im.size) < MIN_SIDE:
                    dropped["too small"] += 1
                    continue
                scale = SHORT_SIDE / min(im.size)
                if scale < 1:
                    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
                n[source] += 1
                name = f"{source}__{n[source]:05d}.jpg"
                os.makedirs(os.path.join(out_dir, cls), exist_ok=True)
                im.save(os.path.join(out_dir, cls, name), "JPEG", quality=90)
                rows.append({
                    "path": f"images/{cls}/{name}", "class": cls, "crop": cls.split("_")[0], "source": source,
                    "licence": sources[source]["licence"], "width": im.width, "height": im.height,
                    "phash": str(imagehash.phash(im)), "sha1": digest, "original": os.path.join(rel, f),
                })

    # Drop exact duplicates that appeared under two classes.
    conflicts = {r["conflict"] for r in rows if "conflict" in r}
    rows = [r for r in rows if "conflict" not in r]
    keep = []
    for r in rows:
        if r["sha1"] in conflicts:
            os.remove(os.path.join(CLEAN, r["path"]))
            dropped["removed: same file in two classes"] += 1
        else:
            keep.append(r)
    rows = keep

    # Near duplicates (perceptual hash), compared within each crop using numpy.
    import numpy as np
    hashes = np.array([int(r["phash"], 16) for r in rows], dtype=np.uint64)
    by_crop = defaultdict(list)
    for i, r in enumerate(rows):
        by_crop[r["crop"]].append(i)
    remove = set()
    for crop, idx in by_crop.items():
        idx = np.array(idx)
        h = hashes[idx]
        for pos in range(len(idx)):
            a = int(idx[pos])
            if a in remove:
                continue
            x = np.bitwise_xor(h[pos + 1:], h[pos])
            dist = np.unpackbits(x.view(np.uint8).reshape(-1, 8), axis=1).sum(axis=1)
            for b in idx[pos + 1:][dist <= NEAR]:
                b = int(b)
                if b in remove:
                    continue
                if rows[a]["class"] == rows[b]["class"]:
                    remove.add(b)
                    dropped["near duplicate (same class)"] += 1
                else:
                    remove.update((a, b))
                    dropped["near duplicate in two classes"] += 2
    for i in sorted(remove):
        os.remove(os.path.join(CLEAN, rows[i]["path"]))
    rows = [r for i, r in enumerate(rows) if i not in remove]

    # Split 70/15/15 per class with a fixed seed.
    rng = random.Random(SEED)
    by_class = defaultdict(list)
    for r in rows:
        by_class[r["class"]].append(r)
    for cls, items in by_class.items():
        items.sort(key=lambda r: r["path"])
        rng.shuffle(items)
        k = len(items)
        n_test, n_val = round(k * 0.15), round(k * 0.15)
        for i, r in enumerate(items):
            r["split"] = "test" if i < n_test else "val" if i < n_test + n_val else "train"

    fields = ["path", "class", "crop", "split", "source", "licence", "width", "height", "phash", "sha1", "original"]
    with open(os.path.join(CLEAN, "manifest.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in sorted(rows, key=lambda r: r["path"]):
            w.writerow(r)

    summary = {
        "total_images": len(rows),
        "per_class": {c: dict(Counter(r["split"] for r in rows if r["class"] == c), total=sum(1 for r in rows if r["class"] == c)) for c in classes},
        "per_source": dict(Counter(r["source"] for r in rows)),
        "dropped": dict(dropped),
        "unmapped_folders": dict(unmapped),
        "settings": {"short_side_px": SHORT_SIDE, "min_side_px": MIN_SIDE, "near_duplicate_hamming": NEAR, "seed": SEED, "split": "70/15/15"},
    }
    json.dump(summary, open(os.path.join(CLEAN, "summary.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))

if __name__ == "__main__":
    main()

"""
Runs the trained leaf model (ONNX) on a photo. Used by aimodel.analysis.

The model files live in ml/models/<name>-<version>/ (one .onnx file + labels.json),
for example ml/models/pulse-1.0/. The model in use is the release the admin made active.
ONNX Runtime is only installed where the Python version supports it (the server);
without it, get_model() returns None and scans simply wait for analysis.
"""

import json
import logging
import threading
from pathlib import Path

from django.conf import settings
from PIL import Image, ImageOps

try:
    import numpy as np
    import onnxruntime as ort
except ImportError:  # e.g. Python 3.15 on the laptops
    np = ort = None

logger = logging.getLogger(__name__)
_lock = threading.Lock()
_cache = {}

# Class names in the model that differ from the disease codes in the database.
DISEASE_CODE = {"wheat_septoria": "septoria_leaf_blotch"}


def split_class(name):
    """'wheat_yellow_rust' -> ('wheat', 'yellow_rust'); 'maize_healthy' -> ('maize', 'healthy'); 'not_leaf' -> (None, None)."""
    if name == "not_leaf":
        return None, None
    crop, disease = name.split("_", 1)
    return crop, DISEASE_CODE.get(name, disease)


def model_folder(release):
    """Folder of a model version: ModelRelease 'Pulse' '1.0' -> ml/models/pulse-1.0"""
    return Path(settings.AI_MODELS_ROOT) / f"{release.name.lower()}-{release.version}"


def onnx_file(folder):
    files = sorted(Path(folder).glob("*.onnx"))
    if len(files) != 1:
        raise ValueError(f"Expected one .onnx file in {folder}, found {len(files)}")
    return files[0]


def files_ready(release):
    """True if the folder of this version has its model file and labels.json."""
    folder = model_folder(release)
    try:
        onnx_file(folder)
    except ValueError:
        return False
    return (folder / "labels.json").exists()


class LeafModel:
    def __init__(self, folder):
        folder = Path(folder)
        self.labels = json.loads((folder / "labels.json").read_text())
        self.classes = self.labels["classes"]
        self.label = f'{self.labels["name"]} {self.labels["version"]}'
        self.crops = {split_class(c)[0] for c in self.classes} - {None}
        self.session = ort.InferenceSession(str(onnx_file(folder)), providers=["CPUExecutionProvider"])

    def _prepare(self, image):
        image = ImageOps.exif_transpose(image).convert("RGB")
        scale = self.labels["resize"] / min(image.size)
        image = image.resize((round(image.width * scale), round(image.height * scale)), Image.BILINEAR)
        size = self.labels["image_size"]
        left, top = (image.width - size) // 2, (image.height - size) // 2
        image = image.crop((left, top, left + size, top + size))
        array = (np.asarray(image, dtype=np.float32) / 255 - self.labels["mean"]) / self.labels["std"]
        return array.transpose(2, 0, 1)[None].astype(np.float32)

    def predict(self, image):
        """Returns [(class name, probability), ...] from most to least likely."""
        logits = self.session.run(None, {"image": self._prepare(image)})[0][0]
        probs = np.exp(logits - logits.max())
        probs /= probs.sum()
        order = probs.argsort()[::-1]
        return [(self.classes[i], float(probs[i])) for i in order]


def get_model(release=None):
    """The loaded model of the active release (or of the given one).

    None if ONNX Runtime is missing, no release is active, or its files are missing.
    """
    if ort is None:
        return None
    if release is None:
        from .models import ModelRelease

        release = ModelRelease.objects.filter(status="active").order_by("-released_at").first()
        if release is None:
            return None
    folder = model_folder(release)
    with _lock:
        if folder not in _cache:
            try:
                _cache[folder] = LeafModel(folder)
            except (OSError, ValueError, KeyError):
                logger.exception("Could not load the AI model from %s", folder)
                _cache[folder] = None
        return _cache[folder]

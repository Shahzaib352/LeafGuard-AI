"""
Runs the trained leaf model (ONNX) on a photo. Used by aimodel.analysis.

The model files live in ml/models/<name>-<version>/ (vision.onnx + labels.json).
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


class LeafModel:
    def __init__(self, folder):
        folder = Path(folder)
        self.labels = json.loads((folder / "labels.json").read_text())
        self.classes = self.labels["classes"]
        self.label = f'{self.labels["name"]} {self.labels["version"]}'
        self.crops = {split_class(c)[0] for c in self.classes} - {None}
        self.session = ort.InferenceSession(str(folder / "vision.onnx"), providers=["CPUExecutionProvider"])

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


def get_model():
    """The loaded model, or None if ONNX Runtime or the model files are missing."""
    if ort is None:
        return None
    folder = Path(settings.AI_MODEL_DIR)
    with _lock:
        if folder not in _cache:
            try:
                _cache[folder] = LeafModel(folder)
            except (OSError, ValueError, KeyError):
                logger.exception("Could not load the AI model from %s", folder)
                _cache[folder] = None
        return _cache[folder]

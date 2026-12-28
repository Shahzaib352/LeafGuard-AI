"""
Analyses a scan with the AI model (Sprint 3).

Order of checks:
  DD-05  photo too small or too dark                         -> status "poor_quality"
  ET-03  not a leaf                                           -> status "not_leaf"
  DD-05  leaf photo too bright or too blurry                  -> status "poor_quality"
  ET-04  crop or disease the model does not support           -> status "unsupported"
  DD-04  no crop chosen: the crop the model found is filled in
  DD-06/07  disease (or healthy) and confidence
  ET-05  confidence below the admin's threshold (AP-06)       -> status "uncertain"
  ET-06  the three most likely results are saved
Nothing happens until a model version has been released on the AI Model page.
"""

import logging

from django.utils import timezone
from PIL import Image

from farms.models import Crop, Disease

from .inference import get_model, split_class
from .models import AISettings, ModelRelease
from .quality import check_quality

logger = logging.getLogger(__name__)


def model_ready():
    model = get_model()
    if model is None or not ModelRelease.objects.filter(status="active").exists():
        return None
    return model


def _names(crop_code, disease_code):
    crop = Crop.objects.filter(code=crop_code).first()
    disease = Disease.objects.filter(crop=crop, code=disease_code).first() if crop else None
    healthy = disease_code == "healthy"
    return {
        "crop": crop_code,
        "crop_en": crop.name_en if crop else crop_code,
        "crop_ur": crop.name_ur if crop else crop_code,
        "disease": disease_code,
        "disease_id": disease.id if disease else None,
        "disease_en": "Healthy" if healthy else (disease.name_en if disease else disease_code),
        "disease_ur": "صحت مند" if healthy else (disease.name_ur if disease else disease_code),
    }


def _reset(scan):
    scan.disease = None
    scan.confidence = None
    scan.is_healthy = False
    scan.crop_mismatch = False
    scan.predicted_crop = None
    scan.quality_issue = ""
    scan.top_predictions = []


def analyse(scan):
    """Runs the model on one scan and saves the result. Returns False if no model is ready."""
    model = model_ready()
    if model is None:
        return False
    with scan.image.open("rb") as file:
        image = Image.open(file)
        image.load()

    _reset(scan)
    scan.analysed_at = timezone.now()
    scan.model_version = model.label

    # A photo that is too small or too dark cannot be judged at all.
    issue = check_quality(image)
    if issue in ("too_small", "too_dark"):
        scan.status, scan.quality_issue = "poor_quality", issue
        scan.save()
        return True

    predictions = model.predict(image)
    top_class, top_prob = predictions[0]
    scan.confidence = round(top_prob, 4)
    scan.top_predictions = [
        {**_names(*split_class(name)), "probability": round(prob, 4)}
        for name, prob in predictions if name != "not_leaf"
    ][:3]

    if top_class == "not_leaf":
        # Checked before brightness and blur: "not a leaf" is the more useful message
        # for a logo or a screenshot on a white background.
        scan.status = "not_leaf"
        scan.save()
        return True

    if issue:  # too bright or too blurry
        scan.status, scan.quality_issue = "poor_quality", issue
        scan.confidence, scan.top_predictions = None, []
        scan.save()
        return True

    crop_code, disease_code = split_class(top_class)
    if scan.crop and scan.crop.code not in model.crops:
        scan.status = "unsupported"
        scan.save()
        return True

    found_crop = Crop.objects.filter(code=crop_code).first()
    if scan.crop is None:
        scan.crop, scan.crop_auto = found_crop, True          # DD-04
    elif scan.crop.code != crop_code:
        scan.crop_mismatch, scan.predicted_crop = True, found_crop

    if disease_code == "healthy":
        scan.is_healthy = True
    else:
        disease = Disease.objects.filter(
            crop__code=crop_code, code=disease_code, is_active=True, crop__is_active=True
        ).first()
        if disease is None:  # hidden or retired by the admin (AP-05)
            scan.status = "unsupported"
            scan.save()
            return True
        scan.disease = disease

    threshold = float(AISettings.current().confidence_threshold)
    scan.status = "analysed" if top_prob >= threshold else "uncertain"
    scan.save()
    return True


def analyse_safely(scan):
    """Never lets a model problem break an upload."""
    try:
        return analyse(scan)
    except Exception:  # noqa: BLE001
        logger.exception("Analysis failed for scan %s", scan.pk)
        return False


def analyse_waiting():
    """Analyses scans that were uploaded while no model was released."""
    from scans.models import Scan

    done = 0
    for scan in Scan.objects.filter(status="pending").select_related("crop")[:500]:
        done += bool(analyse_safely(scan))
    return done

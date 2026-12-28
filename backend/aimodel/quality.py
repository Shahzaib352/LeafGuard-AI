"""DD-05: a quick check that a leaf photo is usable before the model looks at it."""

from PIL import ImageOps

MIN_SIDE = 128          # pixels on the short side
MIN_BRIGHTNESS = 45     # brightness of the brightest 10% of the photo, 0-255
MAX_BRIGHTNESS = 235    # average brightness, for washed-out photos
MIN_SHARPNESS = 25      # variance of the Laplacian on a 512 px copy


def measure(image):
    """Returns (short side, bright-part brightness, average brightness, sharpness) of a PIL image."""
    import numpy as np  # only needed where the model runs (the server)

    image = ImageOps.exif_transpose(image).convert("L")
    short_side = min(image.size)
    scale = 512 / max(image.size)
    if scale < 1:
        image = image.resize((round(image.width * scale), round(image.height * scale)))
    a = np.asarray(image, dtype=np.float32)
    lap = -4 * a[1:-1, 1:-1] + a[:-2, 1:-1] + a[2:, 1:-1] + a[1:-1, :-2] + a[1:-1, 2:]
    # The bright part of the photo is used for "too dark", so a dark background behind a lit leaf still passes.
    return short_side, float(np.percentile(a, 90)), float(a.mean()), float(lap.var())


def check_quality(image):
    """Returns None if the photo is usable, otherwise a reason code."""
    short_side, bright_part, average, sharpness = measure(image)
    if short_side < MIN_SIDE:
        return "too_small"
    if bright_part < MIN_BRIGHTNESS:
        return "too_dark"
    if average > MAX_BRIGHTNESS:
        return "too_bright"
    if sharpness < MIN_SHARPNESS:
        return "too_blurry"
    return None

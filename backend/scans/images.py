"""
Checks and cleans an uploaded leaf photo (DD-01, DD-02).

- Only real JPG and PNG images up to 10 MB are accepted (the file contents
  are checked, not only the name).
- The photo is turned the right way up and saved again as JPG without its
  hidden details (EXIF), because phone photos often contain the exact GPS
  position of the farm.
- Very large photos are reduced to 2048 pixels on the longest side, which is
  more than the AI model needs and saves storage.
"""

from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, ImageOps, UnidentifiedImageError
from rest_framework import serializers

MAX_BYTES = 10 * 1024 * 1024
MIN_SIDE = 64
MAX_SIDE = 2048
ALLOWED_FORMATS = {"JPEG", "PNG"}
Image.MAX_IMAGE_PIXELS = 60_000_000  # refuses "decompression bomb" files


def error(message, code):
    return serializers.ValidationError(message, code=code)


def clean_leaf_image(upload):
    if upload.size > MAX_BYTES:
        raise error("The photo is larger than 10 MB. Please choose a smaller photo.", "image_too_large")
    try:
        image = Image.open(upload)
        image_format = image.format
        image.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, ValueError):
        raise error("This file is not a JPG or PNG photo.", "image_invalid")
    if image_format not in ALLOWED_FORMATS:
        raise error("Only JPG and PNG photos are accepted.", "image_wrong_type")

    image = ImageOps.exif_transpose(image)
    if min(image.size) < MIN_SIDE:
        raise error("This photo is too small. Please take a closer photo of the leaf.", "image_too_small")
    if image.mode != "RGB":
        # PNG with transparency gets a white background.
        background = Image.new("RGB", image.size, (255, 255, 255))
        rgba = image.convert("RGBA")
        background.paste(rgba, mask=rgba.split()[-1])
        image = background
    image.thumbnail((MAX_SIDE, MAX_SIDE))

    output = BytesIO()
    image.save(output, format="JPEG", quality=92, optimize=True)
    return ContentFile(output.getvalue(), name="leaf.jpg"), image.size

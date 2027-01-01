"""Frame-quality checks: brightness (low light) and blur.

Brightness is the mean grayscale pixel value (0-255).
Blur uses the variance of horizontal/vertical image gradients:
sharp images have strong edges and therefore high variance;
blurred images have weak edges and low variance.
Thresholds are starting points — calibrate them against your own
test frames and be ready to explain that in an interview.
"""

import numpy as np
from PIL import Image

LOW_LIGHT_THRESHOLD = 60.0   # mean brightness below this = low light
BLUR_THRESHOLD = 100.0       # gradient variance below this = blurry


def analyse_image(image: Image.Image) -> dict:
    grey = np.asarray(image.convert("L"), dtype=np.float64)
    brightness = float(grey.mean())
    grad_x = np.diff(grey, axis=1)
    grad_y = np.diff(grey, axis=0)
    blur_score = float(grad_x.var() + grad_y.var())
    return {
        "brightness": round(brightness, 2),
        "blur_score": round(blur_score, 2),
        "low_light": brightness < LOW_LIGHT_THRESHOLD,
        "blurry": blur_score < BLUR_THRESHOLD,
        "usable": brightness >= LOW_LIGHT_THRESHOLD and blur_score >= BLUR_THRESHOLD,
    }

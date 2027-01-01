import numpy as np
from PIL import Image

from app.analysis import analyse_image


def test_dark_flat_image_is_low_light_and_blurry():
    image = Image.fromarray(np.full((64, 64), 10, dtype=np.uint8))
    result = analyse_image(image)
    assert result["low_light"] is True
    assert result["blurry"] is True
    assert result["usable"] is False


def test_bright_checkerboard_is_usable():
    board = ((np.indices((64, 64)).sum(axis=0) % 2) * 255).astype(np.uint8)
    result = analyse_image(Image.fromarray(board))
    assert result["low_light"] is False
    assert result["blurry"] is False
    assert result["usable"] is True

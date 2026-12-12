"""The Game Crafter prep must never stretch or crop a 2:3 face."""
from PIL import Image

from hypertext.tgc.processor import (
    CUT_HEIGHT,
    CUT_WIDTH,
    PRINT_HEIGHT,
    PRINT_WIDTH,
    frame_fit,
    prepare_for_print,
)


def _face(color=(120, 60, 200)):
    image = Image.new("RGB", (1024, 1536), (40, 34, 70))
    # Outermost printed content on the Babel faces, measured in source pixels.
    image.paste(color, (44, 16, 1024 - 44, 1536 - 16))
    return image


def test_frame_fit_is_exact_tgc_size_and_preserves_aspect():
    out = frame_fit(_face())
    assert out.size == (PRINT_WIDTH, PRINT_HEIGHT) == (825, 1125)
    # Threshold the printed region to ignore the Lanczos fringe.
    x0, y0, x1, y1 = out.getchannel("B").point(lambda v: 255 if v > 135 else 0).getbbox()
    assert abs((x1 - x0) - (y1 - y0) * 936 / 1504) <= 1
    assert abs(x0 + x1 - PRINT_WIDTH) <= 1
    assert abs(y0 + y1 - PRINT_HEIGHT) <= 1
    # The September print correction uses 1/16 inch of trim tolerance.
    # Check both ends so excessive double borders also fail.
    left, top = (PRINT_WIDTH-CUT_WIDTH)/2, (PRINT_HEIGHT-CUT_HEIGHT)/2
    assert min(x0-left, PRINT_WIDTH-left-x1) >= 18.5
    for margin in (y0-top, PRINT_HEIGHT-top-y1):
        assert 18.5 <= margin <= 20


def test_frame_fit_mats_in_border_navy():
    out = frame_fit(_face())
    px = out.load()
    for x in (5, PRINT_WIDTH // 2, PRINT_WIDTH - 6):
        for y in (5, PRINT_HEIGHT // 2, PRINT_HEIGHT - 6):
            if x == PRINT_WIDTH // 2 and y == PRINT_HEIGHT // 2:
                assert px[x, y] == (120, 60, 200)
            else:
                assert px[x, y] == (40, 34, 70)


def test_prepare_for_print_defaults_to_frame_fit_without_black_border():
    out = prepare_for_print(_face())
    assert out.size == (PRINT_WIDTH, PRINT_HEIGHT)
    assert out.load()[5, 5] == (40, 34, 70)

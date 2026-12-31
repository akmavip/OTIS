"""Fresh RAW previews must match the previous upright Lanczos pipeline."""
from io import BytesIO
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image, ImageOps

from otis_culling.analysis import load_rgb


@pytest.mark.parametrize("orientation", range(1, 9))
@pytest.mark.parametrize("width,height", [
    (438, 292), (288, 192), (439, 293), (400, 268), (600, 400),
    (598, 398), (292, 438), (400, 14), (20, 20),
])
def test_embedded_preview_exact_pixels(tmp_path, monkeypatch, orientation, width, height):
    import rawpy
    from contextlib import nullcontext
    rgb = np.random.default_rng(73).integers(0, 256, (height, width, 3), dtype=np.uint8)
    exif = Image.Exif()
    exif[274] = orientation
    data = BytesIO()
    Image.fromarray(rgb).save(data, format="JPEG", exif=exif)
    thumb = SimpleNamespace(format=rawpy.ThumbFormat.JPEG, data=data.getvalue())
    monkeypatch.setattr(rawpy, "imread", lambda path: nullcontext(
        SimpleNamespace(extract_thumb=lambda: thumb)))
    with Image.open(BytesIO(thumb.data)) as embedded:
        expected = ImageOps.exif_transpose(embedded)
        expected.thumbnail((100, 100), Image.Resampling.LANCZOS)
    actual = load_rgb(tmp_path / "source.ARW", 100)
    assert actual.flags.c_contiguous
    np.testing.assert_array_equal(actual, np.asarray(expected))


def test_reduce_only_for_exact_two_by_two():
    from otis_culling.analysis import _reduce_before_orientation
    for size in [(7008, 4672), (4672, 7008)]:
        assert _reduce_before_orientation(size, 1600)
    for size in [(4608, 3072), (7007, 4672), (7008, 4671), (9600, 6400), (6400, 4001)]:
        assert not _reduce_before_orientation(size, 1600)
    assert not _reduce_before_orientation((7008, 4672), 0)


def test_upright_rgb_preview_does_not_copy_the_full_frame(tmp_path, monkeypatch):
    from contextlib import nullcontext
    import rawpy

    data = BytesIO()
    Image.new("RGB", (288, 192), "red").save(data, format="JPEG")
    thumb = SimpleNamespace(format=rawpy.ThumbFormat.JPEG, data=data.getvalue())
    monkeypatch.setattr(rawpy, "imread", lambda path: nullcontext(
        SimpleNamespace(extract_thumb=lambda: thumb)))
    copies = []
    original = Image.Image.copy
    def track(image):
        copies.append(image.size)
        return original(image)
    monkeypatch.setattr(Image.Image, "copy", track)
    assert load_rgb(tmp_path / "a.arw", 100).shape == (67, 100, 3)
    assert (288, 192) not in copies

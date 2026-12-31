"""Photographs are cleaned, turned the right way up and made smaller."""

from io import BytesIO

import pytest
from PIL import Image

from app.core import photos
from app.core.photos import PhotoError, process_photo


def picture(width: int = 2000, height: int = 1500, kind: str = "JPEG", **options: object) -> bytes:
    image = Image.new("RGB", (width, height), "green")
    image.paste("red", (0, 0, width // 2, height // 2))  # top left
    output = BytesIO()
    image.save(output, kind, **options)
    return output.getvalue()


def opened(data: bytes) -> Image.Image:
    return Image.open(BytesIO(data))


@pytest.mark.parametrize("kind", ["JPEG", "PNG", "WEBP"])
def test_three_sizes(kind: str) -> None:
    photo = process_photo(picture(kind=kind))
    assert (photo.width, photo.height) == (1600, 1200)
    assert {width: opened(data).size for width, data in photo.sizes.items()} == {
        1600: (1600, 1200),
        800: (800, 600),
        400: (400, 300),
    }
    assert {opened(data).format for data in photo.sizes.values()} == {"WEBP"}


def test_a_picture_is_never_made_larger() -> None:
    photo = process_photo(picture(1300, 900))
    assert (photo.width, photo.height) == (1300, 900) == opened(photo.sizes[1600]).size


def test_the_gps_position_is_removed_and_sideways_pictures_are_turned() -> None:
    exif = Image.Exif()
    exif[0x0112] = 6  # turn a quarter to the right
    exif.get_ifd(0x8825)[1] = "N"
    exif.get_ifd(0x8825)[2] = (0.0, 23.0, 49.2)
    data = picture(exif=exif)
    assert dict(opened(data).getexif().get_ifd(0x8825))

    photo = process_photo(data)
    assert photo.height > photo.width
    result = opened(photo.sizes[1600]).convert("RGB")
    assert not dict(opened(photo.sizes[1600]).getexif())
    red, green, _ = result.getpixel((result.width - 20, 20))  # type: ignore[misc]
    assert red > green  # the red corner has moved to the top right


@pytest.mark.parametrize(
    "data",
    [
        b"",
        b"MZ\x90\x00 a program",
        b"<svg xmlns='http://www.w3.org/2000/svg'/>",
        b"\xff\xd8\xff broken",
        picture()[:9000],
    ],
)
def test_other_files_are_refused(data: bytes) -> None:
    with pytest.raises(PhotoError, match="we can read"):
        process_photo(data)


def test_small_and_enormous_pictures_are_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(PhotoError, match="at least 1200 pixels"):
        process_photo(picture(1199, 2000))
    monkeypatch.setattr(photos, "MAX_PIXELS", 1_000_000)
    with pytest.raises(PhotoError, match="too large"):
        process_photo(picture())

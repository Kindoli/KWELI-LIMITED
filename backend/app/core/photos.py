"""Turns an uploaded photograph into three clean sizes."""

from dataclasses import dataclass
from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError

WIDTHS = (1600, 800, 400)
MIN_WIDTH = 1200
MAX_PIXELS = 60_000_000  # a small file can hold an enormous picture that would use up all memory


class PhotoError(ValueError):
    """The message is shown to the person who uploaded the file."""


@dataclass(frozen=True)
class Photo:
    width: int
    height: int
    sizes: dict[int, bytes]  # WebP files by width


def process_photo(data: bytes) -> Photo:
    try:
        # The real type is read from the content. The file's name and stated type are never trusted.
        with Image.open(BytesIO(data), formats=("JPEG", "PNG", "WEBP")) as source:
            if source.width * source.height > MAX_PIXELS:
                raise PhotoError("This photograph is too large. Use one below 60 megapixels.")
            # Phones store some photographs sideways with a note to turn them. Turn them for real, because
            # the note is removed below.
            upright = ImageOps.exif_transpose(source)
            profile = upright.info.get("icc_profile") if upright.mode in ("RGB", "RGBA") else None
            picture = upright.convert("RGB")
    except PhotoError:
        raise
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise PhotoError("This is not a photograph we can read. Use JPEG, PNG or WebP.") from None

    if picture.width < MIN_WIDTH:
        raise PhotoError(f"This photograph is too small. It must be at least {MIN_WIDTH} pixels wide.")
    sizes: dict[int, bytes] = {}
    for width in WIDTHS:  # largest first, so each smaller one is made from the one before
        if picture.width > width:
            picture = picture.resize((width, max(1, round(picture.height * width / picture.width))))
        output = BytesIO()
        # A new file is written, so hidden details such as the GPS position are left behind
        picture.save(output, "WEBP", quality=80, icc_profile=profile)
        sizes[width] = output.getvalue()
        if width == WIDTHS[0]:
            full_size = picture.size
    return Photo(*full_size, sizes)

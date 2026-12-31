"""The pictures of the phone's app: its icons, and an iPhone's startup images (0736).

An iPhone shows a blank screen while an app of its home screen opens, unless the page
names an image of its screen's exact size. Each one is drawn when a phone asks for it,
from the splash meerkat the image already holds, at the size and on the background of
the page's own startup screen: nothing is added to the Docker image. A screen not listed
keeps the blank one.
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from functools import cache
from importlib import resources
from typing import Final

from PIL import Image

SPLASH_IMAGE: Final = "meerkat-splash.webp"
BACKGROUND: Final = "#f3f6fa"  # the splash's background, as the page's light theme
_IMAGES: Final = "media_hygiene.assets.images"
_MEERKAT_WIDTH: Final = 200  # in the page's pixels, as `.loading img` (home_parts.css)
_COLORS: Final = 256  # a palette: a third of the bytes, no visible difference


@dataclass(frozen=True, slots=True)
class Screen:
    """An iPhone's screen held upright, as its media queries name it."""

    width: int  # in the page's pixels
    height: int
    ratio: int  # the screen's own pixels in each

    @property
    def pixels(self) -> tuple[int, int]:
        """The size of the startup image iOS takes: any other one is ignored.

        Returns:
            The width and the height, in the screen's own pixels.
        """
        return self.width * self.ratio, self.height * self.ratio

    @property
    def path(self) -> str:
        """Where its startup image is served.

        Returns:
            E.g. `/app-startup-1179x2556.png`.
        """
        width, height = self.pixels
        return f"/app-startup-{width}x{height}.png"

    @property
    def media(self) -> str:
        """The query that this screen alone answers.

        Returns:
            Its width, height and pixel ratio, upright.
        """
        return (
            f"(device-width: {self.width}px) and (device-height: {self.height}px) and "
            f"(-webkit-device-pixel-ratio: {self.ratio}) and (orientation: portrait)"
        )


SCREENS: Final = (
    Screen(320, 568, 2),  # iPhone SE (1st)
    Screen(375, 667, 2),  # 6 to 8, SE (2nd, 3rd)
    Screen(414, 736, 3),  # 6 Plus to 8 Plus
    Screen(375, 812, 3),  # X, XS, 11 Pro, 12 mini, 13 mini
    Screen(414, 896, 2),  # XR, 11
    Screen(414, 896, 3),  # XS Max, 11 Pro Max
    Screen(390, 844, 3),  # 12 to 14, 12 Pro, 13 Pro, 16e
    Screen(428, 926, 3),  # 12 Pro Max, 13 Pro Max, 14 Plus
    Screen(393, 852, 3),  # 14 Pro, 15, 15 Pro, 16
    Screen(430, 932, 3),  # 14 Pro Max, 15 Plus, 15 Pro Max, 16 Plus
    Screen(402, 874, 3),  # 16 Pro, 17, 17 Pro
    Screen(440, 956, 3),  # 16 Pro Max, 17 Pro Max
    Screen(420, 912, 3),  # Air
)
STARTUP_IMAGES: Final = {screen.path: screen for screen in SCREENS}


@cache
def packaged_image(name: str) -> bytes:
    """A picture of the package's assets.

    Args:
        name: Its file name.

    Returns:
        Its bytes.
    """
    return resources.files(_IMAGES).joinpath(name).read_bytes()


def _meerkat(side: int) -> Image.Image:
    """The splash meerkat, square.

    Args:
        side: Its side, in pixels.

    Returns:
        The picture, on a transparent ground.
    """
    with Image.open(io.BytesIO(packaged_image(SPLASH_IMAGE))) as picture:
        return picture.convert("RGBA").resize((side, side), Image.Resampling.LANCZOS)


def _png(picture: Image.Image) -> bytes:
    """Write a picture as PNG.

    Args:
        picture: The picture.

    Returns:
        The PNG.
    """
    buffer = io.BytesIO()
    picture.save(buffer, "PNG", optimize=True)
    return buffer.getvalue()


@cache
def icon(size: int) -> bytes:
    """The app's icon: the splash meerkat, square, as PNG.

    Args:
        size: Its side, in pixels.

    Returns:
        The PNG.
    """
    return _png(_meerkat(size))


@cache
def startup_image(screen: Screen) -> bytes:
    """What an iPhone shows while the app opens: the meerkat, as on the page's splash.

    Args:
        screen: The iPhone's screen.

    Returns:
        The PNG, of the screen's exact size; drawn once, then from memory.
    """
    width, height = screen.pixels
    meerkat = _meerkat(_MEERKAT_WIDTH * screen.ratio)
    picture = Image.new("RGB", (width, height), BACKGROUND)
    corner = (width - meerkat.width) // 2, (height - meerkat.height) // 2
    picture.paste(meerkat, corner, meerkat)
    return _png(picture.quantize(_COLORS))

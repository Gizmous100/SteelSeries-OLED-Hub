import logging
import os
from time import time

from PIL import Image, ImageDraw, ImageFont

from src.image_utils import fetch_content_path

logger = logging.getLogger("OLED Customizer.BatteryOverlay")


class LowBatteryWatcher:
    """Decides when to warn about a low headset battery.

    Each threshold warns once when the battery drops to it; warnings are re-armed
    only when the headset charges or climbs back to ``rearm_at``, so a level that
    hovers around a threshold never repeats the warning.
    """

    def __init__(self, thresholds=(15, 5), rearm_at=20):
        self.thresholds = tuple(sorted(thresholds, reverse=True))
        self.rearm_at = rearm_at
        self._warned = set()

    def update(self, pct, charging=False):
        """Return the threshold to warn about now, or None."""
        if pct is None:
            return None  # headset off: keep the state, it may come back at the same level
        if charging or pct >= self.rearm_at:
            self._warned.clear()
            return None
        due = [t for t in self.thresholds if pct <= t and t not in self._warned]
        if not due:
            return None
        self._warned.update(due)  # dropping past several thresholds warns once
        return min(due)


class BatteryOverlay:
    """128x40 OLED notice for a low headset battery."""

    def __init__(self, config, timeout: float = 4.0):
        self.config = config
        self.timeout = float(timeout)
        self._shown_at = 0.0
        self._pct = 0
        self._critical = False

        font_dir = fetch_content_path("fonts")
        try:
            self._font_badge = ImageFont.truetype(os.path.join(font_dir, "MunroSmall.ttf"), 10)
            self._font_tiny = ImageFont.truetype(os.path.join(font_dir, "MunroSmall.ttf"), 9)
            self._font_status = ImageFont.truetype(os.path.join(font_dir, "VerdanaBold.ttf"), 12)
        except Exception as e:
            logger.warning("Failed to load fonts for BatteryOverlay: %s", e)
            self._font_badge = ImageFont.load_default()
            self._font_tiny = ImageFont.load_default()
            self._font_status = ImageFont.load_default()

    def trigger(self, pct: int, critical: bool = False):
        self._pct = int(pct)
        self._critical = bool(critical)
        self._shown_at = time()
        logger.info("Headset battery %s: %d%% (OLED warning for %.1fs)",
                    "critical" if critical else "low", self._pct, self.timeout)

    def should_display(self) -> bool:
        return self._shown_at > 0.0 and (time() - self._shown_at) < self.timeout

    def get_image(self) -> Image.Image:
        w, h = self.config.width, self.config.height
        on, off = self.config.primary, self.config.secondary
        image = Image.new("1", (w, h), color=off)
        draw = ImageDraw.Draw(image)

        header = "HEADSET BATTERY"
        try:
            bbox = self._font_badge.getbbox(header)
            bw = (bbox[2] - bbox[0]) + 10
        except Exception:
            bw = len(header) * 6 + 10
        bx0 = (w - bw) // 2
        draw.rectangle((bx0, 2, bx0 + bw, 12), fill=on)
        draw.text((w // 2, 7), header, font=self._font_badge, fill=off, anchor="mm")
        draw.line((12, 14, w - 12, 14), fill=on)

        status = f"{'CRITICAL' if self._critical else 'LOW'}  {self._pct}%"
        draw.text((w // 2, 23), status, font=self._font_status, fill=on, anchor="mm")
        draw.text((w // 2, 34), "Plug in the headset to charge", font=self._font_tiny, fill=on, anchor="mm")
        return image

"""Sidebar preferences in logical pixels. Zero on disk means automatic."""


class SidebarWidth:
    MINIMUM = 180

    def __init__(self, saved=None):
        # QSettings can read an INI integer back as a string.
        try:
            value = int(saved) if isinstance(saved, (int, str)) else 0
        except ValueError:
            value = 0
        self.preferred = value if value >= self.MINIMUM else 0

    @classmethod
    def _limit(cls, requested, window_width):
        return max(cls.MINIMUM, min(requested, window_width * 2 // 5))

    def drag(self, requested, window_width):
        self.preferred = self._limit(requested, window_width)

    def reset(self):
        self.preferred = 0

    def resolve(self, window_width):
        # Window resizes must never overwrite the user's last drag.
        if self.preferred:
            return self._limit(self.preferred, window_width)
        if window_width < 940:
            return 164
        if window_width < 1180:
            return 206
        return 222 if window_width < 1390 else 242

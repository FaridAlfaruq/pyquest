"""Pure-Python educational UI and Canvas coordinate primitives for PyQuest Level 3."""

from __future__ import annotations


class Widget:
    """Base rectangular UI widget with position, size, and hit-testing."""

    def __init__(self, x: int = 0, y: int = 0, width: int = 80, height: int = 30) -> None:
        self.x = int(x)
        self.y = int(y)
        self.width = int(width)
        self.height = int(height)

    def move(self, dx: int, dy: int) -> tuple[int, int]:
        """Shift widget position by (dx, dy) and return updated coordinates."""
        self.x += int(dx)
        self.y += int(dy)
        return (self.x, self.y)

    def contains(self, mx: int, my: int) -> bool:
        """Return True when point (mx, my) lies inside the widget bounds."""
        return self.x <= mx <= self.x + self.width and self.y <= my <= self.y + self.height


class Label(Widget):
    """Text display widget inheriting position and bounds from Widget."""

    def __init__(self, text: str = "", x: int = 0, y: int = 0, width: int = 120, height: int = 28) -> None:
        super().__init__(x=x, y=y, width=width, height=height)
        self.text = str(text)

    def set_text(self, new_text: str) -> None:
        """Update the label display text."""
        self.text = str(new_text)


class Rect(Widget):
    """Canvas rectangle primitive with stage boundary clamping."""

    def clamp(self, max_w: int = 480, max_h: int = 270) -> tuple[int, int]:
        """Keep the rectangle fully inside [0..max_w] x [0..max_h]."""
        self.x = max(0, min(self.x, int(max_w) - self.width))
        self.y = max(0, min(self.y, int(max_h) - self.height))
        return (self.x, self.y)

"""Koordinaten: Sprite-Grundriss (Pixel) <-> Blender (Meter).

Sprite-Grundriss (Referenzbild, Front rechts): x = 0 Heck .. L Front, y = 0 linke
Fahrzeugseite .. W rechte Seite (Pixelkanten). Blender: Front −Y, links +X, oben +Z.
"""
from dataclasses import dataclass

S = 0.075  # Meter pro Sprite-Pixel


@dataclass
class Frame:
    L: float  # Länge in px
    W: float  # Breite in px
    s: float = S

    def Y(self, x):
        return -(x - self.L / 2.0) * self.s

    def X(self, y):
        return (self.W / 2.0 - y) * self.s

    def x_of(self, Y):
        return self.L / 2.0 - Y / self.s

    def y_of(self, X):
        return self.W / 2.0 - X / self.s

    def mirror_y(self, y0, y1):
        return self.W - y1, self.W - y0

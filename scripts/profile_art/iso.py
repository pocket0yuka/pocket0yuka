"""立体の街を描くための土台。座標の計算、色、箱や面の部品。

街の中の位置は (x, y, z) で表す。x は週の進む向き、y は手前へ向かう向き、z は高さ。
"""

import math

_ANGLE = math.radians(18)
COS, SIN = math.cos(_ANGLE), math.sin(_ANGLE)
TILT, ZOOM = 0.5, 1.05
ORIGIN_X, ORIGIN_Y = 545, 54
DARK = "#070a18"
_GRADIENT = ["#22d3ee", "#60a5fa", "#a78bfa", "#d08cf0", "#f472b6"]


def project(x, y, z=0):
    """街の中の位置を、絵の上の位置に直す。"""
    return (
        ORIGIN_X + (x * COS - y * SIN) * ZOOM,
        ORIGIN_Y + ((x * SIN + y * COS) * TILT - z) * ZOOM,
    )


def delta(dx, dy):
    ax, ay = project(dx, dy)
    bx, by = project(0, 0)
    return ax - bx, ay - by


def num(value):
    return f"{value:.1f}".rstrip("0").rstrip(".")


def outline(points):
    return "M" + "L".join(f"{num(x)} {num(y)}" for x, y in points) + "z"


def segment(a, b):
    (x1, y1), (x2, y2) = project(*a), project(*b)
    return f"M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}"


def face(corners, fill, extra=""):
    return f'<path d="{outline([project(*c) for c in corners])}" fill="{fill}"{extra}/>'


def ground(x0, y0, x1, y1, fill, z=0):
    return face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], fill)


def box(x0, y0, x1, y1, z0, z1, top, front, side):
    return (
        face([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], front)
        + face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side)
        + ground(x0, y0, x1, y1, top, z1)
    )


def mix(a, b, t):
    """色 a と色 b を、t の割合で混ぜる。"""
    return "#" + "".join(
        f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}" for i in (1, 3, 5)
    )


def season_color(t):
    """0 が1年前の水色、1 が今週のピンク。"""
    t = min(0.9999, max(0, t)) * (len(_GRADIENT) - 1)
    return mix(_GRADIENT[int(t)], _GRADIENT[int(t) + 1], t % 1)

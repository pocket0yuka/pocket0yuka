"""合計が500増えるごとに1つ建つ名所の絵。"""

import math
import re

from .iso import box, face, mix, num, project, segment


def at(x, y, drawing):
    a, b = project(x, y)
    return f'<g transform="translate({num(a)} {num(b)})">{drawing}</g>'


def fountain(x, y):
    g = ""
    t = lambda d: at(x, y, d)
    g += t(
        '<ellipse rx="25" ry="10" fill="#8fa0cf"/><ellipse cy="-1.6" rx="22" ry="8.2" fill="#2b7fd0"/><path d="M0 -2v-10" stroke="#c9d4f5" stroke-width="3"/><ellipse cy="-12" rx="8" ry="3" fill="#a9b8e6"/><g class="ft"><path d="M0 -13V-26M0 -24Q-9 -26 -13 -6M0 -24Q9 -26 13 -6M0 -22Q-5 -22 -6 -10M0 -22Q5 -22 6 -10" fill="none" stroke="#bfe9ff" stroke-width="1.5" stroke-linecap="round"/></g>'
    )
    return g


def cafe(x, y):
    g = ""
    g += (
        box(x - 20, y - 12, x + 20, y + 10, 0, 19, "#c77b4a", "#8a4f31", "#5f3626")
        + face(
            [(x - 17, y + 10, 3), (x + 4, y + 10, 3), (x + 4, y + 10, 11), (x - 17, y + 10, 11)], "#ffe39a"
        )
        + face(
            [(x + 8, y + 10, 0), (x + 15, y + 10, 0), (x + 15, y + 10, 11), (x + 8, y + 10, 11)], "#ffcf6b"
        )
    )
    for k in range(6):
        g += face(
            [
                (x - 20 + k * 6.66, y + 10, 17),
                (x - 20 + (k + 1) * 6.66, y + 10, 17),
                (x - 20 + (k + 1) * 6.66, y + 17, 12),
                (x - 20 + k * 6.66, y + 17, 12),
            ],
            ["#ff6b6b", "#fff"][k % 2],
        )
    sx, sy = project(x, y, 19)
    g += f'<g transform="translate({num(sx)} {num(sy)})"><path d="M-5 -10h9v5a4 4 0 0 1 -4 4h-1a4 4 0 0 1 -4 -4zM4 -9h2.4v3.6H4" fill="#fff" stroke="#fff" stroke-width=".6"/><path class="st" d="M-2 -12q-2 -3 0 -5M1.6 -12q-2 -3 0 -5" stroke="#fff" fill="none" stroke-width="1"/></g>'
    return g


def clock_tower(x, y):
    g = ""
    g += box(x - 8, y - 8, x + 8, y + 8, 0, 48, "#d9b778", "#8b6f49", "#5f4b36")
    c0, c1 = (project(x, y + 8, 38), project(x, y, 48))
    g += f'<circle cx="{num(c0[0])}" cy="{num(c0[1])}" r="6.2" fill="#fff6d6"/><g transform="translate({num(c0[0])} {num(c0[1])})" stroke="#1b1f36" stroke-linecap="round"><path class="h1" d="M0 0V-4.4" stroke-width="1"/><path class="h2" d="M0 0V-3" stroke-width="1.4"/></g><path d="M{num(c1[0] - 10.5)} {num(c1[1] + 0.6)}L{num(c1[0])} {num(c1[1] - 17)}L{num(c1[0] + 10.5)} {num(c1[1] + 0.6)}L{num(c1[0] - 2)} {num(c1[1] + 5.6)}z" fill="#3fb6a8"/>'
    return g


def ferris_wheel(x, y):
    g = ""
    t = lambda d: at(x, y, d)
    r_ = 27
    cb = "".join(
        f"""<g transform="rotate({k * 45}) translate(0 -{r_})"><g class="un"><path d="M-3.4 1h6.8v3.6a2 2 0 0 1 -2 2h-2.8a2 2 0 0 1 -2 -2z" fill="{['#f87171', '#fbbf24', '#4ade80', '#38bdf8'][k % 4]}" transform="rotate({-k * 45})"/></g></g>"""
        for k in range(8)
    )
    g += t(
        f'<path d="M-13 2L0 -33L13 2" fill="none" stroke="#c9d4f5" stroke-width="2.2"/><g transform="translate(0 -35)"><g class="fw"><circle r="{r_}" fill="none" stroke="#f0abfc" stroke-width="1.6"/><circle r="{r_ - 5}" fill="none" stroke="#a78bfa" stroke-width=".8"/><path d="'
        + "".join(
            f"M0 0L{r_ * math.sin(k * math.pi / 4):.1f} {-r_ * math.cos(k * math.pi / 4):.1f}"
            for k in range(8)
        )
        + f'" stroke="#d8c8ff" stroke-width=".8"/>{cb}</g><circle r="3" fill="#fff"/></g>'
    )
    return g


def merry_go_round(x, y):
    g = ""
    t = lambda d: at(x, y, d)
    ho = "".join(
        (
            f'<g class="hr" style="animation-delay:-{k * 0.45}s"><path d="M{u} -23V-3" stroke="#ffd66b" stroke-width="1"/><path d="M{u - 4} -9h6l2 -4 2.4 1.4 -1.6 1.4 -.6 4.4h-7.6z" fill="{c}"/><path d="M{u - 3} -6v3M{u + 2} -6v3" stroke="{c}" stroke-width="1.2"/></g>'
            for k, (u, c) in enumerate(((-16, "#fff"), (-5, "#ffc2d4"), (6, "#fff"), (16, "#c7e3ff")))
        )
    )
    g += t(
        '<ellipse rx="26" ry="10" fill="#e889b5"/><ellipse cy="-2.6" rx="26" ry="10" fill="#fbd3e4"/><path d="M0 -25V-3" stroke="#ffd66b" stroke-width="5"/>'
        + ho
        + '<path d="M-27 -22Q0 -28 27 -22L0 -41z" fill="#ff6fa5"/><path d="M-27 -22Q-20 -24 -14 -24.4L0 -41zM-5 -25h10L0 -41zM27 -22Q20 -24 14 -24.4L0 -41z" fill="#fff"/><path d="M-27 -22Q0 -14 27 -22Q0 -28 -27 -22" fill="#c94f84"/><circle cy="-42" r="2.2" fill="#ffd66b"/>'
    )
    return g


def construction(x, y, progress):
    g = ""
    h = 34 * progress
    C = [(x - 14, y - 11), (x + 14, y - 11), (x + 14, y + 11), (x - 14, y + 11)]
    g += box(x - 14, y - 11, x + 14, y + 11, 0, h, "#6a5a3a", "#54492f", "#3d3524")
    d = "".join((segment((u, v, 0), (u, v, 34)) for u, v in C)) + "".join(
        segment((*C[k], 34), (*C[(k + 1) % 4], 34)) for k in range(4)
    )
    g += f'<path d="{d}" stroke="#ffc857" stroke-width="1.2" stroke-dasharray="3 3" fill="none"/>'
    c = project(x + 24, y - 4)
    g += f'<g transform="translate({num(c[0])} {num(c[1])})" stroke="#ffb020" fill="none"><path d="M-2 0V-54M2 0V-54M-2 -6l4 -6 -4 -6 4 -6 -4 -6 4 -6 -4 -6 4 -6" stroke-width="1"/><g class="cr"><path d="M12 -54H-42M0 -62L-42 -54M0 -62L12 -54M0 -54V-62" stroke-width="1.3"/><path d="M-34 -54V-36" stroke="#cbd5f5" stroke-width=".7"/><rect x="-38" y="-36" width="8" height="4" fill="#cbd5f5" stroke="none"/></g></g>'
    return g


def castle(x, y):
    wall, front, side = "#e8e4f5", "#b3abd6", "#857cab"
    g = ""
    for dx, dy, size, height in (
        (-14, -9, 5, 30),
        (14, -9, 5, 30),
        (0, -3, 8, 38),
        (-16, 8, 5, 22),
        (16, 8, 5, 22),
    ):
        cx, cy = x + dx, y + dy
        g += box(cx - size, cy - size, cx + size, cy + size, 0, height, wall, front, side)
        peak = height + size * 2.6
        roof = [(cx - size - 1, cy + size + 1, height), (cx + size + 1, cy + size + 1, height)]
        g += face([*roof, (cx, cy, peak)], "#5b7cfa")
        g += face([roof[1], (cx + size + 1, cy - size - 1, height), (cx, cy, peak)], "#3f56c4")
        a, b = project(cx, cy, peak)
        g += f'<path d="M{num(a)} {num(b)}v-7l6 2.2 -6 2.2" fill="#ff6b9d" stroke="#ff6b9d" stroke-width=".7"/>'
        g += face(
            [
                (cx - 1.5, cy + size, height - 10),
                (cx + 1.5, cy + size, height - 10),
                (cx + 1.5, cy + size, height - 5),
                (cx - 1.5, cy + size, height - 5),
            ],
            "#ffe39a",
        )
    g += box(x - 13, y + 5, x + 13, y + 11, 0, 14, wall, front, side)
    g += face(
        [(x - 4, y + 11, 0), (x + 4, y + 11, 0), (x + 4, y + 11, 7), (x, y + 11, 10), (x - 4, y + 11, 7)],
        "#5a3b2e",
    )
    return g


def radio_tower(x, y):
    return at(
        x,
        y,
        '<path d="M-17 4L-3 -52H3L17 4H10Q0 -18 -10 4z" fill="#ff5a4d"/><path d="M-12.4 -14H12.4L10.6 -21H-10.6zM-7.8 -33H7.8L6.4 -39H-6.4z" fill="#fff"/><path d="M0 -52V-70" stroke="#fff" stroke-width="2"/><rect x="-11" y="-28" width="22" height="6" rx="1.5" fill="#ffe9a8"/><circle class="tw" cy="-70" r="2.4" fill="#ff5468"/>',
    )


def rocket(x, y):
    return at(
        x,
        y,
        '<ellipse rx="24" ry="9" fill="#56608a"/><path d="M15 0V-46M21 0V-46M15 -4l6 -7 -6 -7 6 -7 -6 -7 6 -7" stroke="#ffb020" stroke-width="1.2" fill="none"/><path d="M-8 -12L-15 0H-7zM8 -12L15 0H7z" fill="#ff5a6e"/><path d="M-8 -3V-36Q-8 -52 0 -62Q8 -52 8 -36V-3z" fill="#f4f6ff"/><path d="M-7 -44Q-5 -55 0 -62Q5 -55 7 -44z" fill="#ff5a6e"/><circle cy="-34" r="4" fill="#38bdf8" stroke="#9aa9d6" stroke-width="1.4"/><path d="M-8 -12H8" stroke="#ff5a6e" stroke-width="3"/><g class="st"><circle cx="-10" cy="1" r="4" fill="#fff" opacity=".6"/><circle cx="9" cy="2" r="5" fill="#fff" opacity=".5"/></g>',
    )


STEP = 500
LANDMARKS = [fountain, cafe, clock_tower, ferris_wheel, merry_go_round, castle, radio_tower, rocket]


def gild(drawing):
    """絵の色を、明るさを保ったまま金色に置きかえる。"""

    def gold(match):
        digits = match[1]
        if len(digits) == 3:
            digits = "".join(c * 2 for c in digits)
        r, g, b = (int(digits[i : i + 2], 16) for i in (0, 2, 4))
        light = (0.3 * r + 0.59 * g + 0.11 * b) / 255
        return (
            '"'
            + (
                mix("#5a3a08", "#ffb81f", light / 0.6)
                if light < 0.6
                else mix("#ffb81f", "#fff3b0", (light - 0.6) / 0.4)
            )
            + '"'
        )

    return re.sub(r'"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})"', gold, drawing)


def progress(total):
    """(建った数, 金色の数, 次の1つまでの残り) を返す。全部が金色なら残りは None。"""
    steps = total // STEP
    built, gold = min(len(LANDMARKS), steps), min(len(LANDMARKS), max(0, steps - len(LANDMARKS)))
    return built, gold, None if gold == len(LANDMARKS) else STEP - total % STEP

"""街を行き来する車、人、動物などの絵。"""

from .iso import COS, DARK, SIN, TILT, ZOOM, box, face, mix, num, project

CAR_COLORS = ["#f8fafc", "#fbbf24", "#f87171", "#38bdf8", "#a3e635", "#f0abfc", "#e2e8f0", "#fb923c"]


def car(x, y, d, c, bus=False):
    l, w, h = (33, 11, 12) if bus else (20, 10, 5)
    s = ""
    ax = d[0] != 0
    L, Wd = (l / 2, w / 2) if ax else (w / 2, l / 2)
    sg = d[0] + d[1]
    if ax:
        b = [(x + sg * L, y - 3), (x + sg * (L + 20), y - 7), (x + sg * (L + 20), y + 7), (x + sg * L, y + 3)]
    else:
        b = [
            (x - 3, y + sg * Wd),
            (x - 7, y + sg * (Wd + 20)),
            (x + 7, y + sg * (Wd + 20)),
            (x + 3, y + sg * Wd),
        ]
    s += face(b, "#fff3c4", ' opacity=".17" class="nl"')
    s += box(x - L, y - Wd, x + L, y + Wd, 1.5, 1.5 + h, c, mix(c, DARK, 0.28), mix(c, DARK, 0.45))
    if bus:
        s += (
            face(
                [
                    (x - L + 2, y + Wd, 7),
                    (x + L - 2, y + Wd, 7),
                    (x + L - 2, y + Wd, 11.5),
                    (x - L + 2, y + Wd, 11.5),
                ],
                "#fff1b8",
            )
            if ax
            else ""
        )
    else:
        m = 0.55
        s += box(
            x - L * m,
            y - Wd * (0.8 if ax else m),
            x + L * m,
            y + Wd * (0.8 if ax else m),
            6.5,
            10.5,
            mix(c, "#ffffff", 0.25),
            "#1e2a4a",
            "#16203c",
        )
    lam = "#fff7cf" if sg > 0 else "#ff4d5e"
    for e in (-1, 1):
        a, b2 = project(x + L, y + e * Wd * 0.6, 4) if ax else project(x + e * L * 0.6, y + Wd, 4)
        s += f'<circle cx="{num(a)}" cy="{num(b2)}" r="1.3" fill="{lam}"/>'
    return s


PEOPLE_COLORS = ["#fde68a", "#fca5a5", "#93c5fd", "#86efac", "#f5d0fe", "#ffffff", "#fdba74"]


def person(x, y, i):
    a, b = project(x, y)
    c = PEOPLE_COLORS[i % 7]
    return f'<ellipse cx="{num(a)}" cy="{num(b)}" rx="3" ry="1.3" fill="#000" opacity=".4"/><g class="bb" style="animation-delay:-{i % 5 * 0.13:.2f}s"><path d="M{num(a)} {num(b - 7.5)}v3.4" stroke="{c}" stroke-width="3.8" stroke-linecap="round"/><path d="M{num(a - 1)} {num(b - 3)}v2.6M{num(a + 1)} {num(b - 3)}v2.6" stroke="#a5b0cc" stroke-width="1.3"/><circle cx="{num(a)}" cy="{num(b - 11.2)}" r="2" fill="#ffd9b8"/></g>'


def lamp(x, y):
    a, b = project(x, y)
    return f'<path d="M{num(a)} {num(b)}v-17" stroke="#7d88ad" stroke-width="1.1"/><circle cx="{num(a)}" cy="{num(b - 17)}" r="8" class="nl" fill="url(#lg)"/><circle cx="{num(a)}" cy="{num(b - 17)}" r="1.7" fill="#fff0bd"/>'


def sprite(x, y, dr, body, k=1):
    a, b = project(x, y)
    return f'<g transform="matrix({COS * ZOOM * dr * k:.3f} {SIN * TILT * ZOOM * dr * k:.3f} 0 {ZOOM * k:.3f} {num(a)} {num(b)})">{body}</g>'


def leg(x, y, l, c, cls, w=1.7):
    return f'<g transform="translate({x} {y})"><path class="{cls}" d="M0 0v{l}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/></g>'


def shadow(w):
    return f'<ellipse rx="{w}" ry="1.4" fill="#000" opacity=".4"/>'


def dog(x, y, dr, i):
    c = ["#d99a5b", "#f4f1ea", "#8d6748"][i % 3]
    b = shadow(5) + "".join(
        (leg(u, -3.2, 3, c, k, 1.3) for u, k in ((-2.8, "la"), (-2, "lb"), (2, "lb"), (2.8, "la")))
    )
    b += f'<path d="M-3 -4.4H2.6" stroke="{c}" stroke-width="3.4" stroke-linecap="round"/><g transform="translate(-4.2 -5.4)"><path class="tl" d="M0 0l-1.6 -2.6" stroke="{c}" stroke-width="1.4" stroke-linecap="round"/></g><circle cx="4.4" cy="-7" r="2.1" fill="{c}"/><path d="M5.6 -6.6h1.4" stroke="{c}" stroke-width="1.7" stroke-linecap="round"/><path d="M3.3 -8.6l-.3 -1.6M4.8 -8.9l.2 -1.5" stroke="#5b4030" stroke-width="1.1"/><circle cx="5" cy="-7.4" r=".45" fill="#111"/><path d="M3.4 -5.6L-9 -7.6" stroke="#ff6b81" stroke-width=".7"/>'
    return sprite(x, y, dr, b)


def runner(c, band, i=0, skin="#ffd9b8", ex=""):
    return (
        shadow(3.4)
        + '<g class="rb">'
        + leg(0, -5.6, 5.2, "#39456f", "ra")
        + leg(0, -5.6, 5.2, "#39456f", "rc")
        + f'<path d="M0 -6L1.5 -10.6" stroke="{c}" stroke-width="3.8" stroke-linecap="round"/><g transform="translate(1.4 -10.6)"><path class="rc" d="M0 0l1 3.6 2.2 -.8" fill="none" stroke="{skin}" stroke-width="1.2" stroke-linecap="round"/></g><circle cx="2.4" cy="-14.4" r="2.2" fill="{skin}"/><path d="M.5 -15.2h4" stroke="{band}" stroke-width="1.1"/>{ex}</g>'
    )


def wheel(x, r_):
    return f'<circle cx="{x}" cy="-{r_}" r="{r_}" fill="none" stroke="#d6def5" stroke-width="1"/><g transform="translate({x} -{r_})"><path class="wh" d="M-{r_} 0H{r_}M0 -{r_}V{r_}" stroke="#d6def5" stroke-width=".5"/></g>'


def bicycle(c, sh):
    return (
        shadow(7)
        + wheel(-4.6, 3.2)
        + wheel(4.6, 3.2)
        + f'<path d="M-4.6 -3.2L-1.4 -7H3.4L0 -3.2H-4.6M3 -8.4L4.6 -3.2M-1.4 -7L0 -3.2" fill="none" stroke="{c}" stroke-width="1.1"/>'
        + f'<g transform="translate(-1.4 -8)"><path class="la" d="M0 0L1.8 4.6" stroke="#39456f" stroke-width="1.6" stroke-linecap="round"/><path class="lb" d="M0 0L1.8 4.6" stroke="#39456f" stroke-width="1.6" stroke-linecap="round"/></g><path d="M-1.4 -8.4L.8 -12.6" stroke="{sh}" stroke-width="3.4" stroke-linecap="round"/><path d="M.8 -12L3.2 -9" stroke="#ffd9b8" stroke-width="1.2"/><circle cx="1.7" cy="-16" r="2.1" fill="#ffd9b8"/><path d="M-.5 -16.5a2.2 2.2 0 0 1 4.4 0z" fill="{c}"/><circle cx="5" cy="-7" r=".9" fill="#fff7cf"/>'
    )


def motorcycle(c, sh):
    return (
        shadow(9)
        + '<path d="M8 -6L24 -1V1H8z" class="nl" fill="#fff3c4" opacity=".16"/>'
        + wheel(-6, 3.1)
        + wheel(6, 3.1)
        + f'<path d="M-7.5 -6.6H-1L1 -5H4L5.5 -8.4 6.6 -4.6 3 -2.4H-3z" fill="{c}"/><path d="M4.6 -9.6L6 -3.1" stroke="#aeb8d6" stroke-width="1.1"/><path d="M-2.2 -7.4L2 -4.4" stroke="#39456f" stroke-width="2" stroke-linecap="round"/><path d="M-2.2 -8L-.4 -12.2" stroke="{sh}" stroke-width="3.8" stroke-linecap="round"/><path d="M0 -11.4L4.4 -9.4" stroke="{sh}" stroke-width="1.4"/><circle cx=".7" cy="-15.8" r="2.6" fill="{c}"/><path d="M1.4 -16h2" stroke="#0b1020" stroke-width="1.5"/><circle cx="6.4" cy="-7.2" r="1.1" fill="#fff7cf"/><circle cx="-7.6" cy="-6" r=".9" fill="#ff4d5e"/>'
    )


STRIPES = '<path d="M.1 -6.8l3 1M.7 -8.6l3 .9M1.2 -10.4l2.8 .8" transform="translate(-1.4 0)" stroke="#11162b" stroke-width=".9"/>'
THIEF = runner(
    "#f4f6ff",
    "#11162b",
    ex=STRIPES
    + '<path d="M.9 -14.4h3.4" stroke="#11162b" stroke-width="1.4"/><circle cx="-3.4" cy="-11.6" r="4" fill="#c79a5a"/><path d="M-1.4 -14.6L1.4 -10.6" stroke="#8a6535" stroke-width="1"/><path d="M-4.6 -11.4h2.4M-3.4 -12.8v2.8" stroke="#6b4b22" stroke-width=".8"/>',
)
POLICE = runner(
    "#2f6bff",
    "#1e3fae",
    ex='<path d="M0 -16a2.5 2.2 0 0 1 4.8 0h1.6v.8H0z" fill="#1e3fae"/><circle cx="2.8" cy="-17" r=".6" fill="#ffd84d"/><path d="M1.6 -10.8L6 -13.6" stroke="#2f6bff" stroke-width="1.5" stroke-linecap="round"/><path d="M6 -13.6L8.6 -16.4" stroke="#e8edff" stroke-width="1.1"/>',
)


def bubble(t, x=2):
    return f'<g transform="translate({x} -32)"><path d="M{-4 * len(t) - 3} -7h{8 * len(t) + 6}v11h-{4 * len(t) + 1}l-2 3 -2 -3h-{4 * len(t) + 1}z" fill="#fff"/><text text-anchor="middle" y="1.6" font-size="8" font-weight="700" fill="#e11d48">{t}</text></g>'


def gag_sprite(x, y, dr, body, t="", k=1.5):
    a, b = project(x, y)
    return sprite(x, y, dr, body, k) + (
        f'<g transform="translate({num(a)} {num(b - 4)})">{bubble(t)}</g>' if t else ""
    )


DINO = (
    shadow(11)
    + '<g class="rb">'
    + leg(-2, -9, 8.4, "#3f9e46", "ra", 4.4)
    + leg(1, -9, 8.4, "#57c25f", "rc", 4.4)
    + '<path d="M-22 -10Q-12 -11 -7 -17Q-3 -23 3 -23V-34Q3 -38 8 -38H18V-31.5H11V-30H16V-28H10Q9 -16 3 -10Q-6 -5 -22 -10z" fill="#57c25f"/><path d="M4 -22Q5 -14 -1 -9" stroke="#c9f2a5" stroke-width="2.6" fill="none"/><path d="M8 -20l4 1.5 -.6 2" stroke="#3f9e46" stroke-width="1.6" fill="none"/><path d="M-14 -12l2 -3.6 2 2M-8 -17l1 -4 3 1.6M-2 -23l.6 -4 3.4 1" fill="#ffb03a"/><circle cx="9.4" cy="-35" r="1.2" fill="#fff"/><circle cx="9.9" cy="-35" r=".6" fill="#111"/><path d="M12 -31.5l.8 1.4 .8 -1.4 .8 1.4 .8 -1.4 .8 1.4 .8 -1.4" fill="#fff"/></g>'
)
COW = (
    shadow(6)
    + "".join(f'<path d="M{u} -4v4" stroke="#f4f1ea" stroke-width="1.5"/>' for u in (-4, -2.4, 2.6, 4))
    + '<rect x="-5.5" y="-9" width="11" height="5.8" rx="2.2" fill="#f4f1ea"/><path d="M-3.6 -9h3.4v2.6h-3zM1.4 -6h2.6v2.8h-2.2z" fill="#22283f"/><rect x="5" y="-11" width="4" height="4.6" rx="1.4" fill="#f4f1ea"/><rect x="7.4" y="-8.6" width="2.4" height="2.2" rx="1" fill="#f9a8b8"/><path d="M5.4 -11l-.8 -1.6M8 -11l.8 -1.6" stroke="#c9b48a" stroke-width=".9"/>'
)

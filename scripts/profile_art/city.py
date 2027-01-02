"""活動の記録から、夜の街を描く。

建物は活動した日、木は活動がなかった日。車は直近30日、人は直近7日の活動に合わせて増え、
手前の名所は合計が500増えるごとに1つ建つ。
"""

import collections
import math
import random

from . import landmarks, parts
from .theme import NIGHT
from .iso import ZOOM, box, delta, ground, mix, num, outline, project, gradient, segment

PLOT = 21  # 1日分の土地の幅
ROAD_X = 44  # 奥から手前へ走る道の、歩道も入れた幅
BLOCK = 7 * PLOT + ROAD_X
WIDTH = 28 * PLOT + 3 * ROAD_X
WALK, LANES = 11, 36  # 横に走る道の、歩道と車道の幅
STREET = 2 * WALK + LANES
BACK_ROW = 14
AVENUE = BACK_ROW + 7 * PLOT
FRONT_ROW = AVENUE + STREET
FRONT = FRONT_ROW + 7 * PLOT
DEPTH = FRONT + STREET + 54
GAG_LINE = DEPTH - 4
STREETS = {"avenue": AVENUE, "front": FRONT}

SIGNAL = 16  # 信号が一回りする秒数
GAG_LOOP = 96  # 3つの小ネタが一回りする秒数
TALLEST = 104  # 一番高い建物の高さ。これを超える日があれば、街全体を低くして収める

_BIKES = [("#34d399", "#f8fafc"), ("#fb7185", "#fde68a"), ("#60a5fa", "#f0abfc"), ("#fbbf24", "#a7f3d0")]
_MOTORCYCLES = [("#ef4444", "#1f2937"), ("#22d3ee", "#f8fafc")]
_RUNNERS = ["#fb923c", "#22d3ee", "#a3e635", "#f472b6"]
_STYLE = (
    ".la,.lb{animation:lg .5s ease-in-out infinite alternate}.lb{animation-delay:-.5s}"
    "@keyframes lg{from{transform:rotate(24deg)}to{transform:rotate(-24deg)}}"
    ".ra,.rc{animation:rg .22s ease-in-out infinite alternate}.rc{animation-delay:-.22s}"
    "@keyframes rg{from{transform:rotate(52deg)}to{transform:rotate(-48deg)}}"
    ".rb{animation:bb .22s ease-in-out infinite}.tl{animation:lg .18s linear infinite alternate}"
    ".wh,.fw{animation:sp .8s linear infinite}.fw{animation-duration:40s}@keyframes sp{to{transform:rotate(360deg)}}"
    ".un{animation:us 40s linear infinite}@keyframes us{to{transform:rotate(-360deg)}}"
    ".h1{animation:sp 12s linear infinite}.h2{animation:sp 144s linear infinite}"
    ".ft{animation:ft 1.1s ease-in-out infinite alternate}@keyframes ft{from{transform:scaleY(.86)}}"
    ".st{animation:ft 1.4s ease-in-out infinite alternate}"
    ".hr{animation:hr .9s ease-in-out infinite alternate}@keyframes hr{from{transform:translateY(-3px)}to{transform:translateY(2px)}}"
    ".cr{animation:cr 9s ease-in-out infinite alternate}@keyframes cr{from{transform:scaleX(1)}to{transform:scaleX(.45)}}"
    ".bb{animation:bb .64s ease-in-out infinite}@keyframes bb{50%{transform:translateY(-1.1px)}}"
    ".tw{animation:tw 7s steps(1) infinite}@keyframes tw{55%{opacity:.12}80%{opacity:1}}"
    f".sg{{animation:sg {SIGNAL}s steps(1) -14s infinite}}.sr{{animation:sr {SIGNAL}s steps(1) -14s infinite}}"
    "@keyframes sg{0%{opacity:1}44%{opacity:.12}}@keyframes sr{0%{opacity:.12}44%{opacity:1}}"
    "@media(prefers-reduced-motion:reduce){*{animation-play-state:paused!important}}"
)


def building_height(count, best, x, y):
    """回数が多い日ほど高い。1日だけ飛びぬけても、絵の上からはみ出さない高さにする。"""
    raw = lambda n: 1.9 * round(3 + 4.5 * math.sqrt(n))
    room = (project(x, y)[1] - 4) / ZOOM  # 奥の土地ほど、絵の上の端に近い
    return min(raw(count) * min(1, TALLEST / raw(best)), room)


def traffic(activity):
    """(車, 自転車, バイク, 歩く人, 走る人) の数を返す。"""
    vehicles = max(8, sum(1 for d in activity.recent(30) if d.count))
    bicycles, motorcycles = max(2, round(vehicles * 0.2)), max(1, round(vehicles * 0.13))
    people = max(12, min(40, round(sum(d.count for d in activity.recent(7)) / 2)))
    runners = max(2, people // 8)
    return vehicles - bicycles - motorcycles, bicycles, motorcycles, people - runners, runners


class _Motion:
    """動きの定義をためる。信号に合わせて、青の間だけ進み、赤の間は止まる。"""

    def __init__(self):
        self.css = []
        self.durations = {}

    def route(self, name, stops, walking=False, move=6.2, delay=0.0):
        if name in self.durations:
            return
        legs = len(stops) - 1
        total = self.durations[name] = legs * SIGNAL

        def at(i):
            dx, dy = delta(stops[i][0] - stops[0][0], stops[i][1] - stops[0][1])
            return f"transform:translate({num(dx)}px,{num(dy)}px)"

        if walking:
            frames = f"0%{{{at(0)};opacity:0}}9%{{opacity:0}}11%,98%{{opacity:1}}to{{{at(legs)};opacity:0}}"
        else:
            frames = ""
            for i in range(legs):
                start = 100 * (i * SIGNAL + delay) / total
                end = 100 * (i * SIGNAL + delay + move) / total
                first, final = i == 0, i == legs - 1
                frames += (
                    f'{"0%," if first else ""}{start:.2f}%{{{at(i)}'
                    f';animation-timing-function:cubic-bezier(.45,0,.4,1){";opacity:0" if first else ""}}}'
                )
                if first:
                    frames += f"{start + (end - start) * 0.42:.2f}%{{opacity:1}}"
                if final:
                    frames += f"{start + (end - start) * 0.62:.2f}%{{opacity:1}}"
                frames += f'{end:.2f}%{",to" if final else ""}{{{at(i + 1)}{";opacity:0" if final else ""}}}'
        self.css.append(f"@keyframes {name}{{{frames}}}")

    def follow(self, name, turn, body, timing=""):
        return f'<g style="animation:{name} {self.durations[name]}s {timing}-{turn * SIGNAL + 14}s infinite both">{body}</g>'

    def gag(self, name, start, length, path):
        """path は (進み具合, x, y, z) の並び。"""
        x0, y0 = project(*path[0][1:])
        frames = "0%{transform:translate(0,0)}"
        for fraction, *place in path:
            x, y = project(*place)
            last = f"{{transform:translate({num(x - x0)}px,{num(y - y0)}px)}}"
            frames += f"{100 * (start + fraction * length) / GAG_LOOP:.2f}%{last}"
        self.css.append(f"@keyframes {name}{{{frames}to{last}}}")

    def fade(self, name, appear, full, fading, gone, opacity):
        p = lambda seconds: f"{100 * seconds / GAG_LOOP:.2f}%"
        self.css.append(
            f"@keyframes {name}{{0%,{p(appear)}{{opacity:0}}{p(full)},{p(fading)}{{opacity:{opacity}}}{p(gone)},to{{opacity:0}}}}"
        )


def _gag_loop(name, body):
    return f'<g style="animation:{name} {GAG_LOOP}s linear infinite both">{body}</g>'


def _east_west(front, y, direction):
    """横の道で、交差点ごとに止まる位置。front は停止線からの距離。"""
    stops = [(k * BLOCK - ROAD_X - front, y) for k in range(5)]
    return stops if direction > 0 else [(WIDTH - x, y) for x, y in stops]


def _lane(street, direction):
    return STREETS[street] + WALK + LANES * (0.27 if direction > 0 else 0.73)


def _building(rng, theme, x, y, count, best, color):
    if count == best:
        color = theme.accent
    height = building_height(count, best, x, y)
    x0, y0, x1, y1 = x + 2.2, y + 2.2, x + PLOT - 2.2, y + PLOT - 2.2
    width = x1 - x0
    steady = blinking = ""
    z = 4
    while z + 3.4 < height - 1:
        for j in range(3):
            if rng.random() < 0.62:
                u = x0 + 2 + j * (width - 3) / 3
                window = outline(
                    [
                        project(u, y1, z),
                        project(u + 2.9, y1, z),
                        project(u + 2.9, y1, z + 3.3),
                        project(u, y1, z + 3.3),
                    ]
                )
                if rng.random() < 0.12:
                    blinking += window
                else:
                    steady += window
            if j < 2 and rng.random() < 0.4:
                v = y0 + 3 + j * (width - 3) / 2
                steady += outline(
                    [
                        project(x1, v, z),
                        project(x1, v + 3.4, z),
                        project(x1, v + 3.4, z + 3.3),
                        project(x1, v, z + 3.3),
                    ]
                )
        z += 6.4
    drawing = box(
        x0,
        y0,
        x1,
        y1,
        0,
        height,
        color,
        mix(color, theme.shade, theme.front),
        mix(color, theme.shade, theme.side),
    )
    if steady:
        drawing += f'<path d="{steady}" fill="{theme.window}" opacity=".9"/>'
    if blinking:
        drawing += f'<path d="{blinking}" fill="{theme.window}" class="tw" style="animation-delay:-{rng.random() * 7:.1f}s"/>'
    return drawing


def _tree(rng, theme, x, y):
    a, b = project(x + PLOT / 2 + rng.uniform(-3, 3), y + PLOT / 2 + rng.uniform(-3, 3))
    size, green = rng.uniform(0.8, 1.1), rng.choice(theme.trees)
    return (
        f'<path d="M{num(a)} {num(b)}v-4" stroke="{theme.trunk}" stroke-width="1.6"/>'
        f'<circle cx="{num(a)}" cy="{num(b - 7 * size)}" r="{num(4.6 * size)}" fill="{green}"/>'
        f'<circle cx="{num(a - 1.3)}" cy="{num(b - 8.6 * size)}" r="{num(2.2 * size)}" fill="{theme.leaf}" opacity=".55"/>'
    )


def _lot(day):
    """その日の土地の、奥の角の位置。奥の列が前半の28週、手前の列が後半。"""
    week, weekday = divmod(day.index, 7)
    row, column = divmod(week, 28)
    block, column = divmod(column, 7)
    return block * BLOCK + column * PLOT, (FRONT_ROW if row else BACK_ROW) + weekday * PLOT


def _blocks(activity, theme):
    """(列, 区画) ごとに、奥から順に重ねた建物と木を返す。"""
    lots = collections.defaultdict(list)
    for day in activity.days:
        week = day.index // 7
        row, block = week // 28, week % 28 // 7
        x, y = _lot(day)
        rng = random.Random(day.date.toordinal())  # 日付で決めるので、街が流れても同じ建物のまま
        if day.count:
            drawing = _building(
                rng, theme, x, y, day.count, activity.best, gradient(theme.buildings, week / 52)
            )
        else:
            drawing = theme.tint(_tree(rng, theme, x, y))
        lots[row, block].append((project(x, y)[1], drawing))
    return {key: "".join(d for _, d in sorted(items, key=lambda i: i[0])) for key, items in lots.items()}


def _shadows(activity, theme):
    """建物の影。道や木の下になるように、地面のすぐ上にまとめて描く。土台の外へは出さない。"""
    shadows = ""
    for day in activity.days:
        if not (theme.shadow and day.count):
            continue
        x, y = _lot(day)
        height = building_height(day.count, activity.best, x, y)
        x0, y0, x1, y1 = x + 2.2, y + 2.2, x + PLOT - 2.2, y + PLOT - 2.2
        dx, dy = height * 0.42, height * 0.1
        corners = [(x0, y1), (x1, y1), (x1 + dx, y1 + dy), (x1 + dx, y0 + dy), (x1, y0)]
        shadows += outline([project(*c) for c in corners])
    return (
        f'<path d="{shadows}" fill="{theme.shadow}" opacity=".13" clip-path="url(#pl)"/>' if shadows else ""
    )


def _vehicles(activity, motion, rng):
    cars, bicycles, motorcycles, _, _ = traffic(activity)
    layers = collections.defaultdict(str)
    along = [(s, d, i, n) for s in ("front", "avenue") for d in (1, -1) for i in range(2) for n in range(4)]
    across = [(j, d, n) for j in range(3) for d in (1, -1) for n in range(3)]
    rng.shuffle(along)
    rng.shuffle(across)
    crossing = round(cars * 0.33)
    index = 0
    for street, direction, queue, turn in sorted(along[: cars - crossing]):
        stops = _east_west(13 + queue * 27, _lane(street, direction), direction)
        name = f'x{street[0]}{"p" if direction > 0 else "n"}{queue}'
        motion.route(name, stops, delay=queue * 0.35)
        bus = index % 7 == 3
        color = "#34d399" if bus else parts.CAR_COLORS[index % 8]
        layers[street, direction] += motion.follow(
            name, turn, parts.car(*stops[0], (direction, 0), color, bus)
        )
        index += 1
    for road, direction, turn in sorted(across[:crossing]):
        x = (road + 1) * BLOCK - ROAD_X / 2 + 8 * direction
        if direction > 0:
            stops = [(x, -2), (x, AVENUE + WALK - 20), (x, FRONT + WALK - 20), (x, DEPTH - 4)]
        else:
            stops = [(x, DEPTH + 6), (x, FRONT + STREET + 15), (x, AVENUE + STREET + 9), (x, 8)]
        name = f'y{road}{"p" if direction > 0 else "n"}'
        motion.route(name, stops, move=5.6, delay=8)
        layers["across", road] += motion.follow(
            name, turn, parts.car(*stops[0], (0, direction), parts.CAR_COLORS[index % 8])
        )
        index += 1
    for i in range(bicycles):
        street, direction = ("front", "front", "avenue")[i % 3], (1, -1)[i % 2]
        y = STREETS[street] + WALK + (3 if direction > 0 else LANES - 3)
        stops = _east_west(9, y, direction)
        name = f'bk{"p" if direction > 0 else "n"}{street[0]}'
        motion.route(name, stops, move=7.2, delay=0.1)
        body = parts.sprite(*stops[0], direction, parts.bicycle(*_BIKES[i % 4]))
        layers[street, direction] += motion.follow(name, (i * 2 + 1 + i // 3) % 4, body)
    for i in range(motorcycles):
        street, direction = ("front", "avenue")[i % 2], (-1, 1)[i % 2]
        stops = _east_west(72, _lane(street, direction), direction)
        name = f'mt{"p" if direction > 0 else "n"}{street[0]}'
        motion.route(name, stops, move=6, delay=0.8)
        body = parts.sprite(*stops[0], direction, parts.motorcycle(*_MOTORCYCLES[i % 2]))
        layers[street, direction] += motion.follow(name, (i + 2) % 4, body)
    return layers


def _people(activity, motion, rng):
    """(道, 奥か手前か) ごとの、歩道にいる人たち。"""
    *_, walkers, runners = traffic(activity)
    layers = collections.defaultdict(str)
    sidewalks = [("front", 0), ("front", 1), ("avenue", 1), ("avenue", 0)]
    for i in range(walkers):
        street, side = sidewalks[(0, 1, 1, 2, 3, 0, 1)[i % 7]]
        direction = rng.choice((1, -1))
        inset = WALK * rng.uniform(0.3, 0.7)
        y = STREETS[street] + (STREET - inset if side else inset)
        x, y = _east_west(rng.uniform(0, 22), y, direction)[0]
        name = "wp" if direction > 0 else "wn"
        motion.route(name, [(k * BLOCK * direction, 0) for k in range(5)], walking=True)
        body = parts.person(x, y, i)
        if i in (1, 6, 10):
            body += parts.dog(x + direction * 11, y + 1, direction, i)
        layers[street, side] += motion.follow(name, i % 4, body, "linear ")
    for i in range(runners):
        (street, side), direction = (("front", 1), ("front", 0), ("front", 1), ("avenue", 0))[i % 4], (1, -1)[
            i % 2
        ]
        stops = _east_west(3, STREETS[street] + (STREET - 5 if side else 5), direction)
        name = f'rn{"p" if direction > 0 else "n"}{street[0]}{side}'
        motion.route(name, stops, move=8, delay=0.2)
        body = parts.sprite(*stops[0], direction, parts.runner(_RUNNERS[i % 4], "#ffffff"))
        layers[street, side] += motion.follow(name, (i + 1 + i // 4) % 4, body)
    return layers


def _chases(motion):
    """警察が泥棒を追い、そのあと恐竜が2人を追う。"""
    act, y = parts.gag_sprite, GAG_LINE
    motion.gag("g1", 0.4, 9.4, [(0, -102, y, 0), (1, WIDTH + 150, y, 0)])
    motion.gag("g2", 32.4, 9.4, [(0, WIDTH + 40, y, 0), (1, -210, y, 0)])
    return _gag_loop("g1", act(-102, y, 1, parts.POLICE, "待て!") + act(-45, y, 1, parts.THIEF)) + _gag_loop(
        "g2",
        act(WIDTH + 40, y, -1, parts.THIEF)
        + act(WIDTH + 74, y, -1, parts.POLICE, "ひえー")
        + act(WIDTH + 130, y, -1, parts.DINO, k=1.35),
    )


def _abduction(motion):
    """UFO が牛をさらおうとする。場所は、今週より先でいつも空いている土地。"""
    start = 64
    cow_x, cow_y = 3 * BLOCK + 6 * PLOT + 4, FRONT_ROW + 4.4 * PLOT
    entry, hover = (cow_x + 240, cow_y - 190, 170), (cow_x, cow_y, 66)
    motion.gag(
        "uf", start, 16, [(0, *entry), (0.22, *hover), (0.8, *hover), (1, cow_x - 500, cow_y - 420, 200)]
    )
    heights = ((0, 0), (0.34, 0), (0.56, 44), (0.64, 44), (0.76, 0))
    motion.gag("cw", start, 16, [(t, cow_x, cow_y, z) for t, z in heights])
    motion.fade("bm", start + 4.16, start + 4.8, start + 12.16, start + 12.64, 0.5)
    motion.fade("uv", start, start + 1, start + 15.3, start + 16, 1)
    (hx, hy), (gx, gy), (ux, uy) = project(*hover), project(cow_x, cow_y), project(*entry)
    lights = "".join(
        f'<circle class="tw" style="animation-duration:.8s;animation-delay:-{k * 0.2:.1f}s" cx="{x}" cy="2.6" r="1.4" fill="#fde047"/>'
        for k, x in enumerate((-13, -4.5, 4.5, 13))
    )
    ufo = (
        f'<g transform="translate({num(ux)} {num(uy)})"><path d="M-9 -3a9 9 0 0 1 18 0z" fill="#a5f3fc" opacity=".85"/>'
        '<circle cy="-6" r="2.6" fill="#86efac"/><ellipse rx="20" ry="6" fill="#aab6dd"/>'
        f'<ellipse cy="1.6" rx="20" ry="4.6" fill="#6b78a8"/>{lights}</g>'
    )
    beam = f"M{num(hx - 6)} {num(hy)}L{num(gx - 17)} {num(gy)}a17 7 0 0 0 34 0L{num(hx + 6)} {num(hy)}z"
    return (
        f'<path d="{beam}" fill="#b9ffdd" style="animation:bm {GAG_LOOP}s linear infinite both"/>'
        + _gag_loop("cw", parts.sprite(cow_x, cow_y, -1, parts.COW, 1.1))
        + _gag_loop("uv", _gag_loop("uf", ufo))
    )


def _landmarks(total, theme):
    built, gold, _ = landmarks.progress(total)
    drawing = ""
    top = FRONT + STREET + 6
    for i, draw in enumerate(landmarks.LANDMARKS):
        if i > built:
            break
        x, y = (i // 2) * BLOCK + (110 if i % 2 else 38), top + 21
        drawing += ground(x - 32, top, x + 32, top + 42, theme.gold_lot if i < gold else theme.landmark_lot)
        if i == built:
            drawing += theme.tint(landmarks.construction(x, y, total % landmarks.STEP / landmarks.STEP))
        else:
            drawing += landmarks.gild(draw(x, y)) if i < gold else theme.tint(draw(x, y))
    return drawing


def _ground(theme):
    edge = outline(
        [project(-8, -8), project(WIDTH + 8, -8), project(WIDTH + 8, DEPTH + 6), project(-8, DEPTH + 6)]
    )
    out = box(-8, -8, WIDTH + 8, DEPTH + 6, -9, 0, *theme.plate)
    out += f'<path d="{edge}" fill="none" stroke="{theme.edge}" stroke-opacity=".7" stroke-width="1.2"/>'
    for y in (BACK_ROW, FRONT_ROW):
        for b in range(4):
            out += ground(b * BLOCK - 1, y - 1, b * BLOCK + 7 * PLOT + 1, y + 7 * PLOT + 1, theme.lot)
    for s in STREETS.values():
        out += ground(-8, s, WIDTH + 8, s + STREET, theme.pavement)
    lines = stripes = ""
    for j in range(3):
        x = (j + 1) * BLOCK - ROAD_X
        out += ground(x, -8, x + ROAD_X, DEPTH + 6, theme.pavement) + ground(
            x + 5, -8, x + ROAD_X - 5, DEPTH + 6, theme.asphalt
        )
        center = x + ROAD_X / 2
        lines += segment((center, 0), (center, AVENUE - 6)) + segment(
            (center, FRONT_ROW + 6), (center, FRONT - 6)
        )
    for s in STREETS.values():
        out += ground(-8, s + WALK, WIDTH + 8, s + WALK + LANES, theme.asphalt)
        for b in range(4):
            lines += segment((b * BLOCK + 12, s + STREET / 2), (b * BLOCK + 7 * PLOT - 12, s + STREET / 2))
        for j in range(3):
            x = (j + 1) * BLOCK - ROAD_X
            bars = []
            for k in range(6):
                y = s + WALK + 3 + k * 5.6
                bars += [(x - 9, y, 8, 2.8), (x + ROAD_X + 1, y, 8, 2.8)]
                u = x + 7 + k * 5.3
                bars += [(u, s + 2, 2.6, 7), (u, s + STREET - 9, 2.6, 7)]
            for u, v, w, h in bars:
                stripes += outline(
                    [project(u, v), project(u + w, v), project(u + w, v + h), project(u, v + h)]
                )
    return (
        f'{out}<path d="{lines}" stroke="{theme.line}" stroke-opacity=".6" stroke-width="1.1" stroke-dasharray="6 6" fill="none"/>'
        f'<path d="{stripes}" fill="{theme.stripe}" opacity=".55"/>'
    )


def _signals(y):
    out = ""
    for j in range(3):
        a, b = project((j + 1) * BLOCK - ROAD_X - 3, y)
        out += (
            f'<path d="M{num(a)} {num(b)}v-20" stroke="#8c97bd" stroke-width="1.3"/>'
            f'<rect x="{num(a - 2.6)}" y="{num(b - 27)}" width="5.2" height="9.6" rx="2" fill="#0a0d1c" stroke="#56608a" stroke-width=".6"/>'
            f'<circle class="sg" cx="{num(a)}" cy="{num(b - 20)}" r="1.7" fill="#4ade80"/>'
            f'<circle class="sr" cx="{num(a)}" cy="{num(b - 24.6)}" r="1.7" fill="#ff5468"/>'
        )
    return out


def _clip_paths():
    """奥から手前へ走る車は、建物の列ごとに切り分けて重ねる。"""

    def band(name, x0, y0, x1, y1):
        return f'<clipPath id="{name}"><path d="{outline([project(x0, y0), project(x1, y0), project(x1, y1), project(x0, y1)])}"/></clipPath>'

    first, second = AVENUE + STREET / 2, FRONT + STREET / 2
    return (
        band("cA", -20, -60, WIDTH + 20, first)
        + band("cB", -20, first, WIDTH + 20, second)
        + band("cC", -20, second, WIDTH + 20, DEPTH + 40)
        + band("pl", -8, -90, WIDTH + 8, DEPTH + 40)
    )


def _captions(activity, theme):
    gray = theme.text
    total = activity.all_time_total
    *_, remaining = landmarks.progress(total)
    out = (
        f'<text x="56" y="106" font-size="76" font-weight="300" letter-spacing="-3" fill="{theme.title}">{activity.year_total:,}</text>'
        f'<text x="60" y="138" font-size="17" fill="{gray}">contributions in a year</text>'
    )
    if activity.best:
        days = f'{activity.active_days} active day{"" if activity.active_days == 1 else "s"}'
        out += (
            f'<text x="60" y="164" font-size="15" fill="{gray}">{days}</text>'
            f'<rect x="60" y="180" width="10" height="10" rx="2" fill="{theme.accent}"/>'
            f'<text x="80" y="190" font-size="15" fill="{gray}">Best day: {activity.best:,}</text>'
        )
    filled = 250 if remaining is None else 250 * (total % landmarks.STEP) / landmarks.STEP
    if remaining is None:
        goal = "All landmarks are gold"
    elif total >= landmarks.STEP * len(landmarks.LANDMARKS):
        goal = f"{remaining} to the next gold landmark"
    else:
        goal = f"{remaining} to the next landmark"
    return out + (
        f'<text x="60" y="352" font-size="30" font-weight="300" fill="{theme.title}">{total:,}<tspan font-size="16" dx="8" font-weight="400" fill="{gray}">all time</tspan></text>'
        f'<rect x="60" y="368" width="250" height="7" rx="3.5" fill="{theme.track}" opacity=".14"/>'
        f'<rect x="60" y="368" width="{filled:.0f}" height="7" rx="3.5" fill="{theme.accent}"/>'
        f'<text x="60" y="397" font-size="15" fill="{gray}">{goal}</text>'
    )


def _stars(rng):
    return "".join(
        f'<circle cx="{rng.randint(10, 1270)}" cy="{rng.randint(6, 230)}" r="{rng.choice([0.6, 0.8, 1.1])}" fill="#fff" opacity="{rng.uniform(0.25, 0.8):.2f}"/>'
        for _ in range(70)
    )


def draw_city(activity, theme=NIGHT):
    rng = random.Random(7)
    motion = _Motion()
    stars = _stars(rng)
    corner = f' rx="{theme.corner}"' if theme.corner else ""
    blocks = _blocks(activity, theme)
    vehicles = _vehicles(activity, motion, rng)
    people = _people(activity, motion, rng)
    on_plate = lambda drawing: f'<g clip-path="url(#pl)">{drawing}</g>'
    across = lambda road, band: f'<g clip-path="url(#c{band})">{theme.tint(vehicles["across", road])}</g>'

    def row(number, band):
        return "".join(blocks.get((number, b), "") + (across(b, band) if b < 3 else "") for b in range(4))

    def street(name):
        y = STREETS[name]
        lamps = "".join(parts.lamp(b * BLOCK + u, y + 2) for b in range(4) for u in (36, 110))
        return theme.tint(
            lamps
            + on_plate(people[name, 0] + vehicles[name, 1] + vehicles[name, -1])
            + _signals(y + STREET - 2)
            + on_plate(people[name, 1])
        )

    # 奥にあるものから順に重ねる
    scene = (
        _ground(theme)
        + _shadows(activity, theme)
        + row(0, "A")
        + street("avenue")
        + row(1, "B")
        + theme.tint(_abduction(motion))
        + street("front")
        + "".join(across(b, "C") for b in range(3))
        + _landmarks(activity.all_time_total, theme)
        + on_plate(theme.tint(_chases(motion)))
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 440" '
        "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif\">"
        f'<style>{"".join(motion.css)}{_STYLE}{"" if theme.lights else ".nl{display:none}"}</style><defs>{_clip_paths()}'
        f'<radialGradient id="hz"><stop stop-color="{theme.halo}" stop-opacity=".42"/><stop offset="1" stop-color="{theme.halo}" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="lg"><stop stop-color="#ffe9a8" stop-opacity=".55"/><stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="k" x2="0" y2="1"><stop stop-color="{theme.sky[0]}"/><stop offset="1" stop-color="{theme.sky[1]}"/></linearGradient></defs>'
        f'<rect width="1280" height="440"{corner} fill="url(#k)"/>{stars if theme.lights else ""}<ellipse cx="850" cy="230" rx="520" ry="230" fill="url(#hz)"/>'
        f"{scene}{_captions(activity, theme)}</svg>"
    )

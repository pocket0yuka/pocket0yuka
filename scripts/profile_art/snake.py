"""活動した日のマスを、1つ残らず食べて進むヘビ。"""

from .contributions import WEEKS
from .iso import mix, num
from .theme import NIGHT

CELL, LEFT, TOP = 22, 60, 36
BODY = 17
ANGLES = {(1, 0): 0, (0, 1): 90, (-1, 0): 180, (0, -1): 270}
LONGEST_TRIP = 28  # 秒。マスが多いときは、速く進んで長くなりすぎないようにする


def find_route(cells):
    """左から入り、全部のマスを通って右へ出る道順と、各マスに着く順番を返す。"""
    left = set(cells)
    position, direction = (-3, 3), (1, 0)
    path, eaten = [position], {}
    while True:
        if left:
            oldest = min(week for week, _ in left)
            px, py = position
            target = min(
                left,
                key=lambda c: (abs(c[0] - px) + abs(c[1] - py) + 0.9 * (c[0] - oldest), c),
            )
        else:
            target = (WEEKS + 3, 3)
        while position != target:
            dx = (target[0] > position[0]) - (target[0] < position[0])
            dy = (target[1] > position[1]) - (target[1] < position[1])
            back = (-direction[0], -direction[1])
            options = [v for v in ((dx, 0), (0, dy)) if v != (0, 0) and v != back]
            if not options:  # 真後ろに行きたいときは、横へ1マスよけてから戻る
                if direction[0]:
                    options = [(0, 1 if position[1] < 3 else -1)]
                else:
                    options = [(1 if position[0] < WEEKS // 2 else -1, 0)]
            if direction not in options:
                direction = options[0]
            position = (position[0] + direction[0], position[1] + direction[1])
            path.append(position)
            if position in left:
                left.discard(position)
                eaten[position] = len(path) - 1
        if target[0] > WEEKS:
            break
    path += [(target[0] + i, target[1]) for i in range(1, 9)]
    return path, eaten


def draw_snake(activity, theme=NIGHT):
    cells = {(d.index // 7, d.index % 7): d.level if d.count else 0 for d in activity.days}
    path, eaten = find_route({cell for cell, level in cells.items() if level})
    last = len(path) - 1
    speed = max(8, last / LONGEST_TRIP)
    loop = last / speed + 2.5
    percent = lambda step: f"{100 * step / speed / loop:.2f}%"
    timing = f"{loop:.2f}s linear infinite both"

    move = turn = ""
    angle, previous = 0, (1, 0)
    for i, (column, row) in enumerate(path):
        following = (path[i + 1][0] - column, path[i + 1][1] - row) if i < last else None
        if i in (0, last) or following != previous:
            x, y = LEFT + column * CELL + 8, TOP + row * CELL + 8
            move += f"{percent(i)}{{transform:translate({x}px,{y}px)}}"
            if following and following != previous:
                turn += f"{percent(max(0, i - 0.35))}{{transform:rotate({angle}deg)}}"
                angle += (ANGLES[following] - ANGLES[previous] + 180) % 360 - 180
                turn += f"{percent(i + 0.35)}{{transform:rotate({angle}deg)}}"
        previous = following or previous
    css = (
        f"@keyframes m{{{move}to{{transform:translate({x}px,{y}px)}}}}"
        f"@keyframes r{{0%{{transform:rotate(0deg)}}{turn}to{{transform:rotate({angle}deg)}}}}"
        f".s{{animation:m {timing}}}.h{{animation:r {timing}}}"
        ".e{transform-box:fill-box;transform-origin:50% 50%}"
        ".tg{animation:tg 1.6s steps(1) infinite}@keyframes tg{0%{opacity:1}18%{opacity:0}}"
        "@media(prefers-reduced-motion:reduce){*{animation-play-state:paused!important}}"
    )

    grid = ""
    refill = 100 * (last / speed + 0.4) / loop
    for (column, row), level in sorted(cells.items()):
        square = f'x="{LEFT + column * CELL}" y="{TOP + row * CELL}" width="16" height="16" rx="4"'
        grid += f'<rect {square} fill="{theme.cells[0]}"/>'
        if level:
            step, name = eaten[column, row], f"e{column}_{row}"
            css += (
                f"@keyframes {name}{{0%,{percent(step - 0.5)}{{transform:scale(1)}}"
                f"{percent(step - 0.1)}{{transform:scale(1.35)}}"
                f"{percent(step + 0.25)},{refill:.2f}%{{transform:scale(0)}}"
                f"{min(99.5, refill + 4):.2f}%,to{{transform:scale(1)}}}}"
            )
            grid += (
                f'<rect class="e" {square} fill="{theme.cells[level]}" style="animation:{name} {timing}"/>'
            )

    body = ""
    for i in range(BODY, 0, -1):
        radius = num(9.4 - 5.2 * max(0, i - 6) / (BODY - 6))
        spot = '<circle r="2.6" fill="#fff3c4" opacity=".75"/>' if i % 3 == 0 and i < 15 else ""
        body += (
            f'<g class="s" style="animation-delay:{i * 0.42 / speed:.3f}s">'
            f'<circle r="{radius}" fill="{mix(*theme.snake, i / BODY)}"/>{spot}</g>'
        )
    head = (
        '<g class="s"><g class="h"><path class="tg" d="M12 0h7M19 0l4 -2.6M19 0l4 2.6" stroke="#ff4d6d" stroke-width="1.8" stroke-linecap="round" fill="none"/>'
        f'<path d="M-9 -9Q4 -13 12 -6Q16 0 12 6Q4 13 -9 9z" fill="{theme.snake[0]}"/>'
        '<circle cx="4" cy="-6" r="3.6" fill="#fff"/><circle cx="4" cy="6" r="3.6" fill="#fff"/>'
        '<circle cx="5.4" cy="-6" r="1.9" fill="#11162b"/><circle cx="5.4" cy="6" r="1.9" fill="#11162b"/></g></g>'
    )
    corner = f' rx="{theme.corner}"' if theme.corner else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 220"><style>{css}</style>'
        f'<defs><linearGradient id="k" x2="0" y2="1"><stop stop-color="{theme.snake_sky[0]}"/><stop offset="1" stop-color="{theme.snake_sky[1]}"/></linearGradient></defs>'
        f'<rect width="1280" height="220"{corner} fill="url(#k)"/>{grid}{body}{head}</svg>'
    )

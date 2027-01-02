"""ダークモード用の夜の色と、ライトモード用の紙の色。"""

import re
from dataclasses import dataclass

from .iso import gradient, mix

_COLOR = re.compile(r'"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})"')


def recolor(drawing, change):
    """絵の中の色を、change(色, 明るさ) が返す色に置きかえる。明るさは 0 から 1。"""

    def swap(match):
        digits = match[1] if len(match[1]) == 6 else "".join(c * 2 for c in match[1])
        r, g, b = (int(digits[i : i + 2], 16) for i in (0, 2, 4))
        return f'"{change("#" + digits, (0.3 * r + 0.59 * g + 0.11 * b) / 255)}"'

    return _COLOR.sub(swap, drawing)


@dataclass(frozen=True)
class Theme:
    sky: tuple  # 街の背景の、上の色と下の色
    snake_sky: tuple
    halo: str  # 街の後ろの、ぼんやりした光
    corner: int  # 背景の角の丸み
    title: str
    text: str
    track: str  # 進み具合の棒の、残りの部分
    accent: str  # 最高の日、進み具合の棒
    buildings: tuple  # 1年前の色, …, 今週の色
    shade: str  # 建物の暗い面に混ぜる色と、手前の面、横の面に混ぜる割合
    front: float
    side: float
    window: str
    trees: tuple
    trunk: str
    leaf: str
    plate: tuple  # 土台の上, 手前, 横
    edge: str
    lot: str
    landmark_lot: str
    gold_lot: str
    pavement: str
    asphalt: str
    line: str
    stripe: str
    cells: tuple  # ヘビのマス。活動なし, 少ない, …, 多い
    snake: tuple  # ヘビの頭の色, しっぽの色
    lights: bool = True  # 星、街灯、ヘッドライト
    shadow: str = ""  # 建物の影。空なら描かない
    tones: tuple = ()  # 車や人や名所の色を寄せる、暗い色, 中間, 明るい色
    strong: tuple = ()  # 明るい背景だと見えない淡い色と、その代わりの濃い色

    def tint(self, drawing):
        """細かい部品の色数をおさえて、街全体の色とそろえる。"""
        for pale, strong in self.strong:
            drawing = drawing.replace(pale, strong)
        if not self.tones:
            return drawing
        return recolor(drawing, lambda color, light: mix(color, gradient(self.tones, light), 0.5))


NIGHT = Theme(
    sky=("#05060f", "#100c2c"),
    snake_sky=("#070816", "#100c2c"),
    halo="#7a5cff",
    corner=0,
    title="#f0f6fc",
    text="#9aa4b0",
    track="#fff",
    accent="#ffc857",
    buildings=("#22d3ee", "#60a5fa", "#a78bfa", "#d08cf0", "#f472b6"),
    shade="#070a18",
    front=0.52,
    side=0.7,
    window="#ffe9a8",
    trees=("#2f9e6b", "#278a5f", "#3bb07a"),
    trunk="#6b4a35",
    leaf="#6fdca5",
    plate=("#10152e", "#0a0e22", "#080b1b"),
    edge="#6d5dfc",
    lot="#15203a",
    landmark_lot="#1b2947",
    gold_lot="#5a4a1c",
    pavement="#333b61",
    asphalt="#1d2340",
    line="#ffc857",
    stripe="#cfd6f2",
    cells=("#161b33", "#2b4a8f", "#5b6ee0", "#a78bfa", "#f472b6"),
    snake=("#ffc857", "#ff8a5c"),
)

PAPER = Theme(
    sky=("#f7f2e8", "#f0e8d9"),
    snake_sky=("#f7f2e8", "#f0e8d9"),
    halo="#ffffff",
    corner=18,
    title="#3b2f2a",
    text="#6f6156",
    track="#3b2f2a",
    accent="#d9663f",
    buildings=("#cfd9c8", "#9dbcae", "#6b9f95", "#3f7f7a", "#245f61"),
    shade="#4a3328",
    front=0.14,
    side=0.3,
    window="#fff6e2",
    trees=("#8fae84", "#7f9f76", "#a3bd95"),
    trunk="#8c7560",
    leaf="#cadbbb",
    plate=("#fdfaf3", "#ddd1bd", "#cbbda6"),
    edge="#ddd1bd",
    lot="#f1ead9",
    landmark_lot="#f1ead9",
    gold_lot="#f6dfa4",
    pavement="#fdfaf3",
    asphalt="#ddd4c3",
    line="#b5a78f",
    stripe="#ffffff",
    cells=("#e6dccb", "#b9c9bd", "#7fa69b", "#3f7f7a", "#1f5557"),
    snake=("#d9663f", "#d9663f"),
    lights=False,
    shadow="#4a3328",
    tones=("#3b2f2a", "#b08d6a", "#fffaf0"),
    strong=(
        ("#6a5a3a", "#e0c894"),
        ("#54492f", "#c9ae78"),
        ("#3d3524", "#b09560"),
        ("#c9d4f5", "#7f8fc0"),
        ("#d8c8ff", "#a58be0"),
        ("#f0abfc", "#d765ee"),
        ("#bfe9ff", "#5cb8f0"),
    ),
)

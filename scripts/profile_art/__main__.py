"""使い方: GITHUB_TOKEN=... python -m profile_art <ユーザー名> <出力フォルダ>"""

import os
import pathlib
import sys

from .city import draw_city
from .contributions import fetch_activity
from .snake import draw_snake
from .theme import NIGHT, PAPER


def main():
    login, folder = sys.argv[1], pathlib.Path(sys.argv[2])
    activity = fetch_activity(login, os.environ["GITHUB_TOKEN"])
    # 全部描けてから書き出す。途中で失敗したら、公開中の絵には触らない
    pictures = {
        "city.svg": draw_city(activity, NIGHT),
        "city-light.svg": draw_city(activity, PAPER),
        "snake.svg": draw_snake(activity, NIGHT),
        "snake-light.svg": draw_snake(activity, PAPER),
    }
    folder.mkdir(parents=True, exist_ok=True)
    for name, svg in pictures.items():
        (folder / name).write_text(svg, encoding="utf-8")
    print(
        f"{activity.days[0].date} から {activity.days[-1].date}: {activity.year_total} 回, "
        f"活動した日 {activity.active_days}, 最高 {activity.best}, 全期間 {activity.all_time_total} 回"
    )


if __name__ == "__main__":
    main()

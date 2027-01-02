"""GitHub から、誰でも見られる活動の数を読み取る。"""

import datetime as dt
import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

WEEKS = 53
DAYS = WEEKS * 7
LEVELS = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}
_CALENDAR = """contributionCalendar {
  totalContributions
  weeks { contributionDays { date contributionCount contributionLevel } }
}"""


@dataclass(frozen=True)
class Day:
    index: int  # 0 が一番左の週の日曜日。週の番号 × 7 + 曜日
    date: dt.date
    count: int
    level: int


@dataclass(frozen=True)
class Activity:
    days: tuple
    year_total: int
    all_time_total: int

    @property
    def best(self):
        return max((d.count for d in self.days), default=0)

    @property
    def active_days(self):
        return sum(1 for d in self.days if d.count)

    def recent(self, length):
        return self.days[-length:]


def build_activity(calendar, all_time_total):
    """GitHub の返事を、日付の順に並んだ記録に直す。"""
    raw = sorted((d for week in calendar["weeks"] for d in week["contributionDays"]), key=lambda d: d["date"])
    if not raw:
        raise ValueError("活動の記録が空です")
    last = dt.date.fromisoformat(raw[-1]["date"])
    this_sunday = last - dt.timedelta(days=(last.weekday() + 1) % 7)
    start = this_sunday - dt.timedelta(weeks=WEEKS - 1)
    days = []
    for d in raw:
        date = dt.date.fromisoformat(d["date"])
        if date >= start:
            days.append(
                Day((date - start).days, date, d["contributionCount"], LEVELS[d["contributionLevel"]])
            )
    return Activity(tuple(days), calendar["totalContributions"], all_time_total)


def _query(token, query, variables, attempts=3):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": variables}).encode(),
        {"Authorization": f"bearer {token}", "User-Agent": "profile-art"},
    )
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                body = json.load(response)
            break
        except OSError as error:
            denied = isinstance(error, urllib.error.HTTPError) and error.code < 500
            if denied or attempt == attempts:
                raise
            time.sleep(5 * attempt)
    if body.get("errors"):
        raise RuntimeError(f"GitHub がエラーを返しました: {body['errors']}")
    if not body["data"]["user"]:
        raise RuntimeError("ユーザーが見つかりません")
    return body["data"]["user"]


def fetch_activity(login, token):
    user = _query(
        token,
        f"query($login: String!) {{ user(login: $login) {{ contributionsCollection {{ contributionYears {_CALENDAR} }} }} }}",
        {"login": login},
    )["contributionsCollection"]
    total = 0
    for year in user["contributionYears"]:
        total += _query(
            token,
            "query($login: String!, $from: DateTime!, $to: DateTime!) { user(login: $login) {"
            " contributionsCollection(from: $from, to: $to) { contributionCalendar { totalContributions } } } }",
            {"login": login, "from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"},
        )["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    return build_activity(user["contributionCalendar"], total)

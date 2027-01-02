import contextlib
import datetime as dt
import io
import json
import os
import pathlib
import re
import sys
import tempfile
import unittest
import urllib.error
import xml.etree.ElementTree as ET
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "scripts"))

from profile_art import __main__ as program
from profile_art import city, contributions, landmarks, snake
from profile_art.iso import ZOOM, project
from profile_art.theme import NIGHT, PAPER

LEVELS = list(contributions.LEVELS)


def calendar(count, end=dt.date(2027, 1, 2), length=371):
    """count(日付) の回数で、GitHub の返事と同じ形の記録を作る。"""
    days = []
    for back in reversed(range(length)):
        date = end - dt.timedelta(days=back)
        n = count(date)
        level = LEVELS[min(4, (n + 9) // 10)]
        days.append({"date": date.isoformat(), "contributionCount": n, "contributionLevel": level})
    return {
        "totalContributions": sum(d["contributionCount"] for d in days),
        "weeks": [{"contributionDays": days}],
    }


def activity(count, total=0, **options):
    return contributions.build_activity(calendar(count, **options), total)


def some(date):
    return date.toordinal() * 7 % 31 if date.weekday() < 5 else 0


class CalendarTest(unittest.TestCase):
    def test_last_week_is_the_right_edge_whatever_the_weekday(self):
        for shift in range(7):
            end = dt.date(2027, 1, 3) + dt.timedelta(days=shift)  # 日曜日から土曜日まで
            days = activity(some, end=end, length=366).days
            self.assertEqual(days[-1].index, 52 * 7 + shift)
            self.assertGreaterEqual(days[0].index, 0)
            self.assertEqual(len(days), 365 if shift == 0 else 366)
            self.assertTrue(all(d.index % 7 == (d.date.weekday() + 1) % 7 for d in days))

    def test_empty_answer_is_an_error(self):
        with self.assertRaises(ValueError):
            contributions.build_activity({"totalContributions": 0, "weeks": []}, 0)


class CityTest(unittest.TestCase):
    def texts(self, a):
        return " ".join(
            "".join(t.itertext()) for t in ET.fromstring(city.draw_city(a)).iter() if t.tag.endswith("text")
        )

    def test_numbers(self):
        a = activity(some, 2933)
        text = self.texts(a)
        self.assertIn(f"{a.year_total:,} contributions in a year", text)
        self.assertIn("Best day: 30", text)
        self.assertIn(f"{sum(1 for d in a.days if d.count)} active days", text)
        self.assertIn("67 to the next landmark", text)

    def test_no_activity(self):
        text = self.texts(activity(lambda d: 0))
        self.assertIn("500 to the next landmark", text)
        self.assertNotIn("Best day", text)
        self.assertNotIn("active day", text)

    def test_one_building_per_active_day(self):
        a = activity(some)
        with mock.patch.object(city, "_building", return_value="") as building:
            with mock.patch.object(city, "_tree", return_value="") as tree:
                city.draw_city(a)
        active = sum(1 for d in a.days if d.count)
        self.assertEqual((building.call_count, tree.call_count), (active, 371 - active))

    def test_buildings_stay_inside_the_picture(self):
        for best in (1, 124, 5000):
            for row in (city.BACK_ROW, city.FRONT_ROW):
                for x in (0, city.WIDTH - city.PLOT):
                    height = city.building_height(best, best, x, row)
                    self.assertGreaterEqual(project(x, row)[1] - height * ZOOM, 3.9)
                    self.assertLessEqual(height, city.TALLEST + 0.01)

    def test_traffic_has_limits(self):
        self.assertEqual(sum(city.traffic(activity(lambda d: 0))), 8 + 12)
        self.assertEqual(sum(city.traffic(activity(lambda d: 500))), 30 + 40)

    def test_bicycles_motorcycles_and_runners_never_overlap(self):
        for active in range(31):
            first = dt.date(2027, 1, 2) - dt.timedelta(days=active)
            svg = city.draw_city(activity(lambda d: 20 if d > first else 0))
            moving = re.findall(r"animation:((?:bk|mt|rn)\w+ \d+s -\d+s)", svg)
            self.assertGreaterEqual(len(moving), 5)
            self.assertEqual(len(moving), len(set(moving)), active)

    def test_every_moving_thing_has_its_motion(self):
        for a in (activity(some, 2933), activity(lambda d: 0), activity(lambda d: 99, 9000)):
            svg = city.draw_city(a)
            used = set(re.findall(r"animation:(\w+) ", svg))
            self.assertEqual(used - set(re.findall(r"@keyframes (\w+)", svg)), set())


class LandmarkTest(unittest.TestCase):
    def test_progress(self):
        cases = {
            0: (0, 0, 500),
            499: (0, 0, 1),
            2933: (5, 0, 67),
            3000: (6, 0, 500),
            4000: (8, 0, 500),
            4500: (8, 1, 500),
            7999: (8, 7, 1),
            8000: (8, 8, None),
            20000: (8, 8, None),
        }
        for total, expected in cases.items():
            self.assertEqual(landmarks.progress(total), expected, total)

    def test_every_stage_can_be_drawn(self):
        for total in range(0, 9000, 500):
            ET.fromstring(city.draw_city(activity(lambda d: 0, total)))

    def test_gold_leaves_no_other_color(self):
        gilded = landmarks.gild(landmarks.fountain(0, 0))
        self.assertNotIn("#2b7fd0", gilded)
        for r, g, b in re.findall(r'"#(..)(..)(..)"', gilded):
            self.assertTrue(int(r, 16) >= int(g, 16) >= int(b, 16))


class ThemeTest(unittest.TestCase):
    def parts(self, svg):
        """色と背景を除いた、絵の骨組み。"""
        return re.sub(r'#[0-9a-fA-F]{3,6}|<rect width="1280"[^>]*>', "", svg)

    def test_both_themes_tell_the_same_story(self):
        for count, total in ((some, 2933), (lambda d: 0, 0), (lambda d: 9, 5600), (lambda d: 1, 9000)):
            a = activity(count, total)
            night, paper = (ET.fromstring(city.draw_city(a, theme)) for theme in (NIGHT, PAPER))
            texts = [
                ["".join(t.itertext()) for t in svg.iter() if t.tag.endswith("text")]
                for svg in (night, paper)
            ]
            self.assertEqual(*texts)
            self.assertEqual(*(self.parts(snake.draw_snake(a, theme)) for theme in (NIGHT, PAPER)))

    def test_one_shadow_per_building_only_on_paper(self):
        a = activity(some)
        self.assertEqual(city._shadows(a, NIGHT), "")
        self.assertEqual(city._shadows(a, PAPER).count("z"), sum(1 for d in a.days if d.count))
        self.assertIn('clip-path="url(#pl)"', city._shadows(a, PAPER))
        self.assertEqual(city._shadows(activity(lambda d: 0), PAPER), "")

    def test_night_colors_are_left_alone(self):
        drawing = landmarks.ferris_wheel(0, 0)
        self.assertEqual(NIGHT.tint(drawing), drawing)
        self.assertNotEqual(PAPER.tint(drawing), drawing)

    def test_captions_are_readable(self):
        def light(color):
            values = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
            r, g, b = (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values)
            return 0.2126 * r + 0.7152 * g + 0.0722 * b

        for theme in (NIGHT, PAPER):
            for color in (theme.title, theme.text):
                for sky in theme.sky:
                    a, b = sorted((light(color), light(sky)))
                    self.assertGreaterEqual((b + 0.05) / (a + 0.05), 4.5)


class SnakeTest(unittest.TestCase):
    def test_eats_every_active_day_one_step_at_a_time(self):
        everything = {(w, d) for w in range(53) for d in range(7)}
        sparse = {(d.index // 7, d.index % 7) for d in activity(some).days if d.count}
        for cells in (set(), {(0, 0)}, {(52, 6), (0, 3)}, sparse, everything):
            path, eaten = snake.find_route(cells)
            self.assertEqual(set(eaten), cells)
            steps = {abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(path, path[1:])}
            self.assertEqual(steps, {1})
            self.assertTrue(all(0 <= y <= 6 for _, y in path))

    def test_drawing(self):
        for count in (some, lambda d: 0, lambda d: 1):
            a = activity(count)
            svg = snake.draw_snake(a)
            ET.fromstring(svg)
            self.assertEqual(svg.count('class="e"'), sum(1 for d in a.days if d.count))
            self.assertLess(float(re.search(r"animation:m ([\d.]+)s", svg)[1]), 31)


class Answer(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass


class FetchTest(unittest.TestCase):
    def github(self, request, timeout):
        body = json.loads(request.data)
        year = body["variables"].get("from", "")[:4]
        if year:
            found = {"contributionCalendar": {"totalContributions": {"2026": 1358, "2027": 64}[year]}}
        else:
            found = {"contributionYears": [2027, 2026], "contributionCalendar": calendar(some)}
        return Answer(json.dumps({"data": {"user": {"contributionsCollection": found}}}).encode())

    def run_program(self, folder, github):
        with (
            mock.patch("urllib.request.urlopen", github),
            mock.patch("time.sleep"),
            mock.patch.dict(os.environ, GITHUB_TOKEN="x"),
            mock.patch.object(sys, "argv", ["profile_art", "someone", folder]),
            contextlib.redirect_stdout(io.StringIO()) as printed,
        ):
            program.main()
        return printed.getvalue()

    def test_adds_up_every_year(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIn("全期間 1422 回", self.run_program(folder, self.github))
            self.assertEqual(
                sorted(os.listdir(folder)), ["city-light.svg", "city.svg", "snake-light.svg", "snake.svg"]
            )

    def test_retries_when_github_is_down_for_a_moment(self):
        failures = [urllib.error.URLError("down"), urllib.error.HTTPError("", 502, "", {}, None)]

        def github(request, timeout):
            if failures:
                raise failures.pop()
            return self.github(request, timeout)

        with tempfile.TemporaryDirectory() as folder:
            self.run_program(folder, github)
            self.assertEqual(len(os.listdir(folder)), 4)

    def test_writes_nothing_when_github_keeps_failing(self):
        answers = {
            "errors": lambda *_, **__: Answer(b'{"errors": [{"message": "no"}]}'),
            "no user": lambda *_, **__: Answer(b'{"data": {"user": null}}'),
            "down": mock.Mock(side_effect=urllib.error.URLError("down")),
        }
        for name, github in answers.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                with self.assertRaises((RuntimeError, OSError)):
                    self.run_program(folder, github)
                self.assertEqual(os.listdir(folder), [])


if __name__ == "__main__":
    unittest.main()

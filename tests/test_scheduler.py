import json, os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from observatory_scheduler.core import (chart_svg, demo_requests, fmt_offset,
                                        night_offset, parse_time, schedule)
from observatory_scheduler.web import PAGE

ROOT = os.path.join(os.path.dirname(__file__), "..")


def req(observer="Ana", target="M42", telescope="T1", start="20:00",
        end="21:00", priority=3):
    return {"observer": observer, "target": target, "telescope": telescope,
            "start": start, "end": end, "priority": priority}


class TestScheduler(unittest.TestCase):
    def test_demo(self):
        plan = schedule(demo_requests())
        self.assertEqual(plan["requested"], 11)
        self.assertEqual(plan["accepted_count"], 8)
        self.assertEqual(plan["rejected_count"], 3)
        self.assertEqual(plan["total_hours"], 13.5)
        self.assertEqual(plan["utilization_pct"], 37.5)
        self.assertEqual(plan["telescopes"],
                         ["Cassegrain 40cm", "Dobsonian 30cm", "Refractor 15cm"])

    def test_time_and_offsets(self):
        self.assertEqual(parse_time("18:00"), 1080)
        self.assertEqual(night_offset(parse_time("18:00")), 0)
        self.assertEqual(night_offset(parse_time("00:00")), 360)
        self.assertEqual(night_offset(parse_time("06:00")), 720)
        self.assertIsNone(night_offset(parse_time("12:00")))
        self.assertEqual(fmt_offset(0), "18:00")
        self.assertEqual(fmt_offset(720), "06:00")
        with self.assertRaises(ValueError):
            parse_time("25:00")
        with self.assertRaises(ValueError):
            parse_time("noon")

    def test_crossing_midnight(self):
        plan = schedule([req(start="23:30", end="01:30")])
        self.assertEqual(plan["accepted_count"], 1)
        self.assertEqual(plan["accepted"][0]["duration_min"], 120)
        self.assertEqual(plan["total_hours"], 2.0)

    def test_conflict_and_touching(self):
        plan = schedule([
            req(observer="Ana", start="20:00", end="22:00", priority=5),
            req(observer="Bruno", target="Jupiter", start="21:30",
                end="23:00", priority=3),
            req(observer="Carla", target="Saturn", start="22:00",
                end="23:30", priority=4),
        ])
        self.assertEqual(plan["accepted_count"], 2)  # touching 22:00 is fine
        self.assertEqual(plan["rejected"][0]["reason"], "conflict")
        self.assertEqual(plan["rejected"][0]["conflicts_with"]["observer"], "Ana")

    def test_greedy_priority_wins(self):
        plan = schedule([
            req(observer="Low", start="18:30", end="19:30", priority=2),
            req(observer="High", target="Cluster", start="19:00",
                end="20:30", priority=4),
        ])
        self.assertEqual([a["observer"] for a in plan["accepted"]], ["High"])
        self.assertEqual(plan["rejected"][0]["observer"], "Low")

    def test_same_time_different_telescopes(self):
        plan = schedule([req(telescope="T1"), req(observer="Bruno", telescope="T2")])
        self.assertEqual(plan["accepted_count"], 2)
        self.assertEqual(plan["utilization_pct"], round(100 * 120 / 1440, 1))

    def test_outside_window_and_invalid_duration(self):
        plan = schedule([
            req(observer="Early", start="17:00", end="18:30", priority=5),
            req(observer="Zero", start="21:00", end="21:00"),
            req(observer="Backwards", start="02:00", end="23:00"),
            req(observer="Dawn", start="05:00", end="06:00"),
        ])
        reasons = {r["observer"]: r["reason"] for r in plan["rejected"]}
        self.assertEqual(reasons["Early"], "outside_night_window")
        self.assertEqual(reasons["Zero"], "invalid_duration")
        self.assertEqual(reasons["Backwards"], "invalid_duration")
        self.assertEqual([a["observer"] for a in plan["accepted"]], ["Dawn"])

    def test_gaps_and_per_telescope(self):
        plan = schedule(demo_requests())
        cass = plan["per_telescope"]["Cassegrain 40cm"]
        self.assertEqual(cass["sessions"], 3)
        self.assertEqual(cass["minutes"], 360)
        self.assertEqual(cass["utilization_pct"], 50.0)
        self.assertEqual(cass["gaps"][0],
                         {"start": "18:00", "end": "20:00", "minutes": 120})
        self.assertEqual(cass["gaps"][-1],
                         {"start": "02:00", "end": "06:00", "minutes": 240})
        for info in plan["per_telescope"].values():
            self.assertEqual(info["minutes"] + info["free_minutes"], 720)
            self.assertEqual(sum(g["minutes"] for g in info["gaps"]),
                             info["free_minutes"])

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            schedule([])
        with self.assertRaises(ValueError):
            schedule([req(priority=9)])
        with self.assertRaises(ValueError):
            schedule([req(priority="high")])
        bad = req(); del bad["target"]
        with self.assertRaises(ValueError):
            schedule([bad])
        with self.assertRaises(ValueError):
            schedule([req(start="8pm")])

    def test_chart_deterministic(self):
        svg = chart_svg(demo_requests())
        self.assertEqual(svg, chart_svg(demo_requests()))
        self.assertIn("M42 Orion Nebula", svg)
        self.assertIn("#38bdf8", svg)
        self.assertIn("18:00", svg)
        self.assertIn("06:00", svg)

    def test_trilingual_page(self):
        for needle in ["en:{", "pt:{", "es:{", "localStorage", "ara1470-lang",
                       'data-lang="en"', 'data-lang="pt"', 'data-lang="es"']:
            self.assertIn(needle, PAGE)
        keys = ["title", "subtitle", "grid", "gridhint", "indicators",
                "sessions", "rejectedcount", "totalhours", "utilization",
                "acceptedlist", "rejectedlist", "gaps", "try", "tryhint",
                "run", "limits", "conflict", "outside", "invalid", "free",
                "priority", "hours", "ok", "err", "none"]
        for key in keys:
            self.assertEqual(len(re.findall(r"(?<![A-Za-z])" + key + r':"', PAGE)),
                             3, key)

    def test_readmes(self):
        for f in ["README.md", "README.pt-BR.md", "README.es.md"]:
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                txt = fh.read()
            for link in ["README.md", "README.pt-BR.md", "README.es.md",
                         "assets/demo.gif", "assets/print.png",
                         "assets/grafico.svg", "14700"]:
                self.assertIn(link, txt, f)

    def test_example_file(self):
        with open(os.path.join(ROOT, "exemplo/pedidos.json"), encoding="utf-8") as fh:
            plan = schedule(json.load(fh)["requests"])
        self.assertEqual(plan["accepted_count"], 8)
        self.assertEqual(plan["total_hours"], 13.5)


if __name__ == "__main__":
    unittest.main()

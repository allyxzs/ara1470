"""Core of ARA 1470 Observatory Scheduler.

Schedules telescope-time requests for one night (18:00-06:00) across one or
more telescopes. Requests may cross midnight. Allocation is greedy by
priority (5 = highest); a request that overlaps an already accepted session
on the same telescope is rejected with the reason and the conflicting
session. Pure standard library, offline, deterministic.
"""
from xml.sax.saxutils import escape

NIGHT_START = 18 * 60          # 18:00 in minutes of day
NIGHT_MINUTES = 12 * 60        # 18:00 -> 06:00
DATE = "2026-12-18"


def parse_time(value):
    """'HH:MM' -> minutes of day (0..1439). Raises ValueError if malformed."""
    if not isinstance(value, str):
        raise ValueError(f"bad time: {value!r}")
    parts = value.strip().split(":")
    if len(parts) != 2:
        raise ValueError(f"bad time: {value!r}")
    try:
        h, m = int(parts[0]), int(parts[1])
    except ValueError:
        raise ValueError(f"bad time: {value!r}") from None
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError(f"bad time: {value!r}")
    return h * 60 + m


def night_offset(minutes_of_day):
    """Minutes since 18:00 for a clock time inside the night, else None.

    18:00 -> 0, 23:59 -> 359, 00:00 -> 360, 05:59 -> 719, 06:00 -> 720
    (the closing edge, valid only as an end time).
    """
    if minutes_of_day >= NIGHT_START:
        return minutes_of_day - NIGHT_START
    if minutes_of_day <= 6 * 60:
        return minutes_of_day + 6 * 60
    return None


def fmt_offset(offset):
    """Offset minutes since 18:00 -> 'HH:MM' clock label."""
    total = (NIGHT_START + offset) % (24 * 60)
    return f"{total // 60:02d}:{total % 60:02d}"


def _validate(requests):
    if not isinstance(requests, list) or not requests:
        raise ValueError("no requests")
    for r in requests:
        if not isinstance(r, dict):
            raise ValueError("request must be an object")
        for field in ("observer", "target", "telescope", "start", "end"):
            if not r.get(field) or not isinstance(r[field], str):
                raise ValueError(f"request missing {field}")
        parse_time(r["start"])
        parse_time(r["end"])
        p = r.get("priority", 3)
        if isinstance(p, bool) or not isinstance(p, int) or not 1 <= p <= 5:
            raise ValueError(f"priority must be an integer 1..5: {p!r}")


def _gaps(sessions):
    """Free intervals inside the night window for one telescope."""
    gaps, cursor = [], 0
    for s in sorted(sessions, key=lambda x: x["start_offset_min"]):
        if s["start_offset_min"] > cursor:
            gaps.append({"start": fmt_offset(cursor),
                         "end": fmt_offset(s["start_offset_min"]),
                         "minutes": s["start_offset_min"] - cursor})
        cursor = max(cursor, s["end_offset_min"])
    if cursor < NIGHT_MINUTES:
        gaps.append({"start": fmt_offset(cursor), "end": "06:00",
                     "minutes": NIGHT_MINUTES - cursor})
    return gaps


def schedule(requests):
    """Greedy-by-priority allocation. Returns the full night plan dict."""
    _validate(requests)
    prepared, rejected = [], []
    for r in requests:
        item = {"observer": r["observer"], "target": r["target"],
                "telescope": r["telescope"], "start": r["start"],
                "end": r["end"], "priority": r.get("priority", 3)}
        s_off = night_offset(parse_time(r["start"]))
        e_off = night_offset(parse_time(r["end"]))
        # 06:00 is only a valid end edge, never a start.
        if s_off is None or s_off >= NIGHT_MINUTES or e_off is None:
            rejected.append({**item, "reason": "outside_night_window",
                             "conflicts_with": None})
            continue
        if e_off <= s_off:
            rejected.append({**item, "reason": "invalid_duration",
                             "conflicts_with": None})
            continue
        item["start_offset_min"] = s_off
        item["end_offset_min"] = e_off
        item["duration_min"] = e_off - s_off
        prepared.append(item)

    # Highest priority first; ties broken deterministically.
    order = sorted(prepared, key=lambda x: (-x["priority"],
                                            x["start_offset_min"],
                                            x["telescope"], x["observer"],
                                            x["target"]))
    accepted = []
    for item in order:
        clash = None
        for a in accepted:
            if (a["telescope"] == item["telescope"]
                    and item["start_offset_min"] < a["end_offset_min"]
                    and a["start_offset_min"] < item["end_offset_min"]):
                clash = a
                break
        if clash is None:
            accepted.append(item)
        else:
            rejected.append({
                "observer": item["observer"], "target": item["target"],
                "telescope": item["telescope"], "start": item["start"],
                "end": item["end"], "priority": item["priority"],
                "reason": "conflict",
                "conflicts_with": {"observer": clash["observer"],
                                   "target": clash["target"],
                                   "start": clash["start"],
                                   "end": clash["end"]}})

    accepted.sort(key=lambda x: (x["telescope"], x["start_offset_min"],
                                 x["observer"]))
    rejected.sort(key=lambda x: (-x["priority"], x["telescope"],
                                 x["observer"], x["target"]))
    telescopes = sorted({r["telescope"] for r in requests})
    per_telescope = {}
    for name in telescopes:
        mine = [a for a in accepted if a["telescope"] == name]
        minutes = sum(a["duration_min"] for a in mine)
        gaps = _gaps(mine)
        per_telescope[name] = {
            "sessions": len(mine),
            "minutes": minutes,
            "hours": round(minutes / 60, 2),
            "utilization_pct": round(100 * minutes / NIGHT_MINUTES, 1),
            "free_minutes": NIGHT_MINUTES - minutes,
            "gaps": gaps,
        }
    total_min = sum(a["duration_min"] for a in accepted)
    capacity = NIGHT_MINUTES * len(telescopes)
    return {
        "agent": "ara1470", "date": DATE,
        "window": {"start": "18:00", "end": "06:00", "minutes": NIGHT_MINUTES},
        "telescopes": telescopes,
        "requested": len(requests),
        "accepted": accepted,
        "rejected": rejected,
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
        "total_minutes": total_min,
        "total_hours": round(total_min / 60, 2),
        "utilization_pct": round(100 * total_min / capacity, 1) if capacity else 0.0,
        "per_telescope": per_telescope,
    }


def demo_requests():
    """Fixed fictional requests for the reference night 2026-12-18."""
    return [
        {"observer": "Ana Ribeiro", "target": "M42 Orion Nebula",
         "telescope": "Cassegrain 40cm", "start": "20:00", "end": "22:00", "priority": 5},
        {"observer": "Bruno Costa", "target": "Jupiter",
         "telescope": "Cassegrain 40cm", "start": "21:30", "end": "23:00", "priority": 3},
        {"observer": "Carla Nunes", "target": "Saturn",
         "telescope": "Cassegrain 40cm", "start": "22:00", "end": "23:30", "priority": 4},
        {"observer": "Diego Melo", "target": "Omega Centauri",
         "telescope": "Dobsonian 30cm", "start": "23:30", "end": "01:30", "priority": 5},
        {"observer": "Elisa Prado", "target": "Eta Carinae",
         "telescope": "Dobsonian 30cm", "start": "01:30", "end": "03:00", "priority": 3},
        {"observer": "Fabio Reis", "target": "Moon craters",
         "telescope": "Refractor 15cm", "start": "18:30", "end": "19:30", "priority": 2},
        {"observer": "Gabi Lopes", "target": "Double Cluster",
         "telescope": "Refractor 15cm", "start": "19:00", "end": "20:30", "priority": 4},
        {"observer": "Hugo Vaz", "target": "Andromeda Galaxy",
         "telescope": "Cassegrain 40cm", "start": "23:30", "end": "02:00", "priority": 4},
        {"observer": "Ines Duarte", "target": "Pleiades",
         "telescope": "Refractor 15cm", "start": "21:00", "end": "22:30", "priority": 3},
        {"observer": "Joao Serra", "target": "Venus before dawn",
         "telescope": "Dobsonian 30cm", "start": "05:00", "end": "06:00", "priority": 2},
        {"observer": "Karen Luz", "target": "Sunset planets",
         "telescope": "Refractor 15cm", "start": "17:00", "end": "18:30", "priority": 5},
    ]


def chart_svg(requests):
    """Deterministic night-grid SVG generated by the code itself."""
    plan = schedule(requests)
    telescopes = plan["telescopes"]
    left, width, top, row_h = 190, 640, 96, 64
    height = top + row_h * len(telescopes) + 56
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {height}" '
           f'role="img" aria-label="Night schedule grid 18:00 to 06:00">',
           f'<rect width="880" height="{height}" fill="#04101f"/>',
           '<text x="40" y="46" font-family="monospace" font-size="24" '
           'font-weight="700" fill="#eaf6ff">ARA 1470 — Night schedule grid '
           '(18:00–06:00)</text>']
    for hour in range(13):
        x = left + width * hour / 12
        out.append(f'<line x1="{x:.1f}" y1="{top - 14}" x2="{x:.1f}" '
                   f'y2="{top + row_h * len(telescopes)}" stroke="#1e3a52" '
                   f'stroke-width="1"/>')
        out.append(f'<text x="{x - 16:.1f}" y="{top - 22}" '
                   f'font-family="monospace" font-size="12" fill="#7dd3fc">'
                   f'{fmt_offset(hour * 60)}</text>')
    for i, name in enumerate(telescopes):
        y = top + i * row_h
        out.append(f'<text x="40" y="{y + 34}" font-family="monospace" '
                   f'font-size="14" fill="#bae6fd">{escape(name)}</text>')
        out.append(f'<rect x="{left}" y="{y + 8}" width="{width}" height="42" '
                   f'rx="10" fill="#0a2238"/>')
        for a in plan["accepted"]:
            if a["telescope"] != name:
                continue
            x = left + width * a["start_offset_min"] / NIGHT_MINUTES
            w = max(6.0, width * a["duration_min"] / NIGHT_MINUTES)
            out.append(f'<rect x="{x:.1f}" y="{y + 12}" width="{w:.1f}" '
                       f'height="34" rx="8" fill="#38bdf8" fill-opacity="0.85"/>')
            out.append(f'<text x="{x + 6:.1f}" y="{y + 34}" '
                       f'font-family="monospace" font-size="11" '
                       f'fill="#04101f">{escape(a["target"])}</text>')
    out.append(f'<text x="40" y="{height - 18}" font-family="monospace" '
               f'font-size="13" fill="#7dd3fc">{plan["accepted_count"]} sessions'
               f' · {plan["total_hours"]} h · utilization '
               f'{plan["utilization_pct"]}% · {plan["rejected_count"]} rejected'
               f'</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"

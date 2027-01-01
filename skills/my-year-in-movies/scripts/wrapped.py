#!/usr/bin/env python3
"""Reconcile a film diary with theater tickets and compute year-in-review stats.

python3 -I wrapped.py --year 2026 --out work [--letterboxd export.zip|folder] [--diary watches.csv ...] [--tickets tickets.csv]
    [--tags tags.csv] [--scale 10] [--dates mdy|dmy] [--decisions decisions.json] [--previous last_years_stats.json]

--diary reads any list of films with a title column: an IMDb ratings export, Trakt or streaming history, a spreadsheet or a typed list.
Dates may be exact, month only (2026-07) or blank. Extra columns (genre, director, runtime, with...) become countable groups.

Writes work/issues.md (things to ask the person) and work/stats.json. Standard library only.
"""
import argparse, csv, datetime as dt, difflib, io, json, pathlib, re, statistics, unicodedata, zipfile
from collections import Counter, defaultdict

FORMAT_WORDS = r"\b(imax|dolby( cinema)?|cinexl|xd|rpx|screenx|4dx|3d|35mm|70mm|4k|early access|remastered|restored|unrated|director'?s cut|re-?release|double feature|fan event|sing-?along|dubbed|subbed|subtitled|\d+(st|nd|rd|th) anniversary)\b"
THEATER_WORDS = r"theat(er|re)|cinema|imax|dolby|35 ?mm|70 ?mm|screening|big screen"

def norm(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower().replace("&", " and ")
    t = re.sub(FORMAT_WORDS, " ", t)
    t = re.sub(r"\((19|20)\d\d\)", " ", t)
    return " ".join(re.sub(r"[^a-z0-9]+", " ", t).split())

def read_export(path, name):
    """Read a top-level CSV from a Letterboxd zip or folder; ignores deleted/ and orphaned/ copies."""
    p = pathlib.Path(path)
    if p.is_file():
        with zipfile.ZipFile(p) as z:
            hits = [n for n in z.namelist() if pathlib.PurePosixPath(n).name == name and not re.search(r"(^|/)(deleted|orphaned|likes|lists)/", n)]
            text = z.read(min(hits, key=len)).decode("utf-8-sig") if hits else ""
    else:
        f = p / name
        text = f.read_text(encoding="utf-8-sig") if f.exists() else ""
    return list(csv.DictReader(io.StringIO(text)))

def load_watches(path):
    out = []
    for r in read_export(path, "diary.csv"):
        d = r.get("Watched Date") or r.get("Date") or ""
        if re.fullmatch(r"\d{4}-\d\d-\d\d", d):
            out.append(dict(date=d, title=r["Name"], year=int(r["Year"]) if r.get("Year") else None,
                            rating=float(r["Rating"]) if r.get("Rating") else None, rewatch=r.get("Rewatch") == "Yes"))
    return out

NAMES = dict(date="date watcheddate watchedat datewatched daterated lastwatched", title="title name film movie", year="year releaseyear", rating="rating yourrating stars score myrating", rewatch="rewatch rewatched",
             genre="genre genres", director="director directors", runtime="runtime runtimemins runtimemin minutes duration", country="country countries", language="language languages", type="type titletype", with_="with who company watchedwith", where="where service platform source", review="review comment notes")
FIELD = {alias: k.rstrip("_") for k, v in NAMES.items() for alias in v.split()}

def day(x, order, where):
    """An exact date, a month (2026-07), a year, or "" if unknown."""
    x = (x or "").strip()
    if not x or re.fullmatch(r"\d{4}(-\d\d)?", x): return x
    if re.match(r"\d{4}-\d\d-\d\d", x): return x[:10]
    m = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{2}|\d{4})", x)
    if not m: raise SystemExit(f"{where}: can't read date {x!r}; use 2026-07-04, 2026-07 or leave it blank")
    if not order: raise SystemExit(f"{where}: {x!r} could be day first or month first; add --dates mdy or --dates dmy")
    a, b, y = int(m[1]), int(m[2]), int(m[3]) + (2000 if len(m[3]) == 2 else 0)
    try: return dt.date(y, *((a, b) if order == "mdy" else (b, a))).isoformat()
    except ValueError: raise SystemExit(f"{where}: {x!r} is not a real date as {order}")

def load_list(path, year, scale, order):
    out = []
    for i, r in enumerate(csv.DictReader(open(path, encoding="utf-8-sig")), 2):
        v, where = {}, f"{pathlib.Path(path).name} line {i}"
        for k, x in r.items():
            key = re.sub(r"[^a-z]", "", (k or "").lower())
            if key and isinstance(x, str) and x.strip(): v.setdefault(FIELD.get(key, (k or "").strip().lower()), x.strip())
        if not v.get("title"): continue
        d = day(v.get("date"), order, where)
        try: n = float(v["rating"].replace(",", ".")) * 5 / scale if v.get("rating") else None
        except ValueError: raise SystemExit(f"{where}: rating {v['rating']!r} is not a number")
        if n is not None and not 0 <= n <= 5: raise SystemExit(f"{where}: rating {v['rating']} doesn't fit a {scale:g}-point scale; set --scale")
        y = re.search(r"(18|19|20)\d\d", v.get("year", ""))
        out.append(dict(date=d or str(year), title=v["title"], year=int(y[0]) if y else None, rating=round(n * 2) / 2 if n else None,
                        rewatch=v.get("rewatch", "").lower() in ("yes", "y", "true", "1", "x"), tags={k: x for k, x in v.items() if k not in ("date", "title", "year", "rating", "rewatch", "review")}))
    return out

def load_tags(path):
    out = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        r = {FIELD.get(re.sub(r"[^a-z]", "", (k or "").lower()), (k or "").strip().lower()): (v or "").strip() for k, v in r.items() if k and isinstance(v, str)}
        if r.get("title"): out[(norm(r["title"]), r.get("year", ""))] = {k: v for k, v in r.items() if k not in ("title", "year") and v}
    return out

def tagged(w, tags): return {**w.get("tags", {}), **(tags.get((norm(w["title"]), str(w["year"] or ""))) or tags.get((norm(w["title"]), "")) or {})}

SKIP = {"const", "id", "url", "position", "original title", "num votes", "release date", "imdb rating", "created", "modified", "description"}

def tag_groups(ws, tags):
    """Count watches, titles and average rating for every value of every tag. Separate several values with ; or ,"""
    got, mins, unknown = defaultdict(lambda: defaultdict(list)), 0, 0
    for w in ws:
        g = tagged(w, tags); m = re.match(r"\d+", g.pop("runtime", "") or "")
        if m: mins += int(m[0])
        else: unknown += 1
        for k, v in g.items():
            if k in SKIP or re.match(r"https?:", v): continue
            for x in {x.strip() for x in re.split(r";" if ";" in v else r",", v) if x.strip()}: got[k][x].append(w)
    table = {k: sorted(([x, len(l), len({(norm(w["title"]), w["year"]) for w in l}), mean([w["rating"] for w in l if w["rating"]])] for x, l in v.items()), key=lambda x: (-x[1], x[0]))[:60] for k, v in got.items()}
    return {k: v for k, v in table.items() if v[0][1] > 1 or len(v) <= 12}, dict(hours=round(mins / 60, 1), watches_without_runtime=unknown) if mins else None

def load_tickets(path):
    out = []
    for i, r in enumerate(csv.DictReader(open(path, encoding="utf-8-sig")), 2):
        r = {(k or "").strip().lower(): (v or "").strip() for k, v in r.items() if k}
        if not r.get("title"): continue
        t = r.get("time", "")
        m = re.fullmatch(r"(\d{1,2})(?::(\d\d))?\s*([ap]m)?", t.lower())
        if t and not (m and (m[2] or m[3])): raise SystemExit(f"tickets.csv line {i}: can't read time {t!r}; use 19:00 or 7:00pm")
        if m:
            h = int(m[1]) % 12 + (12 if m[3] == "pm" else 0) if m[3] else int(m[1])
            t = f"{h:02d}:{m[2] or '00'}"
        d = r.get("date", "")
        if d and not re.fullmatch(r"\d{4}-\d\d-\d\d", d): raise SystemExit(f"tickets.csv line {i}: date must be YYYY-MM-DD, got {d!r}")
        n = r.get("seats", "")
        out.append(dict(date=d, time=t, title=r["title"], theater=r.get("theater", ""), format=r.get("format", ""),
                        seats=int(n) if n.isdigit() else None, seat=r.get("seat", ""), source=r.get("source", "")))
    return out

def hit(row, rules):
    return any(norm(x["title"]) == norm(row["title"]) and x.get("date", row["date"]) == row["date"] and x.get("time", row.get("time")) == row.get("time") for x in rules)

def shift(d, n): return (dt.date.fromisoformat(d) + dt.timedelta(n)).isoformat()

def find_watch(t, by_day):
    """Same title that day, or the day either side (late shows get logged both ways)."""
    want = norm(t["title"])
    for n in (0, 1, -1):
        for w in by_day.get(shift(t["date"], n), []):
            if norm(w["title"]) == want: return w
    part = []
    for w in by_day.get(t["date"], []):
        short, long = sorted((norm(w["title"]), want), key=len)
        if len(short) >= 5 and f" {short} " in f" {long} ": part.append((len(short), w))
    return max(part, key=lambda x: x[0])[1] if part else None

def streak(days):
    best, run, end = (1, days[0]) if days else (0, None), 1, None
    for a, b in zip(days, days[1:]):
        run = run + 1 if (b - a).days == 1 else 1
        if run > best[0]: best = (run, b)
    return dict(days=best[0], start=str(best[1] - dt.timedelta(best[0] - 1)), end=str(best[1])) if days else None

def mean(x): return round(statistics.mean(x), 3) if x else None

def exact(ws): return [w for w in ws if len(w["date"]) == 10]

def summarize(every):
    ws, known = every, exact(every)
    r = [w["rating"] for w in ws if w["rating"]]
    days = sorted({dt.date.fromisoformat(w["date"]) for w in known})
    per = Counter(w["date"] for w in known)
    years = [w["year"] for w in ws if w["year"]]
    return dict(watches=len(ws), titles=len({(norm(w["title"]), w["year"]) for w in ws}), days=len(days), rewatches=sum(w["rewatch"] for w in ws),
        average=mean(r), rated=len(r), five_stars=[w["title"] for w in ws if w["rating"] == 5], five_star_rewatches=sum(w["rating"] == 5 and w["rewatch"] for w in ws),
        histogram=sorted(Counter(r).items()), by_month=[sum(w["date"][5:7] == f"{m:02d}" for w in ws) for m in range(1, 13)],
        without_exact_day=len(ws) - len(known), by_weekday=[sum(dt.date.fromisoformat(w["date"]).weekday() == d for w in known) for d in range(7)],
        multi_film_days=sum(n > 1 for n in per.values()), busiest_days=per.most_common(3), streak=streak(days),
        median_release_year=statistics.median(years) if years else None, decades=sorted(Counter(y // 10 * 10 for y in years).items()),
        decade_average={k: mean([w["rating"] for w in ws if w["rating"] and w["year"] and w["year"] // 10 * 10 == k]) for k in sorted({y // 10 * 10 for y in years})},
        repeats=[[f"{t} ({y})" if y else t, n] for (t, y), n in Counter((w["title"], w["year"]) for w in ws).most_common(12) if n > 1],
        **{k: {x: v for x, v in known[i].items() if x not in ("tags", "trip")} if known else None for k, i in (("first", 0), ("last", -1))})

def main():
    ap = argparse.ArgumentParser(); a = ap.add_argument
    a("--year", type=int, required=True); a("--out", required=True); a("--letterboxd"); a("--tickets"); a("--decisions"); a("--previous"); a("--diary", action="append", default=[]); a("--tags"); a("--scale", type=float, default=5); a("--dates", choices=("mdy", "dmy"))
    o = ap.parse_args()
    if not (o.letterboxd or o.tickets or o.diary): ap.error("give at least one of --letterboxd, --diary or --tickets")
    Y = str(o.year)
    dec = json.load(open(o.decisions)) if o.decisions else {}
    every = load_watches(o.letterboxd) if o.letterboxd else []
    for path in o.diary:
        have = {(norm(w["title"]), w["date"]) for w in every if len(w["date"]) == 10}
        every += [w for w in load_list(path, o.year, o.scale, o.dates) if (norm(w["title"]), w["date"]) not in have]
    tags = load_tags(o.tags) if o.tags else {}
    watches = [w for w in every if w["date"][:4] == Y and not hit(w, dec.get("drop_watches", []))]
    for w in dec.get("add_watches", []):
        watches.append(dict(date=w["date"], title=w["title"], year=w.get("year"), rating=w.get("rating"), rewatch=bool(w.get("rewatch"))))
    for w in watches:
        if hit(w, dec.get("not_rewatches", [])): w["rewatch"] = False
    raw = load_tickets(o.tickets) if o.tickets else []
    alias = {norm(k): v for k, v in dec.get("aliases", {}).items()}
    for t in raw: t["title"] = alias.get(norm(t["title"]), t["title"])
    undated = [t for t in raw if not t["date"] and not hit(t, dec.get("drop_tickets", []))]
    tickets = [t for t in raw if t["date"][:4] == Y and not hit(t, dec.get("drop_tickets", []))]
    ask = defaultdict(list)

    groups = defaultdict(list)
    for t in tickets: groups[(t["date"], norm(t["title"]))].append(t)
    trips = []
    for k, g in groups.items():
        g.sort(key=lambda t: (not t["time"], not t["theater"]))
        trips.append(g[0])
        if len(g) > 1 and not hit(g[0], dec.get("reviewed", [])):
            ask["Same film, same day, more than one ticket (counted once)"].append(f"{k[0]} {g[0]['title']}: " + ", ".join(f"{t['time'] or 'no time'} {t['theater']}".strip() for t in g))
    trips.sort(key=lambda t: (t["date"], t["time"]))
    for t in undated: ask["Ticket with no date (not counted)"].append(f"{t['title']} {t['theater']}")

    if every:
        by_day = defaultdict(list)
        for w in exact(watches): by_day[w["date"]].append(w)
        used = set()
        for t in trips:
            w = find_watch(t, by_day)
            t["matched"] = bool(w)
            if w: used.add(id(w)); w["trip"] = True; t["title"] = w["title"]; continue
            near = [x for x in watches if norm(x["title"]) == norm(t["title"])]
            same = by_day.get(t["date"], []); guess = difflib.get_close_matches(norm(t["title"]), [norm(x["title"]) for x in same], 1, .55)
            hint = f" (logged on {', '.join(x['date'] for x in near)})" if near else f" (maybe the same as {next(x['title'] for x in same if norm(x['title']) == guess[0])}; if so add an alias)" if guess else " (never logged)"
            if not hit(t, dec.get("reviewed", [])): ask["Ticket with no diary entry that day: went, skipped, or forgot to log?"].append(f"{t['date']} {t['time']} {t['title']}, {t['theater']}{hint}")
        for w in watches:
            if w["rating"] is None and any(x["rating"] for x in watches) and not hit(w, dec.get("reviewed", [])):
                later = [x for x in watches if x["title"] == w["title"] and x["date"] > w["date"] and x["rating"] is not None]
                ask["Logged with no rating: finished, or gave up?"].append(f"{w['date']} {w['title']}" + (f", then rated on {later[0]['date']}" if later else ""))
        rev = {(r["Name"], r.get("Watched Date")): r.get("Review", "") for r in (read_export(o.letterboxd, "reviews.csv") if o.letterboxd else [])}
        if trips:
            for w in watches:
                if id(w) in used or hit(w, dec.get("reviewed", [])): continue
                text = rev.get((w["title"], w["date"]), "")
                if re.search(THEATER_WORDS, text, re.I): ask["Review mentions a theater but there is no ticket"].append(f"{w['date']} {w['title']}")
                elif w["year"] and w["year"] >= o.year - 1: ask["New release with no ticket: at home, or another account?"].append(f"{w['date']} {w['title']}")
    if trips:
        src = defaultdict(list)
        for t in trips: src[t["source"] or t["theater"]].append(t["date"])
        for s, d in sorted(src.items()): ask["Coverage: a late first date can mean the app hides older history"].append(f"{s or 'unknown source'}: {len(d)} trips, {min(d)} to {max(d)}")

    watches.sort(key=lambda w: w["date"] if len(w["date"]) > 4 else w["date"] + "-99")
    S = dict(year=o.year, diary=summarize(watches) if watches else None)
    cal = {w["date"]: "home" for w in exact(watches)}; cal.update({t["date"]: "theater" for t in trips}); S["calendar"] = cal
    if trips:
        timed = [t for t in trips if t["time"]]
        solo = [t for t in trips if t["seats"]]
        # shows after midnight belong to the end of the night, so 00:30 counts as later than 23:15
        late = lambda t: (int(t["time"][:2]) + (24 if int(t["time"][:2]) < 5 else 0), t["time"][3:])
        S["theater"] = dict(trips=len(trips), by_theater=Counter(t["theater"] or "Unknown" for t in trips).most_common(), by_format=Counter(t["format"] for t in trips if t["format"]).most_common(),
            by_month=[sum(int(t["date"][5:7]) == m for t in trips) for m in range(1, 13)], by_weekday=[sum(dt.date.fromisoformat(t["date"]).weekday() == d for t in trips) for d in range(7)],
            streak=streak(sorted({dt.date.fromisoformat(t["date"]) for t in trips})), with_time=len(timed),
            showtimes=[[dt.date.fromisoformat(t["date"]).weekday(), round(late(t)[0] + int(t["time"][3:]) / 60, 2)] for t in timed],
            latest={k: max(timed, key=late)[k] for k in ("date", "time", "title")} if timed else None, ten_or_later=sum(late(t)[0] >= 22 for t in timed),
            party_known=len(solo), solo=sum(t["seats"] == 1 for t in solo), with_company=[[t["date"], t["title"], t["seats"], t["format"]] for t in solo if t["seats"] > 1],
            seats=Counter(t["seat"] for t in trips if t["seat"]).most_common(), trips_list=[{k: t[k] for k in ("date", "time", "title", "theater", "format", "seats", "seat")} for t in trips])
        if watches:
            S["theater"]["average_rating"] = mean([w["rating"] for w in watches if w.get("trip") and w["rating"]])
            S["theater"]["average_rating_elsewhere"] = mean([w["rating"] for w in watches if not w.get("trip") and w["rating"]])
    if watches:
        S["groups"], S["runtime"] = tag_groups(watches, tags)
        S["watch_list"] = [[w["date"], w["title"], w["year"], w["rating"]] for w in watches]
    if o.previous:
        p = json.load(open(o.previous))
        if p.get("year") != o.year - 1: raise SystemExit(f"--previous is for {p.get('year')}, expected {o.year - 1}")
        S["previous_wrapped"] = dict(note="Corrected full-year figures from last year's Wrapped", diary=p.get("diary"), theater={k: v for k, v in (p.get("theater") or {}).items() if k != "trips_list"})
    prev = [w for w in every if w["date"][:4] == str(o.year - 1)]
    if prev and exact(watches):
        end = max(exact(watches)[-1]["date"], max((t["date"] for t in trips), default=""))[5:]
        prev = sorted((w for w in prev if w["date"][5:] <= end), key=lambda w: w["date"])
        if prev:
            old, new = ({(w["title"], w["year"]): w["rating"] for w in x if w["rating"]} for x in (prev, watches))
            S["last_year"] = dict(through=end, note="Raw diary: no drops applied, and logging may have started mid-year", **summarize(prev))
            S["changed_ratings"] = sorted(([k[0], old[k], new[k]] for k in old if k in new and old[k] != new[k]), key=lambda x: x[1] - x[2])
    out = pathlib.Path(o.out); out.mkdir(parents=True, exist_ok=True)
    (out / "stats.json").write_text(json.dumps(S, ensure_ascii=False, indent=1))
    md = "\n\n".join(f"## {h}\n" + "\n".join("- " + x for x in v) for h, v in ask.items()) or "Nothing to ask."
    (out / "issues.md").write_text(f"# Check with the person ({Y})\n\n{md}\n")
    print(f"{len(watches)} watches, {len(trips)} theater trips"); print({h: len(v) for h, v in ask.items()})

if __name__ == "__main__": main()

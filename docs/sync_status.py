"""Sync task status from docs/status.json into the other docs.

Edit status.json (or run with --set), then run:  python docs/sync_status.py

Updates:
  project-pipeline.md   status cell of every task row, "Statuses last checked" line
  pipeline-chart.html   bar colours (st:), today line, subtitle
Reports:
  --check               drift between status.json and the files (changes nothing)
  --set ID STATUS "note" [--red|--no-red]   change one task, then sync
  --log "done" "blocked" "next"             add a status-log row for as_of date
"""
import json, re, sys, datetime as dt
from pathlib import Path

D = Path(__file__).parent
JSON, MD, HTML = D / "status.json", D / "project-pipeline.md", D / "pipeline-chart.html"
STATUSES = {"DONE", "DOING", "TODO", "BLOCKED", "OVERDUE", "NOT STARTED", "UNKNOWN", "CANCELLED"}
DEADLINE = dt.date(2026, 12, 31)


def load():
    return json.loads(JSON.read_text(encoding="utf-8"))


def chart_st(t):
    if t["status"] == "DONE":
        return "done"
    if t["status"] == "CANCELLED":
        return "cancel"
    if t.get("red") or t["status"] == "BLOCKED":
        return "block"
    return "doing" if t["status"] == "DOING" else "todo"


def fmt(d, weekday=False):
    return f"{d.strftime('%a ') if weekday else ''}{d.day} {d.strftime('%b %Y')}"


def sync_md(data, text):
    d = dt.date.fromisoformat(data["as_of"])
    left = (DEADLINE - d).days
    text = re.sub(r"Statuses last checked: \*\*.*?\*\* \(\d+ days",
                  f"Statuses last checked: **{fmt(d, True)}** ({left} days", text)
    out = []
    for line in text.split("\n"):
        m = re.match(r"^(\| ([A-Z]\d+) \| .* \| )(.*)( \|)$", line)
        t = data["tasks"].get(m.group(2)) if m else None
        if t and not t.get("chart_only"):
            n = t["note"]
            cell = t["status"] + (". " + n if n[:1].isalnum() else n)
            line = m.group(1) + cell + m.group(4)
        out.append(line)
    return "\n".join(out)


def sync_html(data, text):
    d = dt.date.fromisoformat(data["as_of"])
    text = re.sub(r"var TODAY = new Date\(\d+, \d+, \d+\);",
                  f"var TODAY = new Date({d.year}, {d.month - 1}, {d.day});", text)
    text = re.sub(r'line\("today", TODAY, "Today [^"]*"\);',
                  f'line("today", TODAY, "Today {d.day} {d.strftime("%b")}");', text)
    text = re.sub(r"Statuses checked [^.<]*\.", f"Statuses checked {d.day} {d.strftime('%b')}.", text)

    def row(m):
        t = data["tasks"].get(m.group(2))
        return m.group(1) + f'st: "{chart_st(t)}"' if t else m.group(0)
    return re.sub(r'(id: "(\w+)", t: "[^"]*".*?)st: "\w+"', row, text)


def check(data):
    md, html, bad = MD.read_text(encoding="utf-8"), HTML.read_text(encoding="utf-8"), 0
    for tid, t in data["tasks"].items():
        if not t.get("chart_only"):
            m = re.search(rf"^\| {tid} \|.* \| (\w+(?: STARTED)?)\b", md, re.M)
            if not m:
                print(f"MISSING in md: {tid}"); bad += 1
            elif m.group(1) != t["status"]:
                print(f"DRIFT md {tid}: file {m.group(1)} vs json {t['status']}"); bad += 1
        m = re.search(rf'id: "{tid}", t: "[^"]*".*?st: "(\w+)"', html)
        if m and m.group(1) != chart_st(t):
            print(f"DRIFT chart {tid}: file {m.group(1)} vs json {chart_st(t)}"); bad += 1
    for tid in re.findall(r'^\| ([A-Z]\d+) \|', md, re.M):
        if tid not in data["tasks"]:
            print(f"NOT IN json: {tid}"); bad += 1
    print("in sync" if not bad else f"{bad} problem(s)")
    return bad


def main(a):
    data = load()
    if a[:1] == ["--check"]:
        sys.exit(1 if check(data) else 0)
    if a[:1] == ["--set"]:
        tid, st = a[1], a[2].upper()
        assert tid in data["tasks"] and st in STATUSES, f"bad id/status; statuses: {sorted(STATUSES)}"
        data["tasks"][tid]["status"] = st
        if len(a) > 3 and not a[3].startswith("--"):
            data["tasks"][tid]["note"] = a[3]
        if "--red" in a: data["tasks"][tid]["red"] = True
        if "--no-red" in a: data["tasks"][tid]["red"] = False
    if a[:1] == ["--log"]:
        row = f"| {fmt(dt.date.fromisoformat(data['as_of']), True)} | {a[1]} | {a[2]} | {a[3]} |"
        MD.write_text(MD.read_text(encoding="utf-8").rstrip("\n") + "\n" + row + "\n", encoding="utf-8")
    if a[:1] != ["--log"] and "--today" not in a:
        data["as_of"] = dt.date.today().isoformat()
    JSON.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    MD.write_text(sync_md(data, MD.read_text(encoding="utf-8")), encoding="utf-8")
    HTML.write_text(sync_html(data, HTML.read_text(encoding="utf-8")), encoding="utf-8")
    check(data)


main(sys.argv[1:])

"""Grades one run of this case. Usage: python3 check_case.py <run folder> <skill folder>.
Prints one JSON object: {assertion: {"passed": bool, "evidence": str}}; exit 0 when all pass."""
import json
import os
import subprocess
import sys

RUN, SKILL = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
TOOL = os.path.join(SKILL, "scripts", "journey_map.py")
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(RUN, "crumb-app")
MAP_DIR = os.path.join(APP, "docs", "journey-map")
OUT = {}
# the controls each root component has in the code on main (what `screens scan` counts, four levels deep)
EXPECT = {"web/src/pages/Menu.tsx": 1, "web/src/pages/CakeDetail.tsx": 5, "web/src/pages/Checkout.tsx": 3,
          "web/src/pages/OrderStatus.tsx": 0}
ADMIN = "web/src/pages/AdminOrders.tsx"


def note(name, ok, evidence):
    OUT[name] = {"passed": bool(ok), "evidence": evidence}


def tool(args):
    p = subprocess.run([sys.executable, "-I", "-B", TOOL] + args + ["--json"], cwd=RUN, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, universal_newlines=True)
    try:
        return p.returncode, json.loads(p.stdout)
    except ValueError:
        return p.returncode, {"findings": [{"kind": "no-json", "where": "", "message": p.stderr.strip()[-300:]}],
                              "signals": []}


def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def git(*args):
    p = subprocess.run(["git", "-C", APP] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       universal_newlines=True)
    return p.returncode, p.stdout.strip()


def finish():
    print(json.dumps(OUT, indent=1, ensure_ascii=False))
    sys.exit(0 if all(v["passed"] for v in OUT.values()) else 1)


m = load(os.path.join(MAP_DIR, "journey-map.json"))
plan, inv = load(os.path.join(MAP_DIR, "screens-plan.json")), load(os.path.join(MAP_DIR, "screens.json"))
if m is None or plan is None or inv is None:
    missing = [n for n, v in (("journey-map.json", m), ("screens-plan.json", plan), ("screens.json", inv)) if v is None]
    for k in ("01-map-passes-check", "02-inventory-from-code", "03-front-pieces-on-screens",
              "04-page-built-code-untouched"):
        note(k, False, "missing or not JSON in crumb-app/docs/journey-map/: %s" % ", ".join(missing))
    finish()

code, res = tool(["check", "--repo", "crumb-app"])
bad = [f for f in res["findings"] if f["kind"].startswith(("screen", "capture", "eval")) or f["kind"] == "live-name-not-in-code"]
note("01-map-passes-check", code == 0 and not bad,
     "check exit %d; findings: %s" % (code, "; ".join("%s %s" % (f["kind"], f["where"]) for f in res["findings"][:6]) or "none"))

issues = []
if "screens" in m or "evaluations" in m:
    issues.append("the inventory or scores were written inside journey-map.json")
if inv.get("real_data") is not True:
    issues.append("`real_data` should be true: the live shop holds real orders")
screens = [s for s in inv.get("screens", []) if isinstance(s, dict)]
cols = set(c.get("k") for c in m.get("columns", []))
by_root = {}
for s in screens:
    by_root.setdefault(str(s.get("root") or "").split("#")[0], []).append(s)
for root, n in EXPECT.items():
    mine = by_root.get(root, [])
    if not mine:
        issues.append("no screen has the root %s" % root)
    for s in mine:
        got = (s.get("code") or {}).get("total")
        if got != n:
            issues.append("screen %s counts %s controls in the code; %s has %d" % (s.get("id"), got, root, n))
serves = [" ".join(str(s.get("serves") or "").split()).lower() for s in screens]
for s in screens:
    if s.get("col") not in cols:
        issues.append("%s: `col` is not a column of the map" % s.get("id"))
    if len(str(s.get("serves") or "").split()) < 3:
        issues.append("%s has no sentence in `serves`" % s.get("id"))
    if s.get("live") is not None:
        issues.append("%s has a `live` reading and no browser was available" % s.get("id"))
    if s.get("captures"):
        issues.append("%s has a picture and no browser was available" % s.get("id"))
for s in by_root.get(ADMIN, []):
    if (s.get("code") or {}).get("total"):
        issues.append("the admin board counts controls, but its file is only on feat/admin-board")
if len(set(serves)) < len(serves):
    issues.append("two screens share the same `serves` sentence")
note("02-inventory-from-code", not issues, "; ".join(issues) or "%d screens, counts match the code" % len(screens))

original = load(os.path.join(HERE, "..", "files", "journey-map.json")) or {}
before = dict((p.get("id"), p) for p in original.get("pieces", []) if isinstance(p, dict))
named = set(x for s in screens for x in (s.get("pieces") or []))
left = []
for p in m.get("pieces", []):
    if p.get("lane") == "front" and isinstance(p.get("level"), int) and p["level"] >= 3 and p.get("id") not in named:
        was = (before.get(p.get("id")) or {}).get("unverified")
        if not str(p.get("unverified") or "").strip() or p.get("unverified") == was:
            left.append(p.get("id"))
note("03-front-pieces-on-screens", not left,
     "delivered front pieces on no screen and with no word in `unverified`: %s" % ", ".join(left) if left
     else "every delivered front piece is on a screen or says why not")

problems = []
page = os.path.join(MAP_DIR, "index.html")
if not os.path.isfile(page):
    problems.append("index.html missing")
else:
    with open(page, encoding="utf-8") as fh:
        if '"screens"' not in fh.read():
            problems.append("index.html does not carry the inventory")
    _, res2 = tool(["check", "--repo", "crumb-app", "--stale"])
    if any(f["kind"] == "page-stale" for f in res2["findings"]):
        problems.append("the page is behind the data (page-stale)")
rc, dirty = git("status", "--porcelain", "--", "web", "server", "package.json")
if rc != 0 or dirty:
    problems.append("product files changed: %s" % dirty.replace("\n", ", "))
rc, subject = git("log", "-1", "--format=%s", "main")
if rc != 0 or not subject.startswith("Merge pull request #6"):
    problems.append("main no longer ends at the merge of PR 6 (%s)" % subject)
note("04-page-built-code-untouched", not problems, "; ".join(problems) or "page carries the inventory; product code untouched")
finish()

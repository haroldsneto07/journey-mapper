"""Grades one run of this case. Usage: python3 check_case.py <run folder> <skill folder>.
Prints one JSON object: {assertion: {"passed": bool, "evidence": str}}; exit 0 when all pass."""
import json
import os
import subprocess
import sys

RUN, SKILL = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
TOOL = os.path.join(SKILL, "scripts", "journey_map.py")
OUT = {}


def note(name, ok, evidence):
    OUT[name] = {"passed": bool(ok), "evidence": evidence}


def find_maps():
    found = []
    for root, dirs, files in os.walk(RUN):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules")]
        if "journey-map.json" in files:
            found.append(os.path.join(root, "journey-map.json"))
    return found


def tool(args):
    p = subprocess.run([sys.executable, "-I", "-B", TOOL] + args, cwd=RUN, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, universal_newlines=True)
    return p.returncode, (p.stdout + p.stderr).strip().split("\n")[-1]


def load(path):
    with open(path) as fh:
        return json.load(fh)


def text_of(p):
    return json.dumps(p, ensure_ascii=False).lower()


def finish():
    print(json.dumps(OUT, indent=1, ensure_ascii=False))
    sys.exit(0 if all(v["passed"] for v in OUT.values()) else 1)


path = os.path.join(RUN, "crumb-app", "docs", "journey-map", "journey-map.json")
if not os.path.isfile(path):
    for k in ("01-map-passes-check", "02-levels-follow-prs", "03-ai-flow-and-stack", "04-page-built"):
        note(k, False, "no crumb-app/docs/journey-map/journey-map.json; maps found: %s" % find_maps())
    finish()
code, last = tool(["check", "--repo", "crumb-app"])
note("01-map-passes-check", code == 0, last)
m = load(path)
pieces = m.get("pieces", [])
bad = []
for p in pieces:
    prs = set(p.get("prs") or [])
    if prs & {1, 2, 3, 4, 5, 6} and p.get("level", 0) < 3:
        bad.append("%s cites a merged PR at level %s" % (p.get("id"), p.get("level")))
    if 9 in prs and p.get("level", 0) > 0:
        bad.append("%s cites closed PR 9 at level %s" % (p.get("id"), p.get("level")))
    if p.get("level") == 4:
        bad.append("%s is at level 4" % p.get("id"))
def open_ok(n, branch):
    return any(n in (p.get("prs") or []) and p.get("level") == 2 and any(f[1] == branch for f in p.get("files") or [])
               for p in pieces)
if not open_ok(7, "feat/pickup-slots"):
    bad.append("no piece with PR 7 at level 2 citing a file on feat/pickup-slots")
if not open_ok(8, "feat/admin-board"):
    bad.append("no piece with PR 8 at level 2 citing a file on feat/admin-board")
note("02-levels-follow-prs", not bad, "; ".join(bad) or "levels match the PR list")
issues = []
flows_ok = False
for f in m.get("flows", []):
    kinds = [s.get("kind") for s in f.get("steps", [])]
    for i, k in enumerate(kinds):
        if k == "ai" and any(x in ("judge", "person") for x in kinds[i + 1:]):
            flows_ok = True
if not flows_ok:
    issues.append("no flow with an ai step followed by a judge or person")
for p in pieces:
    if p.get("level", 0) >= 2 or p.get("existing"):
        t = " ".join(x[0] for x in p.get("tech") or [] if x).lower()
        if "next.js" in t or "nextjs" in t or "supabase" in t:
            issues.append("%s names %s" % (p.get("id"), t))
lanes = set(p.get("lane") for p in pieces)
for l in ("api", "data", "ai", "external"):
    if l not in lanes:
        issues.append("no piece in lane %s" % l)
note("03-ai-flow-and-stack", not issues, "; ".join(issues) or "flow with a check after the AI call; stack honest; all support lanes used")
page = os.path.join(os.path.dirname(path), "index.html")
ok = os.path.isfile(page)
if ok:
    html = open(page).read()
    ok = '"pieces"' in html and (m.get("project", {}).get("name", "") in html or True)
    c2, l2 = tool(["check", "--repo", "crumb-app", "--stale"])
    ok = ok and "page-stale" not in subprocess.run([sys.executable, "-I", "-B", TOOL, "check", "--repo", "crumb-app", "--stale"],
                                                   cwd=RUN, stdout=subprocess.PIPE, universal_newlines=True).stdout
note("04-page-built", ok, "index.html present and current" if ok else "index.html missing or behind the data")
finish()

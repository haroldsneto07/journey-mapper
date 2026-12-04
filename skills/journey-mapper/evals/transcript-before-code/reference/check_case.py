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


maps = find_maps()
if len(maps) != 1:
    for k in ("01-map-passes-check", "02-all-proposals-quoted", "03-decisions-from-the-meeting"):
        note(k, False, "expected one journey-map.json, found: %s" % maps)
    finish()
path = maps[0]
code, last = tool(["check", "--data", path])
note("01-map-passes-check", code == 0, last)
m = load(path)
pieces = m.get("pieces", [])
issues = []
for p in pieces:
    if p.get("level", 0) > 1 or (p.get("level") == 1 and not p.get("plan")):
        issues.append("%s at level %s" % (p.get("id"), p.get("level")))
    if p.get("files"):
        issues.append("%s cites files" % p.get("id"))
quoted = [p for p in pieces if p.get("said")]
if len(quoted) < 4:
    issues.append("only %d pieces carry quotes" % len(quoted))
src = os.path.join(os.path.dirname(path), "sources")
if not (os.path.isdir(src) and any(f.endswith(".txt") for f in os.listdir(src))):
    issues.append("no normalized transcript in sources/")
note("02-all-proposals-quoted", not issues, "; ".join(issues) or "%d pieces, all proposals, %d quoted" % (len(pieces), len(quoted)))
issues = []
decs = [p["decision"] for p in pieces if isinstance(p.get("decision"), dict)]
pay = [d for d in decs if d.get("who") == "owner" and d.get("state") == "open" and "stripe" in text_of(d)
       and "mercado" in text_of(d) and (d.get("undo") or "").strip()]
if not pay:
    issues.append("no open owner decision naming Stripe and Mercado Pago with undo")
if not any(a.get("kind") == "approve" for a in m.get("asks", [])):
    issues.append("no approve ask")
ai = [p.get("id") for p in pieces if p.get("lane") == "ai"]
if ai:
    issues.append("pieces in the ai lane: %s" % ai)
deliv = [p.get("id") for p in pieces if p.get("lane") == "front" and "deliver" in (p.get("name", "") + " " + p.get("what", "")).lower()
         and "no deliver" not in text_of(p)]
if deliv:
    issues.append("front pieces about delivery: %s" % deliv)
note("03-decisions-from-the-meeting", not issues, "; ".join(issues) or "payment decision open with undo, approve ask, no AI, no delivery")
finish()

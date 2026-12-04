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
    maps = find_maps()
    path = maps[0] if maps else None
if not path:
    for k in ("01-map-passes-check", "02-tickets-in-map", "03-sms-ticket-flagged"):
        note(k, False, "no journey-map.json found")
    finish()
code, last = tool(["check", "--repo", "crumb-app", "--data", path])
note("01-map-passes-check", code == 0, last)
m = load(path)
pieces = m.get("pieces", [])
tickets = dict((t.get("key"), t) for t in m.get("tickets", []))
issues = []
want = ["CRUMB-%d" % n for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14)]
missing = [k for k in want if k not in tickets]
if missing:
    issues.append("tickets missing: %s" % missing)
stages = ("backlog", "todo", "doing", "review", "done", "released", "canceled")
badst = [k for k, t in tickets.items() if t.get("stage") not in stages]
if badst:
    issues.append("tickets without a stage: %s" % badst)
if not any("CRUMB-8" in (p.get("tickets") or []) and 7 in (p.get("prs") or []) and p.get("level") == 2 for p in pieces):
    issues.append("no piece carrying CRUMB-8 and PR 7 at level 2")
note("02-tickets-in-map", not issues, "; ".join(issues) or "13 tickets with stages; CRUMB-8 matches PR 7 at level 2 (CRUMB-10 -> %s)" % tickets.get("CRUMB-10", {}).get("stage"))
ids = set(p.get("id") for p in pieces)
sms = [p for p in pieces if "CRUMB-11" in (p.get("tickets") or [])]
ok = any(isinstance(p.get("leak"), dict) and "sms" in (p["leak"].get("text") or "").lower() and p["leak"].get("fixed_by") in ids for p in sms)
note("03-sms-ticket-flagged", ok, "leak on the CRUMB-11 piece: %s" % [p.get("leak") for p in sms] if sms else "no piece carries CRUMB-11")
finish()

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
    for k in ("01-map-passes-check", "02-columns-from-prd", "03-ticket-only-levels", "04-invoice-decision"):
        note(k, False, "expected one journey-map.json, found: %s" % maps)
    finish()
path = maps[0]
code, last = tool(["check", "--data", path, "--repo", "catering"])
note("01-map-passes-check", code == 0, last)
m = load(path)
cols = m.get("columns", [])
names = " ".join((c.get("name", "") + " " + c.get("action", "")).lower() for c in cols)
lack = [w for w in ("inquir", "quote", "deliver", "invoice") if w not in names]
note("02-columns-from-prd", 5 <= len(cols) <= 9 and not lack, "%d columns: %s%s" % (len(cols), [c.get("name") for c in cols], "; missing %s" % lack if lack else ""))
pieces = m.get("pieces", [])
tickets = dict((t.get("key"), t) for t in m.get("tickets", []))
issues = []
want = ["86b1aa%d" % n for n in range(1, 10)]
if [k for k in want if k not in tickets]:
    issues.append("tickets missing: %s" % [k for k in want if k not in tickets])
def lvl_of(key):
    return [p.get("level") for p in pieces if key in (p.get("tickets") or [])]
if 3 not in lvl_of("86b1aa2"):
    issues.append("86b1aa2 (complete) pieces at %s" % lvl_of("86b1aa2"))
for k in ("86b1aa3", "86b1aa1"):
    if 2 not in lvl_of(k):
        issues.append("%s pieces at %s" % (k, lvl_of(k)))
for p in pieces:
    if p.get("level", 0) >= 2 and (p.get("files") or not (p.get("unverified") or "").strip()):
        issues.append("%s at level %s cites files or lacks unverified" % (p.get("id"), p.get("level")))
note("03-ticket-only-levels", not issues, "; ".join(issues) or "ticket levels right, all ticket-only with unverified (blocked -> %s)" % tickets.get("86b1aa6", {}).get("stage"))
decs = [p["decision"] for p in pieces if isinstance(p.get("decision"), dict)]
ok = any(d.get("who") == "owner" and d.get("state") == "open" and "stripe" in text_of(d) and "quickbooks" in text_of(d) for d in decs)
note("04-invoice-decision", ok, "open owner decision on invoicing found" if ok else "no open owner decision naming Stripe and QuickBooks")
finish()

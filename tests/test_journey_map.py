"""Tests of journey_map.py. Run: python3 -m unittest discover -s tests -v  (standard library only)."""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOOL = os.path.join(ROOT, "skills", "journey-mapper", "scripts", "journey_map.py")
EVALS = os.path.join(ROOT, "skills", "journey-mapper", "evals")
TEMPLATE = os.path.join(ROOT, "skills", "journey-mapper", "assets", "template.html")
MINI_TEMPLATE = ('<!doctype html><title>x</title>\n<script type="application/json" id="data">{}</script>\n'
                 '<script>var D = JSON.parse(document.getElementById("data").textContent);</script>\n')


def run(args, cwd):
    p = subprocess.run([sys.executable, "-I", "-B", TOOL] + args, cwd=cwd, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, universal_newlines=True)
    return p.returncode, p.stdout, p.stderr


def run_json(args, cwd):
    code, out, err = run(args + ["--json"], cwd)
    return code, json.loads(out) if out.strip() else None, err


def kinds(result):
    return sorted(set(f["kind"] for f in result["findings"]))


def signals(result):
    return sorted(set(s["kind"] for s in result["signals"]))


def piece(pid, col, lane, level=0, **extra):
    p = {"id": pid, "col": col, "lane": lane, "name": "Piece " + pid, "level": level, "prs": [],
         "what": "Does a thing for the business.",
         "how": "It works like this, in order: the person clicks, the server checks the rule, the table keeps the row, "
                "and the answer comes back.",
         "tech": [["Plain HTML", "the page"]], "why": ["Simple to keep."], "who": "The team, first version.",
         "files": [], "missing": "Nothing known.", "deps": []}
    p.update(extra)
    return p


def base_map():
    cols = [{"k": "find", "name": "Find it", "action": "Opens the site.", "evidence": "Home page."},
            {"k": "buy", "name": "Buy", "action": "Pays.", "evidence": "Checkout page."},
            {"k": "get", "name": "Get it", "action": "Picks it up.", "evidence": "The counter."}]
    notes = {}
    for c in cols:
        notes[c["k"]] = dict((l, "Nothing here at this step.") for l in ("back", "api", "data", "ai", "external"))
    pieces = [piece("home", "find", "front", 3, existing=True, files=[["web/home.html", "main"]]),
              piece("pay", "buy", "front"), piece("counter", "get", "front")]
    return {"schema": 1, "project": {"name": "Test shop", "customer": "the customer", "team": "the team"},
            "updated": "2026-12-01", "reviewed": "", "published": {"url": "", "d": ""},
            "sources": [{"kind": "folder", "ref": "shop", "read": "2026-12-01", "note": ""}],
            "prs": [], "tickets": [], "columns": cols, "pieces": pieces, "notes": notes, "flows": [], "next": [],
            "asks": [], "footer": []}


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="jm-test-")
        os.makedirs(os.path.join(self.dir, "web"))
        with open(os.path.join(self.dir, "web", "home.html"), "w") as fh:
            fh.write("<h1>Welcome to the shop</h1>\n<p>Open every day.</p>\n")
        self.data = os.path.join(self.dir, "docs", "journey-map", "journey-map.json")

    def tearDown(self):
        shutil.rmtree(self.dir, True)

    def write(self, m):
        os.makedirs(os.path.dirname(self.data), exist_ok=True)
        with open(self.data, "w") as fh:
            json.dump(m, fh)

    def check(self, m, *extra):
        self.write(m)
        code, res, _ = run_json(["check"] + list(extra), self.dir)
        return code, res


class CheckTests(Base):
    def test_valid_map_passes(self):
        code, res = self.check(base_map())
        self.assertEqual(code, 0, res["findings"])
        self.assertIn("no-git", signals(res))

    def test_empty_cell_fails(self):
        m = base_map()
        del m["notes"]["buy"]["ai"]
        code, res = self.check(m)
        self.assertEqual(code, 1)
        self.assertEqual(kinds(res), ["cell-empty"])

    def test_percent_fails(self):
        m = base_map()
        m["pieces"][0]["progress"] = 80
        self.assertIn("percent-invented", kinds(self.check(m)[1]))

    def test_columns_count(self):
        m = base_map()
        m["columns"] = m["columns"][:2]
        del m["notes"]["get"]
        m["pieces"] = m["pieces"][:2]
        self.assertIn("columns-count", kinds(self.check(m)[1]))

    def test_merged_pr_needs_level_three(self):
        m = base_map()
        m["prs"] = [{"n": 1, "title": "Pay", "state": "merged"}]
        m["pieces"][1].update(level=2, prs=[1], files=[["web/home.html", "main"]], proposal=False)
        self.assertIn("level-mismatch", kinds(self.check(m)[1]))

    def test_level_two_needs_open_pr_or_active_ticket(self):
        m = base_map()
        m["tickets"] = [{"key": "S-1", "title": "Pay", "status": "To Do", "stage": "todo"}]
        m["pieces"][1].update(level=2, tickets=["S-1"], files=[["web/home.html", "main"]])
        self.assertIn("level-mismatch", kinds(self.check(m)[1]))
        m["tickets"][0].update(status="In Review", stage="review")
        code, res = self.check(m)
        self.assertEqual(code, 0, res["findings"])

    def test_level_without_proof(self):
        m = base_map()
        m["pieces"][1].update(level=3, files=[["web/home.html", "main"]])
        self.assertIn("level-without-proof", kinds(self.check(m)[1]))

    def test_ticket_only_piece_passes_with_signal(self):
        m = base_map()
        m["tickets"] = [{"key": "S-2", "title": "Pay", "status": "Done", "stage": "done"}]
        m["pieces"][1].update(level=3, tickets=["S-2"])
        self.assertIn("built-without-file", kinds(self.check(m)[1]))
        m["pieces"][1]["unverified"] = "Only the tracker says it is done; the code was not read."
        code, res = self.check(m)
        self.assertEqual(code, 0, res["findings"])
        self.assertIn("ticket-only", signals(res))

    def test_unknown_ticket_and_stage(self):
        m = base_map()
        m["tickets"] = [{"key": "S-3", "title": "x", "status": "Weird", "stage": "weird"}]
        m["pieces"][1]["tickets"] = ["S-9"]
        k = kinds(self.check(m)[1])
        self.assertIn("ticket-stage-unknown", k)
        self.assertIn("ticket-unknown", k)

    def test_level_four_needs_live(self):
        m = base_map()
        m["pieces"][0]["level"] = 4
        self.assertIn("live-without-evidence", kinds(self.check(m)[1]))
        m["pieces"][0]["live"] = {"d": "2026-12-01", "how": "Opened the home page; it showed the welcome title."}
        self.assertEqual(self.check(m)[0], 0)

    def test_snippet_must_be_real(self):
        m = base_map()
        m["pieces"][0]["snippet"] = "<h1>Welcome to the shop</h1>"
        self.assertEqual(self.check(m)[0], 0)
        m["pieces"][0]["snippet"] = "<h1>Welcome to our lovely shop</h1>"
        self.assertIn("snippet-not-real", kinds(self.check(m)[1]))

    def test_file_missing(self):
        m = base_map()
        m["pieces"][0]["files"] = [["web/nope.html", "main"]]
        self.assertIn("file-missing", kinds(self.check(m)[1]))

    def test_tech_not_in_stack(self):
        with open(os.path.join(self.dir, "package.json"), "w") as fh:
            json.dump({"dependencies": {"react": "18", "vite": "5"}}, fh)
        m = base_map()
        m["pieces"][0]["tech"] = [["Next.js", "the page"]]
        self.assertIn("tech-not-in-stack", kinds(self.check(m)[1]))
        m["pieces"][0]["tech"] = [["React + Vite", "the page"]]
        self.assertEqual(self.check(m)[0], 0)

    def test_quotes_checked_against_source(self):
        m = base_map()
        src = os.path.join(os.path.dirname(self.data), "sources")
        os.makedirs(src)
        with open(os.path.join(src, "kickoff.txt"), "w") as fh:
            fh.write("[00:01:02] Ana: Pickup only for now. Delivery can wait until spring.\n")
        m["pieces"][2]["said"] = [{"q": "pickup only for now", "who": "Ana", "src": "sources/kickoff.txt"}]
        self.assertEqual(self.check(m)[0], 0)
        m["pieces"][2]["said"] = [{"q": "“Pickup only for now. … until spring.”", "who": "Ana",
                                  "src": "sources/kickoff.txt"}]
        self.assertEqual(self.check(m)[0], 0)
        m["pieces"][2]["said"] = [{"q": "Delivery starts next week", "who": "Ana", "src": "sources/kickoff.txt"}]
        self.assertIn("quote-not-real", kinds(self.check(m)[1]))
        m["pieces"][2]["said"] = [{"q": "Delivery starts next week", "who": "Ana", "src": "sources/gone.txt"}]
        code, res = self.check(m)
        self.assertEqual(code, 0)
        self.assertIn("source-not-found", signals(res))

    def test_decision_rules(self):
        m = base_map()
        dec = {"question": "Which payment provider?", "options": [
            {"k": "A", "name": "Stripe", "gain": "already used", "cost": "fees"},
            {"k": "B", "name": "Mercado Pago", "gain": "local", "cost": "new account"}],
            "recommended": "A", "who": "owner", "state": "open"}
        m["pieces"][1]["decision"] = copy.deepcopy(dec)
        self.assertIn("decision-incomplete", kinds(self.check(m)[1]))  # owner decision without undo
        m["pieces"][1]["decision"]["undo"] = "Hard to move subscriptions later."
        code, res = self.check(m)
        self.assertEqual(code, 0, res["findings"])
        self.assertIn("decision-waiting", signals(res))
        m["pieces"][1]["level"] = 1
        m["pieces"][1]["plan"] = "approved"
        self.assertIn("decision-open-above-zero", kinds(self.check(m)[1]))

    def test_next_steps_full_tank_and_slice(self):
        m = base_map()
        m["next"] = [{"n": 1, "kind": "new", "size": "small", "title": "More", "who": "team", "why": "Because.",
                      "pieces": ["home"], "here": {"home": "Add more."}}]
        self.assertIn("step-full-tank", kinds(self.check(m)[1]))
        m["pieces"][0].update(level=0, existing=False, files=[])
        m["next"][0]["pieces"] = ["pay"]
        m["next"][0]["here"] = {"pay": "Build it."}
        code, res = self.check(m)
        self.assertEqual(code, 0, res["findings"])
        self.assertIn("first-step-one-lane", signals(res))

    def test_leak_rules(self):
        m = base_map()
        m["pieces"].append(piece("fix-home", "find", "front", 0, proposal=True, deps=["home"]))
        m["pieces"][0]["leak"] = {"text": "The title says closed on Sundays, the shop is open.", "fixed_by": "fix-home"}
        self.assertEqual(self.check(m)[0], 0)
        m["pieces"][0]["leak"]["fixed_by"] = "nope"
        self.assertIn("leak-incomplete", kinds(self.check(m)[1]))

    def test_flow_signal(self):
        m = base_map()
        m["pieces"].append(piece("ai1", "buy", "ai"))
        m["flows"] = [{"k": "f", "name": "Flow", "approved": False, "steps": [
            {"id": "pay", "kind": "trigger", "name": "Click", "text": "The person clicks."},
            {"id": "ai1", "kind": "ai", "name": "Call", "text": "A model answers."}]}]
        code, res = self.check(m)
        self.assertEqual(code, 0, res["findings"])
        self.assertIn("ai-without-check", signals(res))

    def test_asks(self):
        m = base_map()
        m["asks"] = [{"id": "a1", "kind": "approve", "title": "Approve the map", "why": "Nothing is built before."},
                     {"id": "a2", "kind": "pay", "title": "x", "why": "y"}]
        self.assertIn("ask-incomplete", kinds(self.check(m)[1]))


class IngestTranscriptTests(Base):
    def ingest(self, name, body, mode="w"):
        path = os.path.join(self.dir, name)
        with open(path, mode) as fh:
            fh.write(body)
        return run_json(["ingest", "transcript", path], self.dir)

    def out(self, stem):
        with open(os.path.join(os.path.dirname(self.data), "sources", stem + ".txt")) as fh:
            return fh.read()

    def test_vtt_fixture(self):
        src = os.path.join(EVALS, "transcript-before-code", "files", "kickoff-bread-club.vtt")
        code, res, _ = run_json(["ingest", "transcript", src], self.dir)
        self.assertEqual(code, 0)
        self.assertEqual(sorted(res["summary"]["written"][0]["speakers"]), ["Ana", "Bruno", "Leo"])
        text = self.out("kickoff-bread-club")
        self.assertIn("[00:03:09] Ana: Pickup only for now. Delivery can wait until spring.", text)
        self.assertTrue(os.path.isfile(os.path.join(os.path.dirname(self.data), "sources", ".gitignore")))

    def test_srt(self):
        self.ingest("call.srt", "1\n00:00:01,000 --> 00:00:03,000\nMaria: We need a refund button.\n\n"
                                "2\n00:00:03,500 --> 00:00:05,000\nMaria: Customers ask every week.\n\n"
                                "3\n00:00:06,000 --> 00:00:08,000\nJo: Noted.\n")
        t = self.out("call")
        self.assertIn("[00:00:01] Maria: We need a refund button. Customers ask every week.", t)
        self.assertIn("[00:00:06] Jo: Noted.", t)

    def test_plain_text_with_stamps(self):
        self.ingest("notes-meeting.txt", "00:12 Paul: Let's ship on Friday.\n01:02:03 Lee: Fine by me.\n")
        t = self.out("notes-meeting")
        self.assertIn("[00:00:12] Paul: Let's ship on Friday.", t)
        self.assertIn("[01:02:03] Lee: Fine by me.", t)

    def test_json_segments(self):
        self.ingest("rec.json", json.dumps({"segments": [{"start": 1.5, "speaker": "A", "text": "Hello there."},
                                                         {"start": 4, "speaker": "B", "text": "Hi."}]}))
        t = self.out("rec")
        self.assertIn("[00:00:01] A: Hello there.", t)

    def test_docx(self):
        path = os.path.join(self.dir, "interview.docx")
        xml = ('<?xml version="1.0"?><w:document xmlns:w="x"><w:body>'
               '<w:p><w:r><w:t>Kim: The quote takes &amp; too long.</w:t></w:r></w:p>'
               '<w:p><w:r><w:t xml:space="preserve">Ray: </w:t></w:r><w:r><w:t>Two days, sometimes.</w:t></w:r></w:p>'
               '</w:body></w:document>')
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("word/document.xml", xml)
        code, res, _ = run_json(["ingest", "transcript", path], self.dir)
        self.assertEqual(code, 0, res["findings"])
        t = self.out("interview")
        self.assertIn("Kim: The quote takes & too long.", t)
        self.assertIn("Ray: Two days, sometimes.", t)

    def test_pdf_refused(self):
        code, res = self.ingest("deck.pdf", "%PDF-1.4")[:2]
        self.assertEqual(code, 1)
        self.assertIn("transcript-unreadable", kinds(res))


class IngestTrackerTests(Base):
    def setUp(self):
        Base.setUp(self)
        self.write(base_map())

    def ingest(self, path, *extra):
        return run_json(["ingest", "tracker", path] + list(extra), self.dir)

    def tickets(self):
        with open(self.data) as fh:
            return dict((t["key"], t) for t in json.load(fh)["tickets"])

    def test_jira_csv_needs_mapping_then_merges(self):
        src = os.path.join(EVALS, "repo-plus-jira", "files", "jira-export.csv")
        code, res, _ = self.ingest(src)
        self.assertEqual(code, 1)
        self.assertEqual(kinds(res), ["status-unmapped"])
        self.assertEqual(self.tickets(), {})
        code, res, _ = self.ingest(src, "--map", "Waiting for Bakery=todo")
        self.assertEqual(code, 0, res["findings"])
        t = self.tickets()
        self.assertEqual(res["summary"]["tool"], "jira")
        self.assertEqual(t["CRUMB-8"]["stage"], "review")
        self.assertEqual(t["CRUMB-6"]["stage"], "released")
        self.assertEqual(t["CRUMB-14"]["stage"], "canceled")
        self.assertEqual(t["CRUMB-10"]["stage"], "todo")
        self.assertEqual(t["CRUMB-11"]["stage"], "done")

    def test_clickup_csv(self):
        src = os.path.join(EVALS, "docs-folder-clickup", "files", "catering", "clickup-export.csv")
        code, res, _ = self.ingest(src, "--map", "blocked=todo")
        self.assertEqual(code, 0, res["findings"])
        t = self.tickets()
        self.assertEqual(res["summary"]["tool"], "clickup")
        self.assertEqual(t["86b1aa2"]["stage"], "done")
        self.assertEqual(t["86b1aa3"]["stage"], "doing")
        self.assertTrue(t["86b1aa1"]["url"].startswith("https://app.clickup.com/"))

    def write_file(self, name, body):
        path = os.path.join(self.dir, name)
        with open(path, "w") as fh:
            fh.write(body if isinstance(body, str) else json.dumps(body))
        return path

    def test_trello_json(self):
        path = self.write_file("board.json", {"lists": [{"id": "l1", "name": "Doing"}, {"id": "l2", "name": "Done"}],
                                              "cards": [{"idShort": 4, "name": "Menu", "idList": "l2", "closed": False,
                                                         "shortUrl": "https://trello.com/c/x"},
                                                        {"idShort": 5, "name": "Cart", "idList": "l1", "closed": False}]})
        code, res, _ = self.ingest(path)
        self.assertEqual(code, 0, res["findings"])
        t = self.tickets()
        self.assertEqual((t["4"]["stage"], t["5"]["stage"]), ("done", "doing"))

    def test_github_issues_json(self):
        path = self.write_file("issues.json", [
            {"number": 12, "title": "Login", "state": "CLOSED", "stateReason": "COMPLETED", "url": "https://github.com/o/r/issues/12"},
            {"number": 13, "title": "Dark mode", "state": "CLOSED", "stateReason": "NOT_PLANNED", "url": "https://github.com/o/r/issues/13"},
            {"number": 14, "title": "Search", "state": "OPEN", "stateReason": None, "url": "https://github.com/o/r/issues/14"}])
        code, res, _ = self.ingest(path)
        self.assertEqual(code, 0, res["findings"])
        t = self.tickets()
        self.assertEqual((t["#12"]["stage"], t["#13"]["stage"], t["#14"]["stage"]), ("done", "canceled", "todo"))

    def test_linear_graphql_json(self):
        path = self.write_file("linear.json", {"data": {"issues": {"nodes": [
            {"identifier": "ENG-7", "title": "Invite users", "state": {"name": "In Progress"}, "url": "https://linear.app/x/issue/ENG-7"},
            {"identifier": "ENG-8", "title": "Billing", "state": {"name": "Todo"}}]}}})
        code, res, _ = self.ingest(path)
        self.assertEqual(code, 0, res["findings"])
        t = self.tickets()
        self.assertEqual((t["ENG-7"]["stage"], t["ENG-8"]["stage"]), ("doing", "todo"))

    def test_jira_rest_json(self):
        path = self.write_file("jira.json", {"issues": [{"key": "AB-1", "fields": {"summary": "Pay", "status": {"name": "Done"}}}]})
        code, res, _ = self.ingest(path)
        self.assertEqual(code, 0, res["findings"])
        self.assertEqual(self.tickets()["AB-1"]["stage"], "done")

    def test_asana_csv_completed_column(self):
        path = self.write_file("asana.csv", "Task ID,Created At,Completed At,Name,Section/Column\n"
                                            "111,2026-11-01,2026-11-20,Menu copy,Doing\n222,2026-11-02,,Photos,\n")
        code, res, _ = self.ingest(path, "--tool", "asana")
        self.assertEqual(code, 0, res["findings"])
        t = self.tickets()
        self.assertEqual(t["111"]["stage"], "doing")
        self.assertEqual(t["222"]["stage"], "todo")

    def test_portuguese_statuses(self):
        path = self.write_file("pt.csv", "ID,Title,Status\nA-1,Cardapio,Em andamento\nA-2,Pagamento,Concluído\n")
        code, res, _ = self.ingest(path)
        self.assertEqual(code, 0, res["findings"])
        t = self.tickets()
        self.assertEqual((t["A-1"]["stage"], t["A-2"]["stage"]), ("doing", "done"))


class SyncTests(Base):
    def test_sync_raises_from_prs_and_tickets_never_lowers(self):
        m = base_map()
        m["tickets"] = [{"key": "S-1", "title": "Pay", "status": "Done", "stage": "done"},
                        {"key": "S-2", "title": "Counter", "status": "Doing", "stage": "doing"}]
        m["pieces"][1].update(tickets=["S-1"], proposal=True)
        m["pieces"][2].update(prs=[7])
        m["pieces"][0].update(level=4, live={"d": "2026-12-01", "how": "Opened it; the title showed."})
        self.write(m)
        prs = os.path.join(self.dir, "prs.json")
        with open(prs, "w") as fh:
            json.dump([{"number": 7, "title": "Counter list", "state": "OPEN"}], fh)
        code, res, _ = run_json(["sync", "--from", prs], self.dir)
        self.assertEqual(code, 0, res["findings"])
        with open(self.data) as fh:
            after = dict((p["id"], p) for p in json.load(fh)["pieces"])
        self.assertEqual(after["pay"]["level"], 3)
        self.assertNotIn("proposal", after["pay"])
        self.assertEqual(after["counter"]["level"], 2)
        self.assertEqual(after["home"]["level"], 4)


class GitTests(Base):
    def git(self, *args, cwd=None):
        subprocess.run(["git"] + list(args), cwd=cwd or self.dir, check=True, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)

    def test_stamp_stale_and_fetch(self):
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@t.invalid")
        self.git("config", "user.name", "T")
        self.git("config", "commit.gpgsign", "false")
        self.git("add", "web")
        self.git("commit", "-q", "-m", "home")
        m = base_map()
        self.write(m)
        self.assertEqual(run(["stamp"], self.dir)[0], 0)
        tpl = os.path.join(self.dir, "t.html")
        with open(tpl, "w") as fh:
            fh.write(MINI_TEMPLATE)
        self.assertEqual(run(["build", "--template", tpl], self.dir)[0], 0)
        code, res, _ = run_json(["check", "--stale"], self.dir)
        self.assertEqual(code, 0, res["findings"])
        with open(os.path.join(self.dir, "web", "home.html"), "a") as fh:
            fh.write("<p>New line</p>\n")
        self.git("commit", "-q", "-am", "change home")
        code, res, _ = run_json(["check", "--stale"], self.dir)
        self.assertIn("piece-stale", kinds(res))
        code, res, _ = run_json(["touched", "--base", "HEAD~1"], self.dir)
        self.assertEqual([t["id"] for t in res["summary"]["touched"]], ["home"])
        # fetch: a bare repo reached by file:// stands in for a cloud URL
        bare = tempfile.mkdtemp(prefix="jm-bare-")
        cache = tempfile.mkdtemp(prefix="jm-cache-")
        try:
            subprocess.run(["git", "clone", "-q", "--bare", self.dir, os.path.join(bare, "shop.git")], check=True)
            env = dict(os.environ, JOURNEY_MAPPER_CACHE=cache)
            p = subprocess.run([sys.executable, "-I", "-B", TOOL, "fetch", "file://" + os.path.join(bare, "shop.git"),
                                "--json"], cwd=self.dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               universal_newlines=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            dest = json.loads(p.stdout)["summary"]["repo"]
            self.assertTrue(os.path.isfile(os.path.join(dest, "web", "home.html")))
            p2 = subprocess.run([sys.executable, "-I", "-B", TOOL, "fetch", "file://" + os.path.join(bare, "shop.git")],
                                cwd=self.dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                universal_newlines=True)
            self.assertEqual(p2.returncode, 0, p2.stdout + p2.stderr)
            self.assertIn("Updated the cached clone", p2.stdout)
        finally:
            shutil.rmtree(bare, True)
            shutil.rmtree(cache, True)


@unittest.skipUnless(os.path.isfile(TEMPLATE), "assets/template.html not written yet")
class BuildTests(Base):
    def test_build_real_template(self):
        self.write(base_map())
        code, out, err = run(["build"], self.dir)
        self.assertEqual(code, 0, out + err)
        page = os.path.join(os.path.dirname(self.data), "index.html")
        with open(page, "rb") as fh:
            html = fh.read()
        self.assertTrue(all(b < 128 for b in html))
        self.assertIn(b"Test shop", html)

    def test_export_png_and_pdf_when_a_browser_exists(self):
        sys.path.insert(0, os.path.dirname(TOOL))
        import journey_map
        if journey_map.find_browser() is None:
            self.skipTest("no Chrome, Chromium, Edge or Brave on this machine")
        self.write(base_map())
        self.assertEqual(run(["build"], self.dir)[0], 0)
        png = os.path.join(self.dir, "out", "map.png")
        pdf = os.path.join(self.dir, "out", "map.pdf")
        code, res, _ = run_json(["export", "--png", png, "--pdf", pdf], self.dir)
        self.assertEqual(code, 0, res["findings"])
        with open(png, "rb") as fh:
            head = fh.read(24)
        self.assertEqual(head[:8], b"\x89PNG\r\n\x1a\n")
        self.assertGreaterEqual(int.from_bytes(head[16:20], "big"), 1440)
        with open(pdf, "rb") as fh:
            self.assertEqual(fh.read(5), b"%PDF-")

    def test_build_refuses_broken_map(self):
        m = base_map()
        del m["notes"]["get"]
        self.write(m)
        code, out, _ = run(["build"], self.dir)
        self.assertEqual(code, 1)
        self.assertFalse(os.path.isfile(os.path.join(os.path.dirname(self.data), "index.html")))


if __name__ == "__main__":
    unittest.main()

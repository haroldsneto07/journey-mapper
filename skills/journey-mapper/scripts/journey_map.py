#!/usr/bin/env python3
"""journey_map.py: the tool of journey-mapper. Format: references/format.md.

One JSON file describes a product on its customer's journey (a service blueprint): every piece of the system,
in the step where the customer first needs it, with a level from 0 to 4 that only a proof can raise. This tool
creates the file, reads the inputs (a repo, local or cloud; a folder; meeting transcripts; a tracker export),
checks the file by rules, syncs levels with pull requests and tickets, stamps commits, and builds one HTML page
from a fixed template.

  journey_map.py init --name N [--short S] [--customer C] [--team T] [--repo-url URL] [--branch B] [--lang en|pt]
  journey_map.py fetch URL [--dest DIR] [--depth N]
  journey_map.py inventory [--no-gh]
  journey_map.py ingest transcript FILE [FILE ...] [--out DIR]
  journey_map.py ingest tracker FILE [--tool T] [--map "Status=stage" ...] [--dry-run]
  journey_map.py check [--stale]
  journey_map.py sync [--from FILE] [--no-gh]
  journey_map.py touched --base REF [--head REF]
  journey_map.py summary [--since REF]
  journey_map.py stamp [--date YYYY-MM-DD]
  journey_map.py build [--out FILE] [--template FILE] [--no-fonts]
  journey_map.py export [--png FILE] [--pdf FILE] [--card ID] [--mobile] [--lang en|pt] [--scale 1|2]
  journey_map.py vendor
  journey_map.py screens scan [--plan FILE] [--depth N] [--date YYYY-MM-DD]
  journey_map.py screens live --id ID [--from FILE] [--capture IMG] [--width N] [--source TEXT] [--date YYYY-MM-DD]

Every command takes --repo DIR (where the code is; default the current folder), --data FILE (default
<repo>/docs/journey-map/journey-map.json) and --json.

Screens and scores, optional, in files beside the map (never inside it):
  screens-plan.json  which screens the product has, written by the agent (id, name, group, col, serves, address,
                     root as file#Component, pieces, same; real_data; frame).
  screens.json       the screen inventory, written by `screens` only. `scan` reads the plan and counts in the code
                     the controls of each screen: its root component and the components it uses, four levels deep;
                     a component named like a control (Button, Select, Dialog...) counts once where it is used. It
                     keeps the live readings and pictures already there. `live` adds what a browser showed for one
                     screen (the INV:: text screen_inventory.js leaves in window.__screen_inv, saved to a file)
                     and/or a picture, copied to captures/<id>-<width>.<ext>; a narrower reading never replaces a
                     wider one. With `real_data: true` a name seen live that the code does not have is counted,
                     never written (it may be a customer's name), and captures/ gets a .gitignore.
  evaluations.json   scores of the screens against a ruler, each with its fact and evidence; written by whoever
                     reviews the design (a design-review skill, say), never by this tool.
  `check` validates both files, `build` puts them in the page data (under `screens` and `evaluations`),
  `touched` lists the screens to re-read and `summary` reports them.

Exit 0 pass, 1 fail, 2 usage error, 3 a needed program or file is missing. Last stdout line:
RESULT: PASS|FAIL|SKIP <reason>. With --json: one JSON object on stdout {"tool", "command", "result",
"findings", "signals", "summary"} and the RESULT line on stderr.

Python 3.9+ standard library only. `fetch` runs git against the URL given; `sync` and `inventory` call `gh`
(GitHub's CLI) unless --no-gh or --from; nothing else touches the network. A .env* file is never opened.
`screens` never opens a browser: the agent runs screen_inventory.js in one it can drive and hands the result over.
"""
import argparse
import copy
import csv
import datetime
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zipfile

TOOL = "journey-map"
DATA_REL = os.path.join("docs", "journey-map", "journey-map.json")
VENDOR_REL = ".journey-map"
SCHEMAS = (1,)
LANES = ("front", "back", "api", "data", "ai", "external")
TOOL_LANE = "tool"
TOOL_COLUMN = "foundation"
REQUIRED = ("id", "col", "lane", "name", "level", "prs", "what", "how", "tech", "why", "who", "files",
            "missing", "deps")
OPEN_DECISION_FREE = ("tech", "why", "how", "who", "files", "missing")  # may be empty while the choice is open
LIST_FIELDS = ("prs", "files", "deps", "tech", "why")
PR_STATES = ("open", "merged", "closed")
GH_STATES = {"OPEN": "open", "MERGED": "merged", "CLOSED": "closed"}
GH_FIELDS = "number,title,state,additions,deletions,changedFiles"
STAGES = ("backlog", "todo", "doing", "review", "done", "released", "canceled")
ACTIVE_STAGES = ("doing", "review")
DONE_STAGES = ("done", "released")
STEP_KINDS = ("trigger", "code", "ai", "judge", "person")
PERCENT_KEYS = ("progress", "percent", "pct", "percentage", "progresso", "porcentagem")
DECISION_WHO = ("owner", "team")
DECISION_STATES = ("open", "taken")
NEXT_KINDS = ("raise", "new", "fix", "decide")
NEXT_SIZES = ("small", "medium", "large")
NEXT_MAX = 7
ASK_KINDS = ("approve", "task", "accept")
SOURCE_KINDS = ("repo", "folder", "transcript", "tracker")
SLICE_LANES = ("front", "api", "data")
HOW_MIN = 100
SNIPPET_MIN = 4
QUOTE_MIN = 8
LANGS = ("en", "pt")

SKIP_DIRS = (".git", "node_modules", "dist", "build", ".next", ".nuxt", ".svelte-kit", ".turbo", ".cache",
             ".local", "venv", ".venv", "__pycache__", "vendor", "target", ".journey-map", "coverage")
MAX_BYTES = 400 * 1024
JS_EXT = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")
DATA_OPEN_RE = re.compile(
    r"<script\b(?=[^>]*\bid=[\"']data[\"'])(?=[^>]*\btype=[\"']application/json[\"'])[^>]*>", re.I)
SCRIPT_CLOSE_RE = re.compile(r"</script\s*>", re.I)
TITLE_RE = re.compile(r"(<title\b[^>]*>)(.*?)(</title\s*>)", re.I | re.S)
REF_RE = re.compile(r"^[A-Za-z0-9._/@+^~][A-Za-z0-9._/@+^~{}-]*$")

# Names that cannot be used without their package: (names on the card, packages, package prefixes).
STACK = (
    (("next.js", "nextjs"), ("next",), ()),
    (("react native", "react-native"), ("react-native", "expo"), ()),
    (("tanstack query", "react query", "react-query"), ("@tanstack/react-query", "react-query"), ()),
    (("react", "reactjs"), ("react",), ()),
    (("vite",), ("vite",), ()),
    (("vue", "vuejs"), ("vue", "nuxt"), ()),
    (("nuxt",), ("nuxt",), ()),
    (("svelte", "sveltekit"), ("svelte", "@sveltejs/kit"), ()),
    (("angular",), ("@angular/core",), ()),
    (("remix",), ("@remix-run/react", "@remix-run/node"), ("@remix-run/",)),
    (("express", "expressjs"), ("express",), ()),
    (("fastify",), ("fastify",), ()),
    (("nestjs", "nest.js"), ("@nestjs/core",), ()),
    (("hono",), ("hono",), ()),
    (("prisma",), ("prisma", "@prisma/client"), ()),
    (("drizzle",), ("drizzle-orm", "drizzle-kit"), ()),
    (("tailwind", "tailwindcss"), ("tailwindcss",), ("@tailwindcss/",)),
    (("zod",), ("zod",), ()),
    (("framer-motion", "framer motion"), ("framer-motion", "motion"), ()),
    (("typescript",), ("typescript",), ()),
    (("vitest",), ("vitest",), ()),
    (("jest",), ("jest",), ()),
    (("playwright",), ("playwright", "@playwright/test", "pytest-playwright", "playwright-core"), ()),
    (("electron",), ("electron",), ()),
    (("astro",), ("astro",), ()),
    (("fastapi",), ("fastapi",), ()),
    (("django",), ("django",), ()),
    (("flask",), ("flask",), ()),
    (("sqlalchemy",), ("sqlalchemy",), ()),
    (("pydantic",), ("pydantic", "pydantic-ai"), ("pydantic-",)),
    (("langchain",), ("langchain",), ("@langchain/", "langchain-")),
    (("langgraph",), ("@langchain/langgraph", "langgraph"), ()),
    (("supabase",), ("@supabase/supabase-js", "supabase"), ("@supabase/",)),
    (("radix",), ("radix-ui",), ("@radix-ui/",)),
)
STACK_NAMES = sorted(((name, entry) for entry in STACK for name in entry[0]), key=lambda x: -len(x[0]))

# Short known lists for `inventory`; a trailing /* matches a whole npm scope.
SERVICES = ("stripe", "@stripe/*", "resend", "@supabase/supabase-js", "supabase", "twilio", "firebase",
            "firebase-admin", "@sendgrid/mail", "sendgrid", "mercadopago", "@clerk/*", "@auth0/*", "@aws-sdk/*",
            "boto3", "@sentry/*", "sentry-sdk", "posthog-js", "posthog-node", "@upstash/*", "cloudinary",
            "@vercel/blob", "pusher", "googleapis", "@google-cloud/*", "nodemailer", "postmark", "mailgun.js",
            "@paypal/*", "paddle-sdk", "@lemonsqueezy/*", "algoliasearch", "@mux/*", "uploadthing")
AI_SDKS = ("openai", "@anthropic-ai/sdk", "anthropic", "ai", "@ai-sdk/*", "langchain", "@langchain/*", "langgraph",
           "elevenlabs", "@elevenlabs/*", "@google/generative-ai", "@google/genai", "google-generativeai",
           "google-genai", "replicate", "pydantic-ai", "litellm", "cohere", "cohere-ai", "@mistralai/mistralai",
           "mistralai", "groq-sdk", "groq", "ollama", "@fal-ai/*", "fal-client", "llamaindex", "llama-index",
           "@huggingface/inference", "@openrouter/*", "together-ai", "voyageai")

RE_SCREEN = re.compile(r"<Route\b[^>]*?\bpath\s*=\s*\{?\s*[\"'`]([^\"'`]*)[\"'`]")
RE_JS_ROUTE = re.compile(
    r"(?<![\w.$])(?:\w*[Rr]outer|app|server|api)\.(get|post|put|patch|delete)\(\s*[\"'`]([^\"'`]*)[\"'`]")
RE_JS_USE = re.compile(r"(?<![\w.$])(?:\w*[Rr]outer|app)\.use\(\s*[\"']([^\"']*)[\"']")
RE_PY_ROUTE = re.compile(r"@(?:\w*router|app|api|bp|blueprint)\.(get|post|put|patch|delete|route)\(\s*[\"']([^\"']*)[\"']")
RE_NEXT_METHOD = re.compile(r"export\s+(?:async\s+)?(?:function|const)\s+(GET|POST|PUT|PATCH|DELETE)\b")
RE_JS_TABLE = re.compile(r"\b(pgTable|sqliteTable|mysqlTable)\(\s*[\"'`]([^\"'`]+)[\"'`]")
RE_PRISMA_MODEL = re.compile(r"^\s*model\s+(\w+)\s*\{", re.M)
RE_SQL_TABLE = re.compile(
    r"\bCREATE\s+(?:TEMP(?:ORARY)?\s+|UNLOGGED\s+)?TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?"
    r"((?:[\"`\[]?\w+[\"`\]]?\.)?[\"`\[]?\w+[\"`\]]?)", re.I)
RE_PY_TABLE = re.compile(r"__tablename__\s*=\s*[\"']([^\"']+)[\"']")
RE_ENV_PARAM = re.compile(r"(?<![\w.])env\.([A-Z][A-Z0-9_]{2,})\b")
RE_HOST = re.compile(r"https?://([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)")
LOCAL_HOSTS = ("localhost", "127.0.0.1", "0.0.0.0", "example.com", "example.org", "example.invalid", "www.w3.org",
               "json-schema.org", "schema.org")
COMMENT_STARTS = ("//", "/*", "*", "#", "--")
RE_JS_ENV = (re.compile(r"\bprocess\.env\.([A-Za-z_]\w*)"),
             re.compile(r"\bprocess\.env\[\s*[\"']([A-Za-z_]\w*)[\"']\s*\]"),
             re.compile(r"\bimport\.meta\.env\.([A-Za-z_]\w*)"))
RE_PY_ENV = (re.compile(r"\bos\.environ\[\s*[\"']([A-Za-z_]\w*)[\"']\s*\]"),
             re.compile(r"\bos\.environ\.get\(\s*[\"']([A-Za-z_]\w*)[\"']"),
             re.compile(r"\bos\.getenv\(\s*[\"']([A-Za-z_]\w*)[\"']"))
VITE_BUILTIN_ENV = ("MODE", "DEV", "PROD", "SSR", "BASE_URL")

# Documents, for a folder that is not (only) code
DOC_EXT = (".md", ".markdown", ".txt", ".rtf", ".doc", ".docx", ".pdf", ".pages", ".odt")
DESIGN_EXT = (".fig", ".sketch", ".xd", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".pen")
SHEET_EXT = (".csv", ".tsv", ".xlsx", ".xls", ".numbers", ".ods")
TRANSCRIPT_EXT = (".vtt", ".srt")
RE_TRANSCRIPT_NAME = re.compile(r"transcri|meeting|call|interview|kickoff|kick-off|standup|stand-up|sync|"
                                r"reuni|entrevista|granola|otter|fireflies|zoom|teams|meet|discovery", re.I)
RE_SPEC_NAME = re.compile(r"prd|spec|requirement|brief|rfc|adr|roadmap|design[-_ ]?doc|proposal|scope|"
                          r"requisito|escopo|proposta|user[-_ ]?stor|journey|jornada|blueprint|persona", re.I)
RE_SPEAKER_LINE = re.compile(r"^\s*(?:\[?\(?\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?\)?\]?\s*[-|]?\s*)?"
                             r"[A-ZÀ-Þ][\w .'À-ſ()-]{0,40}:\s+\S")
TRACKER_SIGNS = (("issue key", "summary"), ("task id", "task name"), ("task id", "status"), ("identifier", "title"),
                 ("id", "title", "status"), ("name", "status"), ("item id", "name"), ("card name", "list name"),
                 ("key", "summary", "status"), ("title", "state"))


# ---------------------------------------------------------------- output (the CLI contract)
class Report(object):
    """Collects lines, findings and signals of one command and prints them in the CLI contract."""

    def __init__(self, command, as_json):
        self.command = command
        self.as_json = as_json
        self.lines = []
        self.findings = []
        self.signals = []
        self.summary = {}

    @staticmethod
    def _entry(kind, where, message):
        return {"kind": kind, "where": str(where), "message": message}

    def fail(self, kind, where, message):
        self.findings.append(self._entry(kind, where, message))

    def signal(self, kind, where, message):
        self.signals.append(self._entry(kind, where, message))

    def say(self, line):
        self.lines.append(line)

    def kinds(self):
        out = {}
        for f in self.findings:
            out[f["kind"]] = out.get(f["kind"], 0) + 1
        return out

    def finish(self, ok_reason, fail_reason=None, result=None, code=None):
        """Print everything and return the exit code. Without `result`: FAIL when there is a finding."""
        if result is None:
            result = "FAIL" if self.findings else "PASS"
        if code is None:
            code = {"PASS": 0, "FAIL": 1, "SKIP": 3}[result]
        reason = ok_reason if result == "PASS" else (fail_reason or ok_reason)
        line = "RESULT: %s %s" % (result, reason)
        if self.as_json:
            sys.stdout.write(json.dumps({"tool": TOOL, "command": self.command, "result": result,
                                         "findings": self.findings, "signals": self.signals,
                                         "summary": self.summary}, ensure_ascii=False) + "\n")
            sys.stderr.write(line + "\n")
        else:
            for ln in self.lines:
                print(ln)
            for f in self.findings:
                print("- [%s] %s: %s" % (f["kind"], f["where"], f["message"]))
            for s in self.signals:
                print("signal: [%s] %s: %s" % (s["kind"], s["where"], s["message"]))
            print(line)
        return code


def usage_exit(msg):
    sys.stderr.write("error: %s\n" % msg)
    sys.exit(2)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        usage_exit(message)


# ---------------------------------------------------------------- small helpers
def run(cmd, cwd=None, timeout=120, env=None):
    """(returncode, stdout, stderr); returncode is None when the program cannot be run or times out."""
    try:
        p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           stdin=subprocess.DEVNULL, timeout=timeout, env=env)
    except (OSError, subprocess.SubprocessError):
        return None, "", ""
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def is_filled(v):
    if v is None:
        return False
    if isinstance(v, str):
        return v.strip() != ""
    if isinstance(v, (list, dict)):
        return len(v) > 0
    return True


def has_text(v):
    return isinstance(v, str) and v.strip() != ""


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def jd(v):
    return json.dumps(v, ensure_ascii=False)


def is_env_file(path):
    return os.path.basename(path.rstrip("/")).startswith(".env")


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def write_text(path, text):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def write_json(path, data):
    write_text(path, json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def norm_line(s):
    return " ".join(s.split())


def today():
    return datetime.date.today().isoformat()


def parse_date(s):
    """A date from YYYY-MM-DD (time allowed after it) or dd/mm/yyyy, else None."""
    if not isinstance(s, str):
        return None
    s = s.strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}[T ]", s):
        s = s[:10]
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def shown(base, path):
    """The path as the reader should see it: relative to `base` when it is inside."""
    try:
        rel = os.path.relpath(path, base)
    except ValueError:
        return path
    return path if rel.startswith("..") else rel


def path_inside(path):
    parts = path.replace("\\", "/").split("/")
    return bool(path) and not (os.path.isabs(path) or ".." in parts or re.match(r"^[A-Za-z]:", path))


def locate(args):
    repo = os.path.abspath(args.repo) if args.repo else os.getcwd()
    if not os.path.isdir(repo):
        usage_exit("--repo is not a folder: %s" % repo)
    data = os.path.abspath(args.data) if args.data else os.path.join(repo, DATA_REL)
    return repo, data


def load_data(path, rep):
    """The parsed map, or None after reporting data-missing or json-invalid."""
    if not os.path.isfile(path):
        rep.fail("data-missing", path, "no map here; create one with: journey_map.py init --name \"<product>\" "
                                       "(or pass --data FILE)")
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except ValueError as e:
        where = "%s:%d" % (path, e.lineno) if isinstance(e, json.JSONDecodeError) else path
        rep.fail("json-invalid", where, "not valid JSON (%s)" % str(e).split("\n")[0])
        return None
    if not isinstance(data, dict):
        rep.fail("json-invalid", path, "the map must be a JSON object with the keys of the format")
        return None
    return data


def dicts(data, key):
    v = data.get(key)
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def obj_of(v):
    return v if isinstance(v, dict) else {}


def project_of(data):
    return data.get("project") if isinstance(data.get("project"), dict) else {}


def main_branch(data):
    b = project_of(data).get("branch")
    return b.strip() if has_text(b) else "main"


# ---------------------------------------------------------------- git
class Git(object):
    """Read-only questions to git. `ok` is False outside a work tree or without the program."""

    def __init__(self, repo):
        self.repo = repo
        self.ok = False
        self.prefix = ""
        self._refs = {}
        self._exists = {}
        if shutil.which("git") is None:
            return
        rc, out, _ = run(["git", "-C", repo, "rev-parse", "--is-inside-work-tree", "--show-prefix"])
        lines = out.split("\n")
        if rc == 0 and lines and lines[0].strip() == "true":
            self.ok = True
            self.prefix = lines[1].strip() if len(lines) > 1 else ""

    def ref(self, branch):
        """refs/heads/<branch> when it exists, else refs/remotes/origin/<branch>; None for a name git would
        read as an option."""
        if not isinstance(branch, str) or not re.match(r"^[A-Za-z0-9._/@+][A-Za-z0-9._/@+-]*$", branch):
            return None
        if branch not in self._refs:
            rc, _, _ = run(["git", "-C", self.repo, "show-ref", "--verify", "--quiet", "refs/heads/" + branch])
            self._refs[branch] = ("refs/heads/" if rc == 0 else "refs/remotes/origin/") + branch
        return self._refs[branch]

    def exists(self, branch, path):
        key = (branch, path)
        if key not in self._exists:
            ref = self.ref(branch)
            rc = 1
            if ref:
                rc, _, _ = run(["git", "-C", self.repo, "cat-file", "-e", "%s:%s%s" % (ref, self.prefix, path)])
            self._exists[key] = rc == 0
        return self._exists[key]

    def show(self, branch, path):
        ref = self.ref(branch)
        if not ref:
            return None
        rc, out, _ = run(["git", "-C", self.repo, "show", "%s:%s%s" % (ref, self.prefix, path)])
        return out if rc == 0 else None

    def has_commit(self, h):
        rc, _, _ = run(["git", "-C", self.repo, "cat-file", "-e", "%s^{commit}" % h])
        return rc == 0

    def last_commit(self, branch, path):
        """(full hash, short hash, YYYY-MM-DD) of the last commit of `path` on `branch`, or None."""
        ref = self.ref(branch)
        if not ref:
            return None
        rc, out, _ = run(["git", "-C", self.repo, "log", "-1", "--format=%H %h %ad", "--date=short", ref,
                          "--", path])
        parts = out.split()
        return tuple(parts) if rc == 0 and len(parts) == 3 else None

    def branches(self):
        rc, out, _ = run(["git", "-C", self.repo, "branch", "-a", "--format=%(refname:short)"])
        if rc != 0:
            return []
        return [b.strip() for b in out.split("\n") if b.strip() and not b.strip().endswith("/HEAD")]

    def head(self):
        rc, out, _ = run(["git", "-C", self.repo, "rev-parse", "--short", "HEAD"])
        return out.strip() if rc == 0 else ""


# ---------------------------------------------------------------- reading the repo (manifests, inventory)
def walk_all(repo):
    """(relative path with /, full path, size) of every file, outside the skipped folders. Never a .env* file."""
    for root, dirs, files in os.walk(repo):
        rel_root = os.path.relpath(root, repo)
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith(".git"))
        for name in sorted(files):
            if name.startswith(".env") or name == ".DS_Store":
                continue
            full = os.path.join(root, name)
            try:
                if not os.path.isfile(full):
                    continue
                size = os.path.getsize(full)
            except OSError:
                continue
            yield os.path.normpath(os.path.join(rel_root, name)).replace(os.sep, "/"), full, size


def walk_files(repo, everything=None):
    """The files worth reading as code (at most MAX_BYTES each)."""
    for rel, full, size in (everything if everything is not None else walk_all(repo)):
        if size <= MAX_BYTES:
            yield rel, full


def manifest_kind(rel):
    base = rel.rsplit("/", 1)[-1]
    if base == "package.json":
        return "npm"
    if re.match(r"^requirements.*\.txt$", base):
        return "pip"
    if base == "pyproject.toml":
        return "pyproject"
    return None


def py_name(spec):
    m = re.match(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)", spec)
    return m.group(1).lower().replace("_", "-") if m else None


def read_manifest(kind, full):
    """[(dependency name, line)] of one manifest; text patterns only, no TOML parser."""
    try:
        text = read_text(full)
    except OSError:
        return []
    lines = text.split("\n")
    out = []
    if kind == "npm":
        try:
            pkg = json.loads(text)
        except ValueError:
            return []
        if not isinstance(pkg, dict):
            return []
        for key in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
            group = pkg.get(key)
            if not isinstance(group, dict):
                continue
            for name in group:
                pat = re.compile(r"\"%s\"\s*:" % re.escape(name))
                ln = next((i for i, l in enumerate(lines, 1) if pat.search(l)), 1)
                out.append((name.lower(), ln))
    elif kind == "pip":
        for i, l in enumerate(lines, 1):
            l = l.split("#", 1)[0].strip()
            if not l or l.startswith("-"):
                continue
            name = py_name(l)
            if name:
                out.append((name, i))
    else:
        section, in_array = "", False
        for i, l in enumerate(lines, 1):
            bare = l.split("#", 1)[0] if "\"" not in l and "'" not in l else l
            m = re.match(r"^\s*\[+\s*([^\]]+?)\s*\]+\s*$", bare)
            if m and not in_array:
                section = m.group(1).strip().strip("\"'")
                continue
            if in_array:
                rest = bare
            else:
                m = re.match(r"^\s*([A-Za-z0-9_.\"'-]+)\s*=\s*(.*)$", bare)
                if not m:
                    continue
                key, rest = m.group(1).strip("\"'"), m.group(2)
                if re.match(r"^tool\.poetry\.(.+\.)?(dev-)?dependencies$", section):
                    name = py_name(key)
                    if name and name != "python":
                        out.append((name, i))
                    continue
                listed = key in ("dependencies", "dev-dependencies") or section in (
                    "project.optional-dependencies", "dependency-groups")
                if not listed or not rest.lstrip().startswith("["):
                    continue
            for q in re.findall(r"\"([^\"]*)\"|'([^']*)'", rest):
                name = py_name(q[0] or q[1])
                if name:
                    out.append((name, i))
            in_array = "]" not in re.sub(r"\"[^\"]*\"|'[^']*'", "", rest)
    seen, uniq = set(), []
    for name, ln in out:
        if name not in seen:
            seen.add(name)
            uniq.append((name, ln))
    return uniq


def collect_manifests(repo, files=None):
    out = []
    for rel, full in (files if files is not None else walk_files(repo)):
        kind = manifest_kind(rel)
        if kind:
            out.append({"path": rel, "kind": kind, "deps": read_manifest(kind, full)})
    return out


def dep_names(manifests):
    return set(name for m in manifests for name, _ in m["deps"])


def in_list(name, known):
    for k in known:
        if k.endswith("/*"):
            if name.startswith(k[:-1]):
                return True
        elif name == k:
            return True
    return False


def named_stack(text):
    """[(name as written in the table, entry)] of the STACK entries named in one technology string.
    Longest names first, and a matched span is blanked, so `react` does not fire inside `React Query`."""
    low = text.lower()
    hits = []
    for name, entry in STACK_NAMES:
        pat = r"(?<![\w@/.-])" + re.escape(name) + r"(?!\w)"
        if re.search(pat, low):
            low = re.sub(pat, lambda m: " " * len(m.group(0)), low)
            if all(e is not entry for _, e in hits):
                hits.append((name, entry))
    return hits


def stack_present(entry, deps, repo):
    _, packages, prefixes = entry
    if any(p in deps for p in packages):
        return True
    if any(d.startswith(pre) for d in deps for pre in prefixes):
        return True
    return "supabase" in entry[0] and os.path.isdir(os.path.join(repo, "supabase"))


def next_route(parts, marker):
    """The URL of a Next.js file from its folders after the last `marker` folder (`app` or `pages`)."""
    idx = len(parts) - 1 - parts[::-1].index(marker)
    segs = [s for s in parts[idx + 1:] if not (s.startswith("(") and s.endswith(")")) and not s.startswith("@")]
    return "/" + "/".join(segs)


def in_comment(text, pos):
    """True when the line that holds `pos` is a comment line (a commented-out example is not a fact)."""
    start = text.rfind("\n", 0, pos) + 1
    return text[start:pos].lstrip().startswith(COMMENT_STARTS) or text[start:].lstrip().startswith(COMMENT_STARTS)


def live(pattern, text):
    return (m for m in pattern.finditer(text) if not in_comment(text, m.start()))


def sniff(full, size=4096):
    try:
        with open(full, "rb") as fh:
            return fh.read(size).decode("utf-8", "replace")
    except OSError:
        return ""


def looks_like_transcript(text):
    if text.lstrip().startswith("WEBVTT") or "-->" in text[:2000]:
        return True
    lines = [l for l in text.split("\n")[:40] if l.strip()]
    return sum(1 for l in lines if RE_SPEAKER_LINE.match(l)) >= 3


def looks_like_tracker(rel, head):
    low = rel.lower()
    if low.endswith((".csv", ".tsv")):
        first = head.split("\n", 1)[0].lower().replace("﻿", "")
        cols = set(c.strip().strip("\"'") for c in re.split(r"[,;\t]", first))
        return any(all(s in cols for s in sign) for sign in TRACKER_SIGNS)
    if low.endswith(".json"):
        h = head.lower()
        return bool(re.search(r"\"(issues|tasks|cards|items)\"\s*:", h)) and bool(
            re.search(r"\"(status|state|idlist|summary|fields)\"\s*:", h))
    return False


def classify_document(rel, full):
    """One of transcript, tracker, spec, design, sheet, doc, or None for code and other files."""
    low = rel.lower()
    ext = os.path.splitext(low)[1]
    name = low.rsplit("/", 1)[-1]
    if ext in TRANSCRIPT_EXT:
        return "transcript"
    if ext in (".csv", ".tsv", ".json"):
        head = sniff(full)
        if looks_like_tracker(rel, head):
            return "tracker"
        if ext == ".json":
            return "transcript" if RE_TRANSCRIPT_NAME.search(name) and re.search(r"\"(speaker|segments)\"", head) else None
        return "sheet"
    if ext in SHEET_EXT:
        return "sheet"
    if ext in DESIGN_EXT:
        return "design"
    if ext in DOC_EXT:
        if ext in (".txt", ".md", ".markdown") and (RE_TRANSCRIPT_NAME.search(name) or looks_like_transcript(sniff(full))):
            if looks_like_transcript(sniff(full)) or ext == ".txt":
                return "transcript"
        if ext == ".docx" and RE_TRANSCRIPT_NAME.search(name):
            return "transcript"
        if name in ("readme.md", "changelog.md", "license.md", "contributing.md", "agents.md", "claude.md"):
            return "doc"
        return "spec" if RE_SPEC_NAME.search(name) else "doc"
    return None


def scan_documents(everything):
    out = dict((k, []) for k in ("transcript", "tracker", "spec", "design", "sheet", "doc"))
    for rel, full, size in everything:
        if "/" in rel and rel.split("/")[0] in ("docs",) and rel.startswith("docs/journey-map/"):
            continue
        kind = classify_document(rel, full)
        if kind:
            out[kind].append({"path": rel, "bytes": size})
    return out


def scan_repo(repo):
    """Read-only facts of a folder for `inventory`: code facts and documents by kind."""
    everything = list(walk_all(repo))
    files = list(walk_files(repo, everything))
    manifests = collect_manifests(repo, files)
    deps = dep_names(manifests)
    screens, routes, tables, env, hosts = [], [], [], {}, {}
    code_files = 0

    def add_env(name, where):
        env.setdefault(name, [])
        if where not in env[name]:
            env[name].append(where)

    for rel, full in files:
        ext = os.path.splitext(rel)[1].lower()
        parts = rel.split("/")
        stem = os.path.splitext(parts[-1])[0]
        text = None
        if ext in JS_EXT or ext in (".py", ".sql", ".prisma", ".rb", ".go", ".php", ".java", ".kt", ".cs", ".swift",
                                    ".vue", ".svelte"):
            code_files += 1
        if ext in JS_EXT or ext in (".py", ".sql", ".prisma"):
            try:
                text = read_text(full)
            except OSError:
                text = None
        if ext in (".tsx", ".jsx", ".ts", ".js") and "app" in parts[:-1] and stem == "page":
            screens.append({"path": next_route(parts[:-1], "app"), "where": rel + ":1", "via": "Next app"})
        if ext in (".ts", ".js") and "app" in parts[:-1] and stem == "route":
            methods = sorted(set(RE_NEXT_METHOD.findall(text or ""))) or ["*"]
            for m in methods:
                routes.append({"method": m, "path": next_route(parts[:-1], "app"), "where": rel + ":1"})
        if (ext in (".tsx", ".jsx", ".ts", ".js") and "next" in deps and "pages" in parts[:-1]
                and not stem.startswith("_")):
            after = parts[len(parts) - 1 - parts[::-1].index("pages"):]
            if len(after) < 2 or after[1] != "api":
                tail = parts[:-1] + ([] if stem == "index" else [stem])
                screens.append({"path": next_route(tail, "pages"), "where": rel + ":1", "via": "Next pages"})
        if text is None:
            continue
        if ext in (".tsx", ".jsx"):
            for m in live(RE_SCREEN, text):
                screens.append({"path": m.group(1), "where": "%s:%d" % (rel, line_of(text, m.start())),
                                "via": "Route"})
        if ext in JS_EXT:
            for m in live(RE_JS_ROUTE, text):
                if m.group(2).startswith(("/", "*")):
                    routes.append({"method": m.group(1).upper(), "path": m.group(2),
                                   "where": "%s:%d" % (rel, line_of(text, m.start()))})
            for m in live(RE_JS_USE, text):
                if m.group(1).startswith("/"):
                    routes.append({"method": "USE", "path": m.group(1),
                                   "where": "%s:%d" % (rel, line_of(text, m.start()))})
            for m in live(RE_JS_TABLE, text):
                tables.append({"name": m.group(2), "where": "%s:%d" % (rel, line_of(text, m.start())),
                               "via": m.group(1)})
            for k, pat in enumerate(RE_JS_ENV):
                for m in pat.finditer(text):
                    if k == 2 and m.group(1) in VITE_BUILTIN_ENV:
                        continue
                    add_env(m.group(1), "%s:%d" % (rel, line_of(text, m.start())))
            for m in RE_ENV_PARAM.finditer(text):
                add_env(m.group(1), "%s:%d" % (rel, line_of(text, m.start())))
        elif ext == ".py":
            for m in live(RE_PY_ROUTE, text):
                routes.append({"method": m.group(1).upper(), "path": m.group(2),
                               "where": "%s:%d" % (rel, line_of(text, m.start()))})
            for m in live(RE_PY_TABLE, text):
                tables.append({"name": m.group(1), "where": "%s:%d" % (rel, line_of(text, m.start())),
                               "via": "SQLAlchemy"})
            for pat in RE_PY_ENV:
                for m in pat.finditer(text):
                    add_env(m.group(1), "%s:%d" % (rel, line_of(text, m.start())))
        elif ext == ".sql":
            for m in live(RE_SQL_TABLE, text):
                tables.append({"name": re.sub(r"[\"`\[\]]", "", m.group(1)),
                               "where": "%s:%d" % (rel, line_of(text, m.start())), "via": "SQL"})
        elif ext == ".prisma":
            for m in RE_PRISMA_MODEL.finditer(text):
                tables.append({"name": m.group(1), "where": "%s:%d" % (rel, line_of(text, m.start())),
                               "via": "Prisma"})
        if ext in JS_EXT or ext == ".py":
            if not re.search(r"\.(test|spec)\.|(^|/)tests?/", rel):
                for m in live(RE_HOST, text):
                    host = m.group(1).lower()
                    if host not in LOCAL_HOSTS and not host.endswith((".local", ".test", ".invalid")):
                        hosts.setdefault(host, [])
                        if len(hosts[host]) < 3:
                            hosts[host].append("%s:%d" % (rel, line_of(text, m.start())))
    services, ai = [], []
    for man in manifests:
        for name, ln in man["deps"]:
            where = "%s:%d" % (man["path"], ln)
            if in_list(name, SERVICES):
                services.append({"name": name, "where": where})
            if in_list(name, AI_SDKS):
                ai.append({"name": name, "where": where})
    return {
        "files": len(everything), "code_files": code_files,
        "manifests": [{"path": m["path"], "deps": [{"name": n, "where": "%s:%d" % (m["path"], ln)}
                                                    for n, ln in m["deps"]]} for m in manifests],
        "screens": screens, "routes": routes, "tables": tables, "services": services, "ai": ai,
        "env": [{"name": n, "where": env[n][:5]} for n in sorted(env)],
        "hosts": [{"name": h, "where": hosts[h]} for h in sorted(hosts)],
        "documents": scan_documents(everything),
    }


# ---------------------------------------------------------------- cloud repos
def cache_root():
    base = os.environ.get("JOURNEY_MAPPER_CACHE") or os.path.join(
        os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache"), "journey-mapper")
    return os.path.join(base, "repos")


def cache_name(url):
    """A folder name for a repo URL: host/owner/name, without credentials or .git."""
    u = re.sub(r"^[a-z+]+://", "", url.strip())
    u = re.sub(r"^[^@/]+@", "", u)  # user@ or token@
    u = u.replace(":", "/").rstrip("/")
    u = re.sub(r"\.git$", "", u)
    parts = [re.sub(r"[^A-Za-z0-9._-]", "-", p) for p in u.split("/") if p and p not in (".", "..")]
    return os.path.join(*parts[-3:]) if parts else "repo"


def github_slug(url):
    m = re.match(r"^(?:https://|git@|ssh://git@)github\.com[/:]([^/]+)/([^/#?]+?)(?:\.git)?/?$", url.strip())
    return "%s/%s" % (m.group(1), m.group(2)) if m else None

# ---------------------------------------------------------------- transcripts
RE_CUE_TIME = re.compile(r"^\s*(\d{1,2}:)?(\d{1,2}):(\d{2})[.,]\d{1,3}\s*-->\s*")
RE_VOICE = re.compile(r"<v(?:\.[^ >]*)?\s+([^>]+)>")
RE_TAG = re.compile(r"</?[a-zA-Z][^>]*>")
RE_INLINE_SPEAKER = re.compile(r"^([A-ZÀ-Þ][\w .'À-ſ()-]{0,40}):\s+(.*)$")
RE_TXT_STAMP = re.compile(r"^\s*\[?\(?((?:\d{1,2}:)?\d{1,2}:\d{2})(?:[.,]\d+)?\)?\]?\s*[-|]?\s*(.*)$")


def hms(seconds):
    seconds = int(seconds)
    return "%02d:%02d:%02d" % (seconds // 3600, seconds % 3600 // 60, seconds % 60)


def stamp_of(text):
    """Seconds of a timestamp like 01:02:03, 1:02 or 00:01:02.500, else None."""
    m = re.match(r"^\s*(?:(\d{1,2}):)?(\d{1,2}):(\d{2})(?:[.,]\d+)?", text or "")
    if not m:
        return None
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3))


def cues_from_subtitles(text):
    """[(seconds or None, speaker or "", text)] from WebVTT or SubRip."""
    out = []
    blocks = re.split(r"\n\s*\n", text.replace("\r\n", "\n").replace("\r", "\n"))
    for block in blocks:
        lines = [l for l in block.split("\n") if l.strip()]
        if not lines:
            continue
        if lines[0].strip().startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            continue
        at = None
        body = []
        for l in lines:
            if "-->" in l:
                at = stamp_of(l.split("-->")[0])
            elif at is None and re.match(r"^\s*\d+\s*$", l):
                continue  # SRT index or numeric cue id
            elif at is None and not body and "-->" not in l and len(lines) > 1 and "-->" in lines[min(1, len(lines) - 1)]:
                continue  # VTT cue identifier
            else:
                body.append(l.strip())
        if not body:
            continue
        joined = " ".join(body)
        speaker = ""
        m = RE_VOICE.search(joined)
        if m:
            speaker = m.group(1).strip()
        joined = norm_line(RE_TAG.sub("", joined))
        if not speaker:
            m = RE_INLINE_SPEAKER.match(joined)
            if m:
                speaker, joined = m.group(1).strip(), m.group(2).strip()
        if joined:
            out.append((at, speaker, joined))
    return out


def cues_from_plain(text):
    out = []
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        l = raw.strip()
        if not l:
            continue
        at = None
        m = RE_TXT_STAMP.match(l)
        if m and m.group(2):
            at, l = stamp_of(m.group(1)), m.group(2).strip()
        speaker = ""
        m = RE_INLINE_SPEAKER.match(l)
        if m and len(m.group(2)) > 0:
            speaker, l = m.group(1).strip(), m.group(2).strip()
        out.append((at, speaker, l))
    return out


def find_records(node, depth=0):
    """The first list of dicts found in a JSON document (breadth first, a few levels deep)."""
    if isinstance(node, list) and node and all(isinstance(x, dict) for x in node[:20]):
        return node
    if depth > 4:
        return None
    if isinstance(node, dict):
        for key in ("segments", "utterances", "transcript", "entries", "items", "messages", "results", "data",
                    "issues", "tasks", "cards", "nodes"):
            if key in node:
                found = find_records(node[key], depth + 1)
                if found:
                    return found
        for v in node.values():
            found = find_records(v, depth + 1)
            if found:
                return found
    return None


def pick(rec, names):
    low = dict((str(k).lower(), v) for k, v in rec.items())
    for n in names:
        if n in low and low[n] not in (None, ""):
            return low[n]
    return None


def cues_from_json(text):
    try:
        doc = json.loads(text)
    except ValueError:
        return None
    if isinstance(doc, dict) and isinstance(doc.get("transcript"), str):
        return cues_from_plain(doc["transcript"])
    recs = find_records(doc)
    if not recs:
        return None
    out = []
    for r in recs:
        words = pick(r, ("text", "content", "transcript", "utterance", "words", "message"))
        if isinstance(words, list):
            words = " ".join(str(w.get("text", w.get("word", ""))) if isinstance(w, dict) else str(w) for w in words)
        if not isinstance(words, str) or not words.strip():
            continue
        who = pick(r, ("speaker", "speaker_name", "name", "source", "participant", "author"))
        if isinstance(who, dict):
            who = who.get("name") or who.get("id")
        at = pick(r, ("start", "start_time", "starttime", "timestamp", "offset", "time"))
        secs = None
        if isinstance(at, (int, float)) and not isinstance(at, bool):
            secs = at / 1000.0 if at > 36000 * 10 else at  # milliseconds when absurdly large for seconds
        elif isinstance(at, str):
            secs = stamp_of(at)
        out.append((secs, str(who or "").strip(), norm_line(words)))
    return out


def text_of_docx(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", "replace")
    paras = []
    for p in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
        bits = re.findall(r"<w:t(?: [^>]*)?>(.*?)</w:t>", p, re.S)
        line = "".join(bits)
        for a, b in (("&lt;", "<"), ("&gt;", ">"), ("&quot;", "\""), ("&apos;", "'"), ("&amp;", "&")):
            line = line.replace(a, b)
        paras.append(line)
    return "\n".join(paras)


def read_transcript(path):
    """[(seconds or None, speaker, text)] of one transcript file. Raises ValueError for a format it cannot read."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return cues_from_plain(text_of_docx(path))
    if ext in (".pdf", ".doc", ".pages", ".odt", ".rtf"):
        raise ValueError("%s files are not read here; export the transcript as .txt, .vtt, .srt or .docx" % ext)
    text = read_text(path)
    if ext in (".vtt", ".srt") or text.lstrip().startswith("WEBVTT") or "-->" in text[:3000]:
        return cues_from_subtitles(text)
    if ext == ".json":
        cues = cues_from_json(text)
        if cues is None:
            raise ValueError("no list of utterances found in this JSON")
        return cues
    return cues_from_plain(text)


def merge_cues(cues):
    """Consecutive cues of the same speaker become one line (subtitle files cut sentences in pieces)."""
    out = []
    for at, who, txt in cues:
        if out and who and out[-1][1] == who:
            out[-1] = (out[-1][0], who, out[-1][2] + " " + txt)
        else:
            out.append((at, who, txt))
    return out


def render_transcript(name, cues):
    lines = ["# Transcript: %s" % name, "# Normalized by journey_map.py on %s. One line per turn: [time] Speaker: words."
             % today(), ""]
    for at, who, txt in cues:
        head = "[%s] " % hms(at) if at is not None else ""
        lines.append("%s%s%s" % (head, (who + ": ") if who else "", txt))
    return "\n".join(lines) + "\n"


QUOTE_FOLD = {"‘": "'", "’": "'", "‚": "'", "‛": "'", "“": "\"", "”": "\"",
              "„": "\"", "–": "-", "—": "-", "−": "-", " ": " ", "…": "..."}


def fold(text):
    """Text compared for a quote: lower case, one kind of quote mark and dash, single spaces."""
    t = "".join(QUOTE_FOLD.get(ch, ch) for ch in text).lower()
    return " ".join(t.split())


def quote_found(quote, haystack_folded):
    """True when the quote's words are in the text, in order; '...' marks a gap."""
    parts = [p.strip(" \"'") for p in fold(quote).split("...")]
    pos = 0
    for p in parts:
        if len(p) < 3:
            continue
        i = haystack_folded.find(p, pos)
        if i < 0:
            return False
        pos = i + len(p)
    return True


# ---------------------------------------------------------------- tracker exports
STATUS_STAGE = {
    "backlog": ("backlog", "icebox", "triage", "new", "ideas", "idea", "to be planned", "unplanned", "parked",
                "someday", "inbox", "caixa de entrada", "ideias"),
    "todo": ("to do", "todo", "to-do", "ready", "ready for development", "ready for dev", "selected for development",
             "planned", "next", "up next", "open", "not started", "pending", "scheduled", "a fazer", "pendente",
             "para fazer", "não iniciado", "nao iniciado", "planejado"),
    "doing": ("in progress", "doing", "in development", "in dev", "started", "active", "wip", "working on it",
              "implementing", "building", "em andamento", "fazendo", "em progresso", "em desenvolvimento"),
    "review": ("in review", "review", "code review", "qa", "testing", "in testing", "ready for qa", "in qa",
               "ready for review", "pr open", "awaiting review", "verify", "validation", "em revisão", "em revisao",
               "em teste", "validação", "validacao", "homologação", "homologacao"),
    "done": ("done", "closed", "complete", "completed", "resolved", "merged", "finished", "accepted", "concluído",
             "concluido", "feito", "finalizado", "pronto", "fechado", "entregue"),
    "released": ("released", "deployed", "shipped", "live", "in production", "production", "em produção",
                 "em producao", "publicado", "no ar"),
    "canceled": ("canceled", "cancelled", "won't do", "wont do", "won't fix", "wontfix", "duplicate", "rejected",
                 "not planned", "archived", "obsolete", "cancelado", "descartado", "arquivado"),
}
STATUS_LOOKUP = dict((w, stage) for stage, words in STATUS_STAGE.items() for w in words)
KEY_COLS = ("issue key", "key", "custom task id", "task custom id", "identifier", "task id", "item id", "issue id",
            "card id", "number", "id", "#", "short link", "shortlink")
TITLE_COLS = ("summary", "title", "task name", "item name", "card name", "issue title", "name", "subject")
STATUS_COLS = ("status", "state", "status name", "stage", "board column", "column", "list name", "list",
               "section/column", "section")
URL_COLS = ("url", "link", "task url", "permalink", "html_url", "issue url", "web url", "web_url", "shorturl")
UPDATED_COLS = ("updated", "updated at", "updatedat", "date updated", "last updated", "modified", "updated_at",
                "date_updated", "dateLastActivity".lower())
DONE_COLS = ("completed", "done", "is done", "closed")
DONEAT_COLS = ("completed at", "completedat", "resolved", "resolution date", "done at", "closed at", "date closed",
               "date_done", "date done", "completed_at")
TOOL_GUESS = (("jira", ("issue key", "issue type")), ("clickup", ("task id", "task name")),
              ("asana", ("section/column",)), ("linear", ("identifier",)), ("trello", ("card name", "list name")),
              ("monday", ("item id",)))


def norm_status(s):
    return " ".join(str(s).replace("_", " ").replace("-", " ").lower().split()).replace("won t", "won't")


def flatten(rec, depth=0):
    """A flat dict of lower-cased keys; nested {name|status|title|value} objects collapse to their text."""
    out = {}
    for k, v in rec.items():
        key = str(k).strip().lower()
        if isinstance(v, dict):
            text = None
            for sub in ("name", "status", "title", "value", "label", "text"):
                if isinstance(v.get(sub), (str, int, float)) and not isinstance(v.get(sub), bool):
                    text = v[sub]
                    break
            if text is not None:
                out.setdefault(key, text)
            if depth < 2 and key in ("fields", "content", "properties", "data", "issue"):
                for k2, v2 in flatten(v, depth + 1).items():
                    out.setdefault(k2, v2)
        elif isinstance(v, list):
            if v and all(isinstance(x, (str, int, float)) for x in v):
                out.setdefault(key, ", ".join(str(x) for x in v))
        else:
            out.setdefault(key, v)
    return out


def read_tracker_rows(path):
    """(list of flat row dicts, tool guessed from the shape or None). Raises ValueError when unreadable."""
    ext = os.path.splitext(path)[1].lower()
    raw = read_text(path).lstrip("﻿")
    if ext == ".json" or raw.lstrip().startswith(("[", "{")):
        try:
            doc = json.loads(raw)
        except ValueError as e:
            raise ValueError("not valid JSON: %s" % str(e).split("\n")[0])
        if isinstance(doc, dict) and isinstance(doc.get("cards"), list) and isinstance(doc.get("lists"), list):
            lists = dict((l.get("id"), l.get("name")) for l in doc["lists"] if isinstance(l, dict))
            rows = []
            for c in doc["cards"]:
                if not isinstance(c, dict):
                    continue
                rows.append({"key": str(c.get("idShort") or c.get("shortLink") or c.get("id") or ""),
                             "title": c.get("name"), "status": "archived" if c.get("closed") else lists.get(c.get("idList"), ""),
                             "url": c.get("shortUrl") or c.get("url"), "updated": c.get("dateLastActivity")})
            return rows, "trello"
        recs = find_records(doc)
        if not recs:
            raise ValueError("no list of tickets found in this JSON")
        rows = [flatten(r) for r in recs]
        tool = None
        if any("fields" in [str(k).lower() for k in r] for r in recs[:5]):
            tool = "jira"
        elif any("statereason" in r or ("number" in r and "state" in r) for r in rows[:5]):
            tool = "github"
        return rows, tool
    sample = raw[:4096]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.reader(io.StringIO(raw), dialect)
    table = [r for r in reader if any(c.strip() for c in r)]
    if not table:
        raise ValueError("the file is empty")
    head = [h.strip().lower() for h in table[0]]
    rows = []
    for r in table[1:]:
        row = {}
        for i, h in enumerate(head):
            if i < len(r) and h and h not in row:
                row[h] = r[i].strip()
        rows.append(row)
    tool = None
    for name, cols in TOOL_GUESS:
        if all(c in head for c in cols):
            tool = name
            break
    return rows, tool


def col_value(row, names):
    for n in names:
        v = row.get(n)
        if v not in (None, "") and not isinstance(v, bool):
            return v
    return None


def normalize_tickets(rows, tool, overrides):
    """(tickets, {status: count} with no stage, {key: count} duplicated)."""
    out, unmapped, seen, dup = [], {}, {}, {}
    for row in rows:
        key = col_value(row, KEY_COLS)
        title = col_value(row, TITLE_COLS)
        if key is None and title is None:
            continue
        status = col_value(row, STATUS_COLS)
        if tool == "github" and status is not None:
            reason = str(row.get("statereason") or "").upper()
            status = "not planned" if reason == "NOT_PLANNED" else ("closed" if str(status).upper() == "CLOSED" else status)
        if status is None:
            done = col_value(row, DONE_COLS)
            done_at = col_value(row, DONEAT_COLS)
            if done is True or str(done).strip().lower() in ("true", "yes", "1", "sim") or done_at:
                status = "done"
            elif done is not None or "completed" in row or "completed at" in row:
                status = "to do"
        if isinstance(key, float) and key.is_integer():
            key = int(key)
        key = str(key if key is not None else title).strip()
        if tool == "github" and re.match(r"^\d+$", key):
            key = "#" + key
        status_txt = str(status).strip() if status is not None else ""
        stage = overrides.get(norm_status(status_txt)) or STATUS_LOOKUP.get(norm_status(status_txt))
        if stage is None:
            unmapped[status_txt or "(empty)"] = unmapped.get(status_txt or "(empty)", 0) + 1
        url = col_value(row, URL_COLS)
        updated = col_value(row, UPDATED_COLS)
        t = {"key": key, "title": str(title or "").strip(), "status": status_txt, "stage": stage or "",
             "url": url if isinstance(url, str) and url.startswith("https://") else "", "tool": tool or "generic"}
        d = parse_date(str(updated)) if updated is not None else None
        if d:
            t["updated"] = d.isoformat()
        if key in seen:
            dup[key] = dup.get(key, 1) + 1
            out[seen[key]] = t
        else:
            seen[key] = len(out)
            out.append(t)
    return out, unmapped, dup


def natural_key(s):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", str(s))]


# ---------------------------------------------------------------- pull requests
def read_prs_file(path):
    """The PR list of a --from file (the JSON array `gh pr list --json ...` prints, or the map's own shape)."""
    if not os.path.isfile(path):
        usage_exit("--from is not a file: %s" % path)
    try:
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
    except ValueError:
        usage_exit("--from must be the JSON of `gh pr list --state all --json %s`" % GH_FIELDS)
    if not isinstance(raw, list) or not all(isinstance(p, dict) for p in raw):
        usage_exit("--from must be a JSON list of pull requests")
    return raw


def fetch_prs(repo, slug=None):
    """(list of gh PR objects, None), or (None, (kind, message))."""
    if shutil.which("gh") is None:
        return None, ("gh-missing", "GitHub's CLI `gh` is not installed (brew install gh, then gh auth login); "
                                    "or pass --from FILE with the PR list")
    cmd = ["gh", "pr", "list", "--state", "all", "--limit", "300", "--json", GH_FIELDS]
    if slug:
        cmd += ["-R", slug]
    rc, out, err = run(cmd, cwd=repo)
    if rc != 0:
        first = (err.strip().split("\n") or [""])[0][:160]
        return None, ("gh-failed", "gh did not answer (%s); run `gh auth login` and check the repo has a GitHub "
                                   "remote, or pass --from FILE" % (first or "no answer"))
    try:
        raw = json.loads(out)
    except ValueError:
        raw = None
    if not isinstance(raw, list):
        return None, ("gh-failed", "gh answered something that is not a list of pull requests")
    return [p for p in raw if isinstance(p, dict)], None


def convert_prs(raw):
    """(entries in the map's shape, [numbers whose state is unknown]). Accepts gh's shape or the map's."""
    out, bad = [], []
    for p in raw:
        n = p.get("number", p.get("n"))
        st = p.get("state")
        state = GH_STATES.get(str(st).upper()) if str(st).upper() in GH_STATES else (st if st in PR_STATES else None)
        if str(st).upper() == "CLOSED" and (p.get("mergedAt") or p.get("merged_at")):
            state = "merged"
        if not is_int(n) or state is None:
            bad.append(n)
            continue
        out.append({"n": n, "title": p.get("title") or "", "state": state,
                    "add": p.get("additions", p.get("add")) or 0, "del": p.get("deletions", p.get("del")) or 0,
                    "files": p.get("changedFiles", p.get("files")) or 0})
    return out, bad

# ---------------------------------------------------------------- check
def file_pairs(piece):
    """([(path, branch)] well formed, [index of a malformed entry]) of a piece's `files`."""
    good, bad = [], []
    files = piece.get("files")
    if not isinstance(files, list):
        return good, bad
    for i, entry in enumerate(files):
        if (isinstance(entry, (list, tuple)) and len(entry) == 2
                and all(isinstance(x, str) and x.strip() for x in entry)):
            good.append((entry[0].strip().rstrip("/") or entry[0], entry[1].strip()))
        else:
            bad.append(i)
    return good, bad


def file_exists(repo, git, path, branch):
    if not path_inside(path):
        return False
    if git.ok:
        return git.exists(branch, path)
    return os.path.exists(os.path.join(repo, path))


def file_content(repo, git, path, branch):
    """Text of a cited file, or None. Never opens a .env* file."""
    if is_env_file(path) or not path_inside(path):
        return None
    if git.ok:
        return git.show(branch, path)
    full = os.path.join(repo, path)
    try:
        return read_text(full) if os.path.isfile(full) else None
    except OSError:
        return None


def percent_keys(node, path, out):
    if isinstance(node, dict):
        for k, v in node.items():
            here = "%s.%s" % (path, k) if path else str(k)
            if isinstance(k, str) and k.strip().lower() in PERCENT_KEYS:
                out.append(here)
            percent_keys(v, here, out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            percent_keys(v, "%s[%d]" % (path, i), out)


def proofs(piece, pr_state, stage):
    """(merged PRs, open PRs, done tickets, active tickets, existing)."""
    prs = [n for n in (piece.get("prs") if isinstance(piece.get("prs"), list) else []) if is_int(n)]
    tks = [k for k in (piece.get("tickets") if isinstance(piece.get("tickets"), list) else []) if isinstance(k, str)]
    merged = [n for n in prs if pr_state.get(n) == "merged"]
    opened = [n for n in prs if pr_state.get(n) == "open"]
    done = [k for k in tks if stage.get(k) in DONE_STAGES]
    active = [k for k in tks if stage.get(k) in ACTIVE_STAGES]
    return merged, opened, done, active, piece.get("existing") is True


def level_rule(piece, level, pr_state, stage):
    """(kind, message) when the level contradicts its proofs, else None."""
    merged, opened, done, active, existing = proofs(piece, pr_state, stage)
    has_prs = bool(piece.get("prs")) if isinstance(piece.get("prs"), list) else False
    has_tks = bool(piece.get("tickets")) if isinstance(piece.get("tickets"), list) else False
    built = bool(merged or done or existing)
    if level >= 2 and not (has_prs or has_tks or existing):
        return ("level-without-proof", "level %d with no proof: no PR, no ticket, no `existing`" % level)
    if (merged or done) and level < 3:
        what = "PR %d is merged" % merged[0] if merged else "ticket %s is %s" % (done[0], stage.get(done[0]))
        return ("level-mismatch", "%s: the level is 3 or more (it is %d); what is still missing goes in `missing`, "
                                  "not in a lower level" % (what, level))
    if level == 2 and not (opened or active):
        return ("level-mismatch", "level 2 means an open PR or a ticket in doing/review, and this piece has neither")
    if (opened or active) and not built and level != 2:
        what = "PR %d is open" % opened[0] if opened else "ticket %s is %s" % (active[0], stage.get(active[0]))
        return ("level-mismatch", "%s and nothing is merged or done: the level is exactly 2 (it is %d)"
                % (what, level))
    if level >= 3 and not built:
        return ("level-mismatch", "level %d needs a merged PR, a done ticket or `existing: true`" % level)
    return None


def open_decision(piece):
    dec = piece.get("decision")
    return isinstance(dec, dict) and dec.get("state") == "open"


def decision_problems(dec):
    out = []
    if not has_text(dec.get("question")):
        out.append("`question` is missing: the choice in one sentence")
    opts = dec.get("options")
    keys = [o["k"] for o in opts if isinstance(o, dict) and has_text(o.get("k"))] if isinstance(opts, list) else []
    whole = (isinstance(opts, list) and 2 <= len(opts) <= 4 and len(keys) == len(opts) and len(set(keys)) == len(keys)
             and all(has_text(o.get(f)) for o in opts for f in ("name", "gain", "cost")))
    if not whole:
        out.append("`options` are 2 to 4, each with `k`, `name`, `gain` and `cost`, no `k` repeated")
    if dec.get("recommended") not in keys:
        out.append("`recommended` is the `k` of one option")
    if dec.get("who") not in DECISION_WHO:
        out.append("`who` is owner (cost, where data lives, vendor lock-in, what was promised) or team")
    elif dec.get("who") == "owner" and not has_text(dec.get("undo")):
        out.append("an owner decision says in `undo` whether it can be undone later")
    st = dec.get("state")
    if st not in DECISION_STATES:
        out.append("`state` is open or taken")
    elif st == "taken" and not (dec.get("chosen") in keys and is_filled(dec.get("d")) and is_filled(dec.get("by"))):
        out.append("a taken decision has `chosen` (an option's `k`), `d` (the date) and `by` (who decided)")
    return out


def page_data(html):
    m = DATA_OPEN_RE.search(html)
    end = SCRIPT_CLOSE_RE.search(html, m.end()) if m else None
    if not end:
        return None
    try:
        return json.loads(html[m.end():end.start()])
    except ValueError:
        return None


def check_map(data, repo, data_path, rep, stale=False):
    """Every rule of references/format.md. Adds findings and signals to `rep` and sets the summary."""
    git = Git(repo)
    map_dir = os.path.dirname(data_path)
    if not git.ok:
        rep.signal("no-git", repo, "not a git repo (or git is missing): files were looked up in the folder; "
                                   "branches and commits were not checked")

    def top_list(key, required):
        v = data.get(key)
        if v is None:
            if required:
                rep.fail("field-missing", key, "the map has no `%s` list" % key)
            return []
        if not isinstance(v, list):
            rep.fail("json-invalid", key, "`%s` must be a list" % key)
            return []
        return v

    schema = data.get("schema")
    if not is_int(schema) or schema not in SCHEMAS:
        rep.fail("schema-unknown", "schema", "this tool reads `schema: 1`; the map says %s" % jd(schema))
    proj = project_of(data)
    lacking = [k for k in ("name", "customer", "team") if not has_text(proj.get(k))]
    if lacking:
        rep.fail("project-incomplete", "project", "missing %s (the page uses these words in its labels)"
                 % ", ".join("`%s`" % k for k in lacking))
    if is_filled(proj.get("lang")) and proj.get("lang") not in LANGS:
        rep.fail("project-incomplete", "project.lang", "`lang` is en or pt")
    hits = []
    percent_keys(data, "", hits)
    for where in hits:
        rep.fail("percent-invented", where, "no percentages on the map: the level ruler is the only measure; "
                                            "remove this key")

    # sources
    sources = top_list("sources", False)
    if not sources:
        rep.signal("no-sources", "sources", "the map does not say what was read to draw it; add one `sources` "
                                            "entry per input (repo, folder, transcript, tracker)")
    for i, s in enumerate(sources):
        if not (isinstance(s, dict) and s.get("kind") in SOURCE_KINDS and has_text(s.get("ref"))
                and parse_date(s.get("read")) is not None):
            rep.fail("source-incomplete", "sources[%d]" % i, "a source is {kind: repo|folder|transcript|tracker, "
                                                            "ref, read: YYYY-MM-DD, note}")

    # columns
    col_keys = []
    columns = top_list("columns", True)
    for i, c in enumerate(columns):
        if not isinstance(c, dict):
            rep.fail("json-invalid", "columns[%d]" % i, "each column is an object")
            continue
        k = c.get("k")
        label = "column %s" % (k if has_text(k) else "#%d" % (i + 1))
        lacking = [f for f in ("k", "name", "action", "evidence") if not has_text(c.get(f))]
        if lacking:
            rep.fail("column-incomplete", label, "missing %s (`action` is what the person does at this step, "
                     "`evidence` what they touch)" % ", ".join("`%s`" % f for f in lacking))
        if has_text(k):
            if re.search(r"\s", k) or k == TOOL_COLUMN:
                rep.fail("column-incomplete", label, "`k` has no spaces and is not `foundation`")
            if k in col_keys:
                rep.fail("id-duplicate", label, "column repeated")
            col_keys.append(k)
    if isinstance(data.get("columns"), list) and not 3 <= len(columns) <= 12:
        rep.fail("columns-count", "columns", "the map has %d column(s); it takes 3 to 12 steps of the person served"
                 % len(columns))

    # pull requests and tickets
    pr_state = {}
    for i, p in enumerate(top_list("prs", True)):
        if not isinstance(p, dict) or not is_int(p.get("n")):
            rep.fail("field-missing", "prs[%d]" % i, "each PR is an object with `n`, its number")
            continue
        n = p["n"]
        st = p.get("state")
        if st not in PR_STATES:
            rep.fail("pr-state-unknown", "PR %d" % n, "state %s; use open, merged or closed" % jd(st))
            st = None
        if n in pr_state:
            rep.fail("id-duplicate", "PR %d" % n, "PR repeated in `prs`")
        pr_state[n] = st
    stage = {}
    for i, t in enumerate(top_list("tickets", False)):
        if not isinstance(t, dict) or not has_text(t.get("key")):
            rep.fail("field-missing", "tickets[%d]" % i, "each ticket is an object with `key`")
            continue
        key = t["key"]
        if t.get("stage") not in STAGES:
            rep.fail("ticket-stage-unknown", "ticket %s" % key, "stage %s; use %s" % (jd(t.get("stage")),
                                                                                      ", ".join(STAGES)))
        if key in stage:
            rep.fail("id-duplicate", "ticket %s" % key, "ticket repeated in `tickets`")
        stage[key] = t.get("stage")

    # pieces
    manifests = collect_manifests(repo)
    deps = dep_names(manifests)
    pieces, ids, filled, by_id = [], set(), set(), {}
    per_level = [0, 0, 0, 0, 0]
    waiting, ticket_only = [], []
    for idx, it in enumerate(top_list("pieces", True)):
        if not isinstance(it, dict):
            rep.fail("json-invalid", "pieces[%d]" % idx, "each piece is an object")
            continue
        pid = it.get("id")
        who = pid if has_text(pid) else "pieces[%d]" % idx
        pieces.append((who, it))
        undecided = open_decision(it)
        for f in REQUIRED:
            if f not in it:
                if not (undecided and f in OPEN_DECISION_FREE):
                    rep.fail("field-missing", who, "missing `%s`" % f)
            elif f in LIST_FIELDS and not isinstance(it[f], list):
                rep.fail("field-missing", who, "`%s` is a list (empty when there is none)" % f)
            elif f not in ("prs", "files", "deps", "level") and not is_filled(it[f]):
                if not (undecided and f in OPEN_DECISION_FREE) and f not in ("tech", "why"):
                    rep.fail("field-missing", who, "`%s` is empty" % f)
        if has_text(pid):
            if pid in ids:
                rep.fail("id-duplicate", who, "id repeated")
            ids.add(pid)
            by_id.setdefault(pid, it)
        col, lane = it.get("col"), it.get("lane")
        if has_text(col) and col != TOOL_COLUMN and col not in col_keys:
            rep.fail("column-unknown", who, "unknown column %s" % jd(col))
        if has_text(lane):
            if lane != TOOL_LANE and lane not in LANES:
                rep.fail("lane-unknown", who, "unknown lane %s; use %s (or tool, in foundation)"
                         % (jd(lane), ", ".join(LANES)))
            elif lane == TOOL_LANE and col != TOOL_COLUMN:
                rep.fail("lane-unknown", who, "lane `tool` only goes with `col: \"foundation\"`")
            elif lane != TOOL_LANE and col == TOOL_COLUMN:
                rep.fail("lane-unknown", who, "in `foundation` the lane is `tool`")
        if isinstance(col, str) and isinstance(lane, str):
            filled.add((col, lane))
        level = it.get("level")
        level_ok = is_int(level) and 0 <= level <= 4
        if "level" in it and not level_ok:
            rep.fail("level-unknown", who, "level %s is off the ruler: an integer from 0 to 4" % jd(level))
        if level_ok:
            per_level[level] += 1
        if lane == TOOL_LANE and it.get("ceiling") != 3:
            rep.fail("tool-ceiling", who, "a working tool has `ceiling: 3`: it never ships, so it is full at 3")
        if "ceiling" in it:
            ceil = it["ceiling"]
            if not is_int(ceil) or ceil not in (3, 4):
                rep.fail("level-unknown", who, "`ceiling` is 3 or 4 (3 for a working tool)")
            elif level_ok and level > ceil:
                rep.fail("level-above-ceiling", who, "level %d above ceiling %d" % (level, ceil))
        tech = it.get("tech")
        if isinstance(tech, list):
            if not tech and not undecided:
                rep.fail("tech-missing", who, "no technologies: `tech` is a list of [technology, its role here]")
            built_piece = level_ok and (level >= 2 or it.get("existing") is True)
            for j, pair in enumerate(tech):
                if not (isinstance(pair, (list, tuple)) and len(pair) == 2
                        and all(isinstance(x, str) and x.strip() for x in pair)):
                    rep.fail("tech-without-role", who, "tech[%d] is not a pair [technology, its role here]" % j)
                    continue
                if manifests and built_piece and it.get("proposal") is not True:
                    for name, entry in named_stack(pair[0]):
                        if not stack_present(entry, deps, repo):
                            rep.fail("tech-not-in-stack", who, "the card names \"%s\", but no manifest lists %s; "
                                     "write only what the code uses" % (pair[0], " or ".join(entry[1])))
        why = it.get("why")
        if isinstance(why, list) and not any(has_text(x) for x in why) and not undecided:
            rep.fail("why-missing", who, "no reasons: `why` lists the reason for each choice")
        how = it.get("how")
        if has_text(how) and len(how.strip()) < HOW_MIN and not undecided:
            rep.fail("how-too-short", who, "`how` has %d characters; tell how it works, read from the evidence, in "
                     "at least %d (\"already existed\" is not an answer)" % (len(how.strip()), HOW_MIN))
        if isinstance(it.get("prs"), list):
            for n in it["prs"]:
                if not is_int(n) or n not in pr_state:
                    rep.fail("pr-unknown", who, "PR %s is not in the map's `prs`" % jd(n))
        if "tickets" in it:
            if not isinstance(it["tickets"], list):
                rep.fail("json-invalid", who, "`tickets` is a list of ticket keys")
            else:
                for k in it["tickets"]:
                    if not isinstance(k, str) or k not in stage:
                        rep.fail("ticket-unknown", who, "ticket %s is not in the map's `tickets`" % jd(k))
        if level_ok:
            broken = level_rule(it, level, pr_state, stage)
            if broken:
                rep.fail(broken[0], who, broken[1])
            if level == 1 and not has_text(it.get("plan")):
                rep.fail("plan-missing", who, "level 1 needs `plan`: the approved spec or ticket, or the owner's "
                                              "words with the date and where they said them")
            lv = it.get("live")
            if level == 4 and not (isinstance(lv, dict) and is_filled(lv.get("d")) and has_text(lv.get("how"))):
                rep.fail("live-without-evidence", who, "level 4 needs `live` with `d` (the date) and `how` (what was "
                         "opened and what it showed); without that look the piece stays at 3 and `unverified` says so")
            if it.get("proposal") is True and level == 1:
                rep.signal("proposal-at-level-one", who, "Planned (the owner approved it) and still marked as a "
                           "proposal: drop `proposal`, or go back to level 0")
            if it.get("proposal") is True and level >= 2:
                rep.fail("proposal-with-level", who, "a proposal cannot be at level %d" % level)
        dec = it.get("decision")
        if dec is not None and not isinstance(dec, dict):
            rep.fail("json-invalid", who, "`decision` is an object")
        elif isinstance(dec, dict):
            for message in decision_problems(dec):
                rep.fail("decision-incomplete", who, message)
            if undecided and level_ok and level > 0:
                rep.fail("decision-open-above-zero", who, "the decision is open and the piece is at level %d: it "
                                                          "stays at 0 until the choice is made" % level)
            if undecided and dec.get("who") == "owner":
                waiting.append(who)
        pairs, bad = file_pairs(it)
        if level_ok and level >= 2 and it.get("files") == []:
            tks = it.get("tickets") if isinstance(it.get("tickets"), list) else []
            if tks and has_text(it.get("unverified")):
                ticket_only.append(who)
            else:
                rep.fail("built-without-file", who, "a piece at level %d cites at least one file (a piece proven only "
                         "by a ticket you could not check against code says so in `unverified`)" % level)
        for j in bad:
            rep.fail("file-missing", who, "files[%d] is not a pair [path, branch]" % j)
        for path, branch in pairs:
            if not file_exists(repo, git, path, branch):
                rep.fail("file-missing", who, "no such file %s: %s" % ("on %s" % branch if git.ok else "in the folder",
                                                                      path))
        snip = it.get("snippet")
        if is_filled(snip):
            if not isinstance(snip, str):
                rep.fail("snippet-not-real", who, "`snippet` is text copied from a cited file")
            elif not pairs:
                rep.fail("snippet-not-real", who, "has a `snippet` but cites no file")
            else:
                there = [(p, b) for p, b in pairs if file_exists(repo, git, p, b)]
                texts = [t for t in (file_content(repo, git, p, b) for p, b in there) if t is not None]
                real = set(norm_line(l) for t in texts for l in t.split("\n"))
                lost = [str(n) for n, l in enumerate(snip.split("\n"), 1)
                        if len(norm_line(l)) >= SNIPPET_MIN and norm_line(l) not in real]
                if there and lost:
                    rep.fail("snippet-not-real", who, "line(s) %s of `snippet` are not whole lines of any cited file; "
                             "copy the lines, never retype or break them" % ", ".join(lost))
        said = it.get("said")
        if said is not None:
            if not isinstance(said, list):
                rep.fail("json-invalid", who, "`said` is a list of {q, who, src}")
                said = []
            for j, s in enumerate(said):
                if not (isinstance(s, dict) and has_text(s.get("q")) and has_text(s.get("who"))
                        and has_text(s.get("src"))):
                    rep.fail("field-missing", "%s said[%d]" % (who, j), "a quote is {q: exact words, who, src}")
                    continue
                if len(s["q"].strip()) < QUOTE_MIN:
                    rep.fail("quote-not-real", "%s said[%d]" % (who, j), "a quote this short proves nothing; quote "
                                                                        "the sentence")
                    continue
                src = s["src"].strip()
                if not path_inside(src):
                    rep.fail("quote-not-real", "%s said[%d]" % (who, j), "`src` is a path relative to the map's "
                                                                        "folder, e.g. sources/kickoff.txt")
                    continue
                full = os.path.join(map_dir, src)
                if not os.path.isfile(full):
                    rep.signal("source-not-found", "%s said[%d]" % (who, j), "%s is not here, so the quote was not "
                               "checked (transcripts stay out of git by default)" % src)
                    continue
                try:
                    hay = fold(read_text(full))
                except OSError:
                    hay = ""
                if not quote_found(s["q"], hay):
                    rep.fail("quote-not-real", "%s said[%d]" % (who, j), "these words are not in %s; copy them from "
                             "the transcript (\"...\" may mark a cut)" % src)
    if ticket_only:
        rep.signal("ticket-only", ", ".join(ticket_only[:8]), "%d piece(s) are proven only by a ticket nobody checked "
                   "against code" % len(ticket_only))
    for who, it in pieces:
        if isinstance(it.get("deps"), list):
            for d in it["deps"]:
                if not isinstance(d, str) or d not in ids:
                    rep.fail("dep-unknown", who, "needs %s, which does not exist" % jd(d))
        leak = it.get("leak")
        if leak is not None and not isinstance(leak, dict):
            rep.fail("json-invalid", who, "`leak` is an object {text, fixed_by}")
        elif isinstance(leak, dict):
            fix = leak.get("fixed_by")
            fix_ok = isinstance(fix, str) and fix in ids and fix != it.get("id")
            if not has_text(leak.get("text")):
                rep.fail("leak-incomplete", who, "a leak says in `text` what is wrong, as the owner would see it")
            if not fix_ok:
                rep.fail("leak-incomplete", who, "`fixed_by` is the id of another piece, the fix (it is %s)" % jd(fix))
            lvl = it.get("level")
            if not (is_int(lvl) and lvl >= 3):
                rep.fail("leak-incomplete", who, "a leak marks a delivered piece (level 3 or 4); a defect in a piece "
                                                 "not yet delivered goes in `missing`")
            if fix_ok and by_id[fix].get("level") == 4:
                rep.fail("leak-fixed", who, "the fix %s is live: remove the `leak` mark" % fix)

    # cells and notes
    notes = data.get("notes")
    if notes is None:
        notes = {}
    if not isinstance(notes, dict):
        rep.fail("json-invalid", "notes", "`notes` is an object: notes[column][lane]")
        notes = {}
    for k in col_keys:
        col_notes = notes.get(k) if isinstance(notes.get(k), dict) else {}
        for lane in LANES:
            if (k, lane) not in filled and not has_text(col_notes.get(lane)):
                rep.fail("cell-empty", "%s/%s" % (k, lane), "empty cell: add a piece, or a note in "
                         "notes[\"%s\"][\"%s\"] that says why nothing is here" % (k, lane))
    for k in notes:
        if k not in col_keys:
            rep.fail("note-orphan", "notes.%s" % k, "a note for column %s, which does not exist" % k)
        elif not isinstance(notes[k], dict):
            rep.fail("json-invalid", "notes.%s" % k, "the notes of a column are an object: lane and text")
        else:
            for lane in notes[k]:
                if lane not in LANES:
                    rep.fail("note-orphan", "notes.%s.%s" % (k, lane), "a note for lane %s, which does not exist" % lane)

    # AI flows
    flows = top_list("flows", False)
    if len(flows) > 3:
        rep.fail("flows-count", "flows", "the map has %d flows; at most three" % len(flows))
    for fi, fl in enumerate(flows):
        if not isinstance(fl, dict):
            rep.fail("json-invalid", "flows[%d]" % fi, "each flow is an object")
            continue
        label = "flow %s" % (fl.get("k") if has_text(fl.get("k")) else "#%d" % (fi + 1))
        for f in ("k", "name"):
            if not has_text(fl.get(f)):
                rep.fail("field-missing", label, "missing `%s`" % f)
        steps = fl.get("steps")
        if not isinstance(steps, list):
            rep.fail("field-missing", label, "missing the `steps` list")
            steps = []
        kinds = []
        for si, st in enumerate(steps):
            where = "%s, step %d" % (label, si + 1)
            if not isinstance(st, dict):
                rep.fail("json-invalid", where, "each step is an object")
                continue
            sid, kind = st.get("id"), st.get("kind")
            if not isinstance(sid, str) or sid not in ids:
                rep.fail("flow-step-unknown", where, "the step points to %s, which is not a piece id" % jd(sid))
            if kind not in STEP_KINDS:
                rep.fail("flow-kind-unknown", where, "kind %s; use %s" % (jd(kind), ", ".join(STEP_KINDS)))
            for f in ("name", "text"):
                if not has_text(st.get(f)):
                    rep.fail("field-missing", where, "missing `%s`" % f)
            kinds.append((kind, where, st.get("name") or sid))
        for pos, (kind, where, name) in enumerate(kinds):
            if kind != "ai":
                continue
            guarded = False
            for later, _, _ in kinds[pos + 1:]:
                if later == "ai":
                    break
                if later in ("judge", "person"):
                    guarded = True
                    break
            if not guarded:
                rep.signal("ai-without-check", where, "the paid step \"%s\" has no judge or person before the next "
                           "paid step; the cheapest check that settles it comes first, code before a model" % name)
        fnotes = fl.get("notes")
        if isinstance(fnotes, list):
            for ni, note in enumerate(fnotes):
                if not isinstance(note, dict) or not has_text(note.get("title")) or not has_text(note.get("text")):
                    rep.fail("field-missing", "%s, note %d" % (label, ni + 1), "a note needs `title` and `text`")

    # next steps
    steps = top_list("next", False)
    if len(steps) > NEXT_MAX:
        rep.fail("step-incomplete", "next", "%d next steps; at most %d (the rest waits outside the map)"
                 % (len(steps), NEXT_MAX))
    seen_n = set()
    first_build = None
    nothing_built = not any(is_int(it.get("level")) and (it["level"] >= 2 or it.get("existing") is True)
                            for _, it in pieces)
    for i, st in enumerate(sorted([s for s in steps if isinstance(s, dict)],
                                  key=lambda s: s.get("n") if is_int(s.get("n")) else 999)):
        label = "next step %s" % (st.get("n") if is_int(st.get("n")) else "#%d" % (i + 1))
        lacking = [f for f in ("title", "why", "who") if not has_text(st.get(f))]
        if not is_int(st.get("n")):
            lacking.insert(0, "n")
        elif st["n"] in seen_n:
            rep.fail("id-duplicate", label, "two steps with the same `n`")
        else:
            seen_n.add(st["n"])
        if st.get("size") not in NEXT_SIZES:
            lacking.append("size (small, medium or large)")
        kind = st.get("kind")
        if kind not in NEXT_KINDS:
            rep.fail("step-kind-unknown", label, "kind %s; use raise, new, fix or decide" % jd(kind))
        its = st.get("pieces") if isinstance(st.get("pieces"), list) else None
        if its is None or (not its and kind != "decide"):
            lacking.append("pieces")
            its = its or []
        unknown = [x for x in its if x not in ids]
        if unknown:
            rep.fail("step-unknown-piece", label, "names pieces that do not exist: %s" % ", ".join(jd(x) for x in unknown))
        here = st.get("here") if isinstance(st.get("here"), dict) else {}
        no_here = [x for x in its if x in ids and not has_text(here.get(x))]
        if no_here:
            lacking.append("here[%s]" % ", ".join(no_here))
        if lacking:
            rep.fail("step-incomplete", label, "missing %s" % ", ".join(lacking))
        known = [by_id[x] for x in its if x in by_id]
        if kind in ("new", "fix") and known and all(is_int(p.get("level")) and p["level"] >= 3
                                                    and not isinstance(p.get("leak"), dict) for p in known):
            rep.fail("step-full-tank", label, "a %s step written inside delivered pieces: a new capability is a new "
                     "piece at level 0; a defect on a delivered piece is a `leak` plus a \"Fix:\" piece" % kind)
        if kind == "raise":
            full = [p.get("id") for p in known if is_int(p.get("level"))
                    and p["level"] >= (p.get("ceiling") if is_int(p.get("ceiling")) else 4)]
            if full:
                rep.fail("step-full-tank", label, "a raise step names pieces already at their ceiling: %s"
                         % ", ".join(full))
        if first_build is None and kind in ("raise", "new", "fix"):
            first_build = (label, known)
    if nothing_built and first_build is not None:
        lanes = set(p.get("lane") for p in first_build[1]) & set(SLICE_LANES)
        if len(lanes) < 2:
            rep.signal("first-step-one-lane", first_build[0], "nothing is built yet and the first step stays in one "
                       "lane: the first delivery is a thin slice through screen, API and data")

    # asks
    ask_ids = set()
    for i, a in enumerate(top_list("asks", False)):
        if not isinstance(a, dict):
            rep.fail("json-invalid", "asks[%d]" % i, "each ask is an object")
            continue
        label = "ask %s" % (a.get("id") if has_text(a.get("id")) else "#%d" % (i + 1))
        lacking = [f for f in ("id", "title", "why") if not has_text(a.get(f))]
        if a.get("kind") not in ASK_KINDS:
            lacking.append("kind (approve, task or accept)")
        if lacking:
            rep.fail("ask-incomplete", label, "missing %s" % ", ".join(lacking))
        if has_text(a.get("id")):
            if a["id"] in ask_ids:
                rep.fail("id-duplicate", label, "two asks with the same id")
            ask_ids.add(a["id"])
        for x in (a.get("pieces") if isinstance(a.get("pieces"), list) else []):
            if x not in ids:
                rep.fail("ask-incomplete", label, "names a piece that does not exist: %s" % jd(x))
    if waiting:
        rep.signal("decision-waiting", ", ".join(waiting[:8]), "%d owner decision(s) are open" % len(waiting))

    for key in ("reviewed", "updated"):
        if is_filled(data.get(key)) and parse_date(data.get(key)) is None:
            rep.fail("json-invalid", key, "`%s` is a date, YYYY-MM-DD" % key)

    # the published page
    pub = data.get("published") if isinstance(data.get("published"), dict) else {}
    if has_text(pub.get("url")):
        pd, ud = parse_date(pub.get("d")), parse_date(data.get("updated"))
        if pd is None:
            rep.signal("publish-stale", "published", "there is a published address but no `published.d`")
        elif ud is not None and pd < ud:
            rep.signal("publish-stale", "published", "the data is from %s and the published page from %s: publish "
                       "again" % (ud.isoformat(), pd.isoformat()))

    if git.ok and has_text(proj.get("repo")):
        stamps = sorted(set(it["commit"]["h"] for _, it in pieces if isinstance(it.get("commit"), dict)
                            and isinstance(it["commit"].get("h"), str)
                            and re.match(r"^[0-9a-f]{4,40}$", it["commit"]["h"])))
        rc, remotes, _ = run(["git", "-C", repo, "remote"])
        if stamps and rc == 0 and remotes.strip():
            local_only = []
            for h in stamps[:40]:
                rc2, out2, _ = run(["git", "-C", repo, "branch", "-r", "--contains", h])
                if rc2 != 0 or not out2.strip():
                    local_only.append(h)
            if local_only:
                rep.signal("stamp-not-pushed", "commit", "%d stamped commit(s) are on no remote branch yet (%s): their "
                           "links open only after a push" % (len(local_only), ", ".join(local_only[:5])))

    # the screen inventory and the scores of the screens live in their own files beside the map, never inside it
    screens = load_screens(data_path, rep)
    if screens is not None:
        check_screens(screens, data, repo, data_path, rep, by_id, col_keys)
    if "screens" in data:
        rep.fail("screens-misplaced", "screens", "the screen inventory lives in %s, beside the map, not inside it"
                 % SCREENS_NAME)
    evals = load_evals(data_path, rep)
    if evals is not None:
        check_evals(evals, screens, repo, data_path, rep)
    if "evaluations" in data:
        rep.fail("evals-misplaced", "evaluations", "the scores of the screens live in %s, beside the map, not inside "
                                                   "it" % EVALS_NAME)

    if stale:
        if git.ok:
            for who, it in pieces:
                pairs, _ = file_pairs(it)
                if not pairs:
                    continue
                path, branch = pairs[0]
                last = git.last_commit(branch, path) if path_inside(path) else None
                if last is None:
                    continue
                st = it.get("commit")
                h = st.get("h") if isinstance(st, dict) else None
                if not isinstance(h, str) or len(h) < 4:
                    rep.fail("piece-stale", who, "no commit stamp; run: journey_map.py stamp")
                elif not last[0].startswith(h) or st.get("ref") != branch:
                    if not git.has_commit(h):
                        rep.fail("piece-stale", who, "the stamp says %s, a commit this repo does not have; re-read the "
                                 "card, then run stamp" % h)
                        continue
                    rep.fail("piece-stale", who, "the last commit of %s on %s is %s (%s) and the stamp says %s: re-read "
                             "the card against the code, then run stamp" % (path, branch, last[1], last[2], h))
        page = os.path.join(map_dir, "index.html")
        if not os.path.isfile(page):
            rep.fail("page-stale", page, "no page yet; run: journey_map.py build")
        else:
            try:
                inside = page_data(read_text(page))
            except OSError:
                inside = None
            if inside != page_payload(data, screens, evals):
                rep.fail("page-stale", page, "the page does not carry the current data (the map, the screen inventory "
                                             "or the scores changed); run: journey_map.py build")

    cells = len(col_keys) * len(LANES)
    rep.say("pieces: %d | columns: %d | cells: %d | per level 0-4: %s" % (len(pieces), len(col_keys), cells, per_level))
    rep.summary.update({"pieces": len(pieces), "columns": len(col_keys), "cells": cells, "per_level": per_level,
                        "git": git.ok, "by_kind": rep.kinds()})

# ---------------------------------------------------------------- screens (screens.json) and their scores (evaluations.json)
SCREENS_NAME = "screens.json"
SCREENS_PLAN = "screens-plan.json"
COLLECTOR_NAME = "screen_inventory.js"
CAPTURE_DIR = "captures"
CAPTURE_EXT = (".jpg", ".jpeg", ".png", ".webp")
CAPTURE_MIN = 200       # a picture narrower or shorter than this is not a picture of a screen
SCREEN_LANES = ("front", "back")   # a screen shows what the person sees, or what the team sees
CONTROL_TYPES = ("button", "field", "date", "select", "menu", "tab", "switch", "checkbox", "file", "link", "dialog",
                 "panel")
UI_EXT = (".tsx", ".jsx", ".ts", ".js", ".mjs", ".vue", ".svelte", ".astro", ".html", ".htm")
MARKUP_EXT = (".vue", ".svelte", ".astro", ".html", ".htm")
TREE_DEPTH = 4
NAMES_MAX = 60
LABEL_MAX = 60
# A component whose name is, or ends with, one of these words is one control of that type: it is counted where
# it is used and never opened (its own <button> inside would be counted twice). Order matters.
COMPONENT_TYPES = (
    (("DropdownMenu", "ContextMenu", "Menubar", "Menu"), "menu"),
    (("DatePicker", "DateField", "DateInput", "TimePicker", "Calendar"), "date"),
    (("FileInput", "FileUpload", "Dropzone", "Uploader", "Upload"), "file"),
    (("Combobox", "Autocomplete", "Listbox", "Dropdown", "Select"), "select"),
    (("Checkbox", "RadioGroup", "Radio"), "checkbox"),
    (("SegmentedControl", "ToggleGroup", "Segmented", "Tabs"), "tab"),
    (("Switch", "Toggle"), "switch"),
    (("AlertDialog", "Dialog", "Modal"), "dialog"),
    (("Drawer", "Sheet"), "panel"),
    (("TextField", "Textarea", "TextArea", "SearchField", "SearchBox", "Input"), "field"),
    (("NavLink", "Link"), "link"),
    (("Button", "Btn"), "button"),
)
NATIVE_TYPES = {"button": "button", "textarea": "field", "select": "select", "dialog": "dialog"}
INPUT_TYPES = {"checkbox": "checkbox", "radio": "checkbox", "file": "file", "date": "date", "datetime-local": "date",
               "time": "date", "month": "date", "week": "date", "submit": "button", "button": "button",
               "reset": "button", "image": "button"}
ROLE_TYPES = {"button": "button", "switch": "switch", "tab": "tab", "combobox": "select", "listbox": "select",
              "checkbox": "checkbox", "radio": "checkbox", "textbox": "field", "searchbox": "field", "link": "link",
              "dialog": "dialog", "menu": "menu"}
LABEL_ATTRS = ("aria-label", "ariaLabel", "label", "placeholder", "title", "alt")
INNER_TEXT_TYPES = ("button", "link", "dialog", "panel", "tab")
RE_COMPONENT_DEF = re.compile(
    r"^(?:export\s+)?(default\s+)?(?:async\s+)?function\s+([A-Z]\w*)\s*[(<]"
    r"|^(?:export\s+)?(?:const|let|var)\s+([A-Z]\w*)\s*(?::[^=\n]+)?=(?!=)"
    r"|^export\s+(default)\s+(?:async\s+)?(?:function\s*\(|\(|memo\(|forwardRef\(|React\.)", re.M)
RE_IMPORT = re.compile(
    r"import\s+(?:type\s+)?(?:([A-Za-z_$][\w$]*)\s*,?\s*)?(?:\{([^}]*)\})?\s*from\s*[\"']([^\"']+)[\"']")
RE_LAZY = re.compile(
    r"(?:const|let|var)\s+([A-Z]\w*)\s*=\s*(?:React\.)?lazy\(\s*(?:async\s*)?\(\)\s*=>\s*import\(\s*[\"']([^\"']+)[\"']")
RE_REEXPORT = re.compile(r"export\s+(?:\{([^}]*)\}|\*)\s*from\s*[\"']([^\"']+)[\"']")
RE_TAG_OPEN = re.compile(r"<([A-Za-z][\w.-]*)")
SCREEN_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")
EVALS_NAME = "evaluations.json"
EVALS_MAX = 3
EVAL_SCORES = (0, 1, 2)
EVAL_NO_SCORE = ("not measured", "does not apply")


def control_of_component(name):
    """The control type of a component name, or None. `Dialog.Root` counts as Dialog; other dotted parts do not."""
    if "." in name:
        base, _, part = name.partition(".")
        if part != "Root":
            return None
        name = base
    for words, kind in COMPONENT_TYPES:
        for w in words:
            if name == w or (name.endswith(w) and len(name) > len(w)):
                return kind
    return None


def norm_label(s):
    """A label reduced to compare the code with what a browser showed: no case, no accents, no punctuation."""
    if not isinstance(s, str):
        return ""
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(ch))
    out = []
    for ch in s:
        if ch.isalnum():
            out.append(ch)
        elif out and out[-1] != " ":
            out.append(" ")
    return "".join(out).strip()


def tag_attrs(src, pos):
    """(attribute text, index after the closing `>`, self-closing?) of the tag whose name ends at `pos`; None when
    it does not close within 3000 characters. Braces and quotes are skipped, so `onClick={() => a > b}` is safe."""
    i, depth, quote, limit = pos, 0, "", min(len(src), pos + 3000)
    while i < limit:
        ch = src[i]
        if quote:
            if ch == quote:
                quote = ""
        elif ch in "\"'`":
            quote = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth = max(0, depth - 1)
        elif ch == ">" and depth == 0:
            return src[pos:i], i + 1, src[i - 1] == "/"
        i += 1
    return None


def attr_value(attrs, name):
    """The literal value of an attribute; "" when absent, built at run time (`${`) or not a string."""
    m = re.search(r"(?<![\w-])" + re.escape(name) + r"\s*=\s*\{?\s*(?:\"([^\"]*)\"|'([^']*)'|`([^`]*)`)", attrs)
    if not m:
        return ""
    v = next((g for g in m.groups() if g is not None), "")
    return "" if "${" in v or "{{" in v else " ".join(v.split())[:LABEL_MAX + 30]


def inner_label(src, end, tag):
    """The visible text right inside a button or link, when it is plain text (or a `t("...")` call)."""
    inside = src[end:end + 500]
    cut = inside.find("</" + tag)
    if cut >= 0:
        inside = inside[:cut]
    m = re.search(r"\{\s*t\(\s*[\"']([^\"']{2,%d})[\"']" % LABEL_MAX, inside)
    text = re.sub(r"<[^>]*>", " ", inside)
    text = re.sub(r"\{[^{}]*\}", " ", text)
    text = " ".join(text.split())
    if 1 < len(text) <= LABEL_MAX and not re.search(r"[;={}]|=>|\(\)|&&|\|\|", text):
        return text
    return m.group(1) if m else ""


def controls_in(src, start, end, where):
    """Every control between two positions of a source text: [{type, label, where}]."""
    out = []
    for m in RE_TAG_OPEN.finditer(src, start, end):
        if m.start() and (src[m.start() - 1].isalnum() or src[m.start() - 1] in "_)]$."):
            continue  # a generic (`useState<Button>`) or a comparison, not a tag
        name = m.group(1)
        got = tag_attrs(src, m.end())
        if got is None:
            continue
        attrs, after, _ = got
        kind = None
        if name[0].isupper():
            kind = control_of_component(name)
        else:
            low = name.lower()
            if low == "input":
                ty = (attr_value(attrs, "type") or "text").lower()
                if ty == "hidden":
                    continue
                kind = INPUT_TYPES.get(ty, "field")
            elif low == "a":
                kind = "link" if re.search(r"(?<![\w-])(href|to)\s*=", attrs) else None
            else:
                kind = NATIVE_TYPES.get(low) or ROLE_TYPES.get(attr_value(attrs, "role").lower())
                if kind is None and re.search(r"(?<![\w-])contenteditable\b", attrs, re.I):
                    kind = "field"
        if kind is None:
            continue
        label = next((v for v in (attr_value(attrs, a) for a in LABEL_ATTRS) if v), "")
        if not label and kind in INNER_TEXT_TYPES:
            label = inner_label(src, after, name)
        out.append({"type": kind, "label": label[:LABEL_MAX], "where": "%s:%d" % (where, line_of(src, m.start()))})
    return out


class UiIndex(object):
    """Components per file of a repo and where each imported name comes from; read on demand, never a .env file."""

    def __init__(self, repo):
        self.repo = repo
        self._files = {}

    def _path(self, rel):
        if not path_inside(rel):
            return None
        full = os.path.normpath(os.path.join(self.repo, rel))
        if not os.path.isfile(full) or is_env_file(full):
            return None
        root = os.path.realpath(self.repo)
        return full if os.path.commonpath([root, os.path.realpath(full)]) == root else None

    def file(self, rel):
        """{"src", "defs": {name: (start, end)}, "default": name, "imports": {local: (spec, real)}, "re": [...]}"""
        rel = rel.replace(os.sep, "/")
        if rel in self._files:
            return self._files[rel]
        full = self._path(rel)
        info = None
        if full is not None and os.path.getsize(full) <= MAX_BYTES:
            src = read_text(full)
            defs, default = {}, None
            if rel.lower().endswith(MARKUP_EXT):
                default = os.path.splitext(os.path.basename(rel))[0]
                defs[default] = (0, len(src))
            else:
                found = [(m.start(), m.group(2) or m.group(3) or "default", bool(m.group(1) or m.group(4)))
                         for m in RE_COMPONENT_DEF.finditer(src)]
                for i, (pos, name, is_default) in enumerate(found):
                    stop = found[i + 1][0] if i + 1 < len(found) else len(src)
                    defs.setdefault(name, (pos, stop))
                    if is_default:
                        default = name
                m = re.search(r"^export\s+default\s+([A-Z]\w*)\s*;?\s*$", src, re.M)
                if m and m.group(1) in defs:
                    default = m.group(1)
            imports = {}
            for m in RE_IMPORT.finditer(src):
                if m.group(1):
                    imports[m.group(1)] = (m.group(3), None)
                for part in (m.group(2) or "").split(","):
                    part = part.strip()
                    if part.startswith("type "):
                        part = part[5:].strip()
                    if part:
                        real, _, alias = part.partition(" as ")
                        imports[(alias or real).strip()] = (m.group(3), real.strip())
            for m in RE_LAZY.finditer(src):
                imports[m.group(1)] = (m.group(2), None)
            info = {"src": src, "defs": defs, "default": default, "imports": imports,
                    "re": [(m.group(1), m.group(2)) for m in RE_REEXPORT.finditer(src)]}
        self._files[rel] = info
        return info

    def module(self, spec, from_rel):
        """The repo-relative file an import names, or None (a package, or nothing found)."""
        base = None
        if spec.startswith("."):
            base = os.path.normpath(os.path.join(os.path.dirname(from_rel), spec))
        elif spec.startswith("@/") or spec.startswith("~/"):
            parts = from_rel.split("/")
            root = "/".join(parts[:parts.index("src") + 1]) if "src" in parts else ""
            base = os.path.normpath(os.path.join(root, spec[2:]))
        if base is None or base.startswith(".."):
            return None
        base = base.replace(os.sep, "/")
        tries = [base] if os.path.splitext(base)[1] in UI_EXT else []
        tries += [base + e for e in UI_EXT] + [base + "/index" + e for e in UI_EXT]
        for t in tries:
            if self._path(t):
                return t
        return None

    def resolve(self, name, from_rel, hops=3):
        """(file, component) for a name used in `from_rel`, following imports and re-exports; None when unknown."""
        info = self.file(from_rel)
        if info is None:
            return None
        if name in info["defs"]:
            return from_rel, name
        if name not in info["imports"]:
            return None
        spec, real = info["imports"][name]
        return self._export(self.module(spec, from_rel), real, hops)

    def _export(self, rel, real, hops):
        info = self.file(rel) if rel else None
        if info is None:
            return None
        want = real or info["default"]
        if want and want in info["defs"]:
            return rel, want
        if hops <= 0:
            return None
        for names, spec in info["re"]:
            target = self.module(spec, rel)
            if names is None:
                got = self._export(target, real, hops - 1) if real else None
            else:
                got = None
                for part in names.split(","):
                    src_name, _, alias = part.strip().partition(" as ")
                    if (alias or src_name).strip() == real:
                        got = self._export(target, None if src_name.strip() == "default" else src_name.strip(),
                                           hops - 1)
            if got:
                return got
        return None

    def tree(self, root, depth=TREE_DEPTH):
        """The components a screen is made of: [(file, name)], the root first, controls never opened."""
        seen, queue = [], [(root, 0)]
        while queue:
            key, d = queue.pop(0)
            if key in seen:
                continue
            seen.append(key)
            if d >= depth:
                continue
            info = self.file(key[0])
            a, b = info["defs"][key[1]]
            for m in re.finditer(r"<([A-Z]\w*)\b", info["src"][a:b]):
                if control_of_component(m.group(1)):
                    continue
                child = self.resolve(m.group(1), key[0])
                if child and child not in seen:
                    queue.append((child, d + 1))
        return seen


def split_root(root):
    """`path#Component` -> (path, Component or None)."""
    path, _, name = str(root or "").partition("#")
    return path.strip().replace(os.sep, "/"), (name.strip() or None)


def scan_screen(index, root, depth=TREE_DEPTH):
    """(`code` block, files, "") of one screen, or (None, [], reason) when its root component cannot be read."""
    path, name = split_root(root)
    info = index.file(path) if path else None
    if info is None:
        return None, [], "the file `%s` does not exist in the repo (or is over %d KB)" % (path, MAX_BYTES // 1024)
    name = name or info["default"] or (list(info["defs"])[0] if len(info["defs"]) == 1 else None)
    if name is None or name not in info["defs"]:
        return None, [], "no component found in `%s`: write `file#Component` (it has: %s)" % (
            path, ", ".join(sorted(info["defs"])[:12]) or "none")
    comps = index.tree((path, name), depth)
    found = []
    for rel, comp in comps:
        ci = index.file(rel)
        a, b = ci["defs"][comp]
        found += controls_in(ci["src"], a, b, rel)
    return controls_block(found), sorted(set(rel for rel, _ in comps)), ""


def controls_block(found):
    """[{type, label, where}] -> {"total", "types": {type: {"n", "unnamed", "names": [{"label", "n", "where"}]}}}."""
    types = {}
    for kind in CONTROL_TYPES:
        mine = [f for f in found if f["type"] == kind]
        if not mine:
            continue
        groups, order = {}, []
        for f in mine:
            if not f["label"]:
                continue
            k = norm_label(f["label"])
            if k not in groups:
                groups[k] = {"label": f["label"], "n": 0, "where": f["where"]}
                order.append(k)
            groups[k]["n"] += 1
        names = sorted((groups[k] for k in order), key=lambda g: (-g["n"], g["label"].lower()))
        types[kind] = {"n": len(mine), "unnamed": sum(1 for f in mine if not f["label"]), "names": names[:NAMES_MAX]}
    return {"total": len(found), "types": types}


def screens_path(data_path):
    return os.path.join(os.path.dirname(data_path), SCREENS_NAME)


def evals_path(data_path):
    return os.path.join(os.path.dirname(data_path), EVALS_NAME)


def load_screens(data_path, rep=None):
    """The parsed screens.json beside the map; None when there is none. A broken file is reported and gives None."""
    path = screens_path(data_path)
    if not os.path.isfile(path):
        return None
    try:
        data = json.loads(read_text(path))
    except ValueError as e:
        if rep is not None:
            rep.fail("screens-invalid", path, "the screen inventory is not valid JSON (%s)" % str(e).split("\n")[0])
        return None
    if not isinstance(data, dict) or not isinstance(data.get("screens"), list):
        if rep is not None:
            rep.fail("screens-invalid", path, "the screen inventory is an object with a `screens` list")
        return None
    return data


def load_evals(data_path, rep=None):
    """The list of evaluations beside the map; None when there is no file. A broken file is reported, gives None."""
    path = evals_path(data_path)
    if not os.path.isfile(path):
        return None
    try:
        data = json.loads(read_text(path))
    except ValueError as e:
        if rep is not None:
            rep.fail("evals-invalid", path, "the evaluations are not valid JSON (%s)" % str(e).split("\n")[0])
        return None
    rows = data.get("evaluations") if isinstance(data, dict) else None
    if not isinstance(rows, list) or not (is_int(data.get("schema")) and data.get("schema") == 1):
        if rep is not None:
            rep.fail("evals-invalid", path, "the evaluations are {\"schema\": 1, \"evaluations\": [...]}")
        return None
    return rows


def page_payload(data, screens, evals=None):
    """What the page carries: the map, plus the screen inventory under `screens` and the scores of the screens
    under `evaluations`, when those files exist."""
    if screens is None and evals is None:
        return data
    out = dict(data)
    if screens is not None:
        out["screens"] = screens
    if evals is not None:
        out["evaluations"] = evals
    return out


def code_names(screens, screen):
    """The normalised names the code gives to the controls of a screen (its own, its twin's and the frame's)."""
    names = set()
    by_id = dict((s.get("id"), s) for s in screens.get("screens", []) if isinstance(s, dict))
    for s in (screen, by_id.get(screen.get("same"))):
        types = ((s or {}).get("code") or {}).get("types")
        for block in (types.values() if isinstance(types, dict) else []):
            for g in (block.get("names") if isinstance(block, dict) and isinstance(block.get("names"), list) else []):
                if isinstance(g, dict):
                    names.add(norm_label(g.get("label")))
    frame = screens.get("frame")
    for lst in (frame.values() if isinstance(frame, dict) else []):
        for r in (lst if isinstance(lst, list) else []):
            names.add(norm_label(r))
    names.discard("")
    return names


def tracked_captures(map_dir):
    """The pictures under captures/ that git tracks, as `captures/<file>` relative to the map's folder."""
    if shutil.which("git") is None or not os.path.isdir(os.path.join(map_dir, CAPTURE_DIR)):
        return set()
    rc, out, _ = run(["git", "-C", map_dir, "ls-files", "--", CAPTURE_DIR])
    return set(l.strip() for l in out.split("\n") if l.strip()) if rc == 0 else set()


def check_screens(screens, data, repo, data_path, rep, by_id, col_keys):
    """The rules of the screen inventory (references/format.md, "Screens and scores")."""
    where0 = shown(repo, screens_path(data_path))
    if not (is_int(screens.get("schema")) and screens.get("schema") == 1):
        rep.fail("screens-invalid", where0, "this tool reads `schema: 1` of the screen inventory")
    if not isinstance(screens.get("real_data"), bool):
        rep.fail("screen-incomplete", where0, "missing `real_data` (true or false): were, or will, the screens be "
                                              "opened with real customer data?")
    if parse_date(screens.get("d")) is None:
        rep.fail("screen-incomplete", where0, "missing `d`, the date of the inventory (YYYY-MM-DD)")
    real = screens.get("real_data") is True
    rows = screens["screens"]
    seen, ids = set(), set(s.get("id") for s in rows if isinstance(s, dict))
    listed, unseen, missing, unnamed = set(), [], [], 0
    map_dir = os.path.dirname(data_path)
    tracked = tracked_captures(map_dir) if real else set()
    for n, s in enumerate(rows):
        who = "screens[%d]" % n
        if not isinstance(s, dict):
            rep.fail("screens-invalid", who, "each screen is an object")
            continue
        sid = s.get("id")
        who = "screen %s" % sid if has_text(sid) else who
        lacking = [k for k in ("id", "name", "col", "serves") if not has_text(s.get(k))]
        if lacking:
            rep.fail("screen-incomplete", who, "missing %s (`serves` is one sentence: what the person does on this "
                     "screen)" % ", ".join("`%s`" % k for k in lacking))
        if has_text(sid):
            if sid in seen:
                rep.fail("screen-duplicate", who, "two screens with the same `id`")
            seen.add(sid)
            if not SCREEN_ID_RE.match(sid):
                rep.fail("screen-incomplete", who, "the `id` names the picture files: letters, digits, dot, hyphen "
                                                   "and underscore only")
        if has_text(s.get("col")) and s["col"] not in col_keys:
            rep.fail("screen-column-unknown", who, "`col` says %s, which is not a column of the map" % jd(s["col"]))
        for pid in (s.get("pieces") if isinstance(s.get("pieces"), list) else []):
            piece = by_id.get(pid)
            if piece is None or piece.get("lane") not in SCREEN_LANES:
                rep.fail("screen-piece-unknown", who, "`pieces` names %s, which is not a front or back piece of the "
                         "map (a screen shows what the person sees, or what the team sees)" % jd(pid))
            else:
                listed.add(pid)
        if is_filled(s.get("same")) and (s["same"] not in ids or s["same"] == sid):
            rep.fail("screen-same-unknown", who, "`same` says %s, which is not another screen of the inventory"
                     % jd(s["same"]))
        known = code_names(screens, s) if real else set()
        for key in ("code", "live"):
            block = s.get(key)
            if block is None:
                continue
            types = block.get("types") if isinstance(block, dict) else None
            if not isinstance(types, dict) or not is_int(block.get("total")):
                rep.fail("screen-incomplete", who, "`%s` has `total` and `types`" % key)
                continue
            total = 0
            for kind, b in types.items():
                if kind not in CONTROL_TYPES:
                    rep.fail("screen-type-unknown", who, "`%s.types` has %s; the types are: %s"
                             % (key, jd(kind), ", ".join(CONTROL_TYPES)))
                    continue
                if not isinstance(b, dict) or not is_int(b.get("n")):
                    rep.fail("screen-incomplete", who, "`%s.types.%s` has `n`" % (key, kind))
                    continue
                total += b["n"]
                if key == "code" and is_int(b.get("unnamed")) and not is_filled(s.get("same")):
                    unnamed += b["unnamed"]
                if key == "live" and real:
                    for r in (b.get("names") if isinstance(b.get("names"), list) else []):
                        if norm_label(r) not in known:
                            rep.fail("live-name-not-in-code", who, "the name %s was seen live and the code of this "
                                     "screen does not have it: it may be customer data. Take it out of `names` and "
                                     "count it in `live_only` (`screens live` does that by itself)" % jd(r))
            if total != block["total"]:
                rep.fail("screen-count-mismatch", who, "`%s.total` says %d and the types add up to %d"
                         % (key, block["total"], total))
        if s.get("live") is None:
            unseen.append(sid)
        for c in (s.get("captures") if isinstance(s.get("captures"), list) else []):
            f = c.get("file") if isinstance(c, dict) else None
            ok = (has_text(f) and f.replace("\\", "/").startswith(CAPTURE_DIR + "/") and ".." not in f.split("/")
                  and f.lower().endswith(CAPTURE_EXT) and is_int(c.get("width")))
            if not ok:
                rep.fail("capture-invalid", who, "each capture is {\"file\": \"%s/<name>.jpg|png|webp\", \"width\": N, "
                         "\"d\": date}; got %s" % (CAPTURE_DIR, jd(c)[:120]))
                continue
            f = f.replace("\\", "/")
            if not os.path.isfile(os.path.join(map_dir, f)):
                missing.append(f)
            if f in tracked:
                rep.fail("capture-tracked", who, "the picture %s is tracked by git and shows real customer data "
                         "(`real_data: true`): take it out of git (`git rm --cached`) and publish it only with a "
                         "private page" % f)
    orphans = sorted(i for i, it in by_id.items() if it.get("lane") == "front" and is_int(it.get("level"))
                     and it["level"] >= 3 and i not in listed)
    if orphans:
        rep.signal("front-without-screen", where0, "%d delivered front piece(s) appear on no screen of the inventory "
                   "(%s): say in `pieces` on which screen the person sees each" % (len(orphans), ", ".join(orphans[:8])))
    if unseen:
        rep.signal("screens-not-seen", where0, "%d of %d screen(s) were only read in the code, nobody opened them (%s): "
                   "a name built when the page runs is missing from their inventory"
                   % (len(unseen), len(rows), ", ".join(str(u) for u in unseen[:8])))
    if missing:
        rep.signal("capture-missing", where0, "%d picture(s) are not in the folder (%s): the page shows \"picture not "
                   "published\" in their place" % (len(missing), ", ".join(missing[:5])))
    rep.summary["screens"] = {"n": len(rows), "opened": len(rows) - len(unseen), "unnamed": unnamed,
                              "captures_missing": len(missing)}


def check_evals(evals, screens, repo, data_path, rep):
    """The rules of the evaluations (references/format.md, "Screens and scores"). The map does not know what is
    judged: whoever judges brings the ruler; the tool checks that every score has its fact."""
    where0 = shown(repo, evals_path(data_path))
    if len(evals) > EVALS_MAX:
        rep.fail("evals-count", where0, "there are %d evaluations; the page shows at most %d (the newest of each "
                                        "target)" % (len(evals), EVALS_MAX))
    known = set(s.get("id") for s in (screens or {}).get("screens", []) if isinstance(s, dict))
    seen = set()
    for n, ev in enumerate(evals):
        who = "evaluations[%d]" % n
        if not isinstance(ev, dict):
            rep.fail("evals-invalid", who, "each evaluation is an object")
            continue
        who = "evaluation %s" % ev["id"] if has_text(ev.get("id")) else who
        lacking = [k for k in ("id", "name", "target", "by", "method") if not has_text(ev.get(k))]
        if parse_date(ev.get("d")) is None:
            lacking.append("d")
        ruler = [r for r in (ev.get("ruler") if isinstance(ev.get("ruler"), list) else [])
                 if isinstance(r, dict) and has_text(r.get("k")) and has_text(r.get("name"))]
        rows = [t for t in (ev.get("screens") if isinstance(ev.get("screens"), list) else []) if isinstance(t, dict)]
        if not ruler:
            lacking.append("ruler")
        if not rows:
            lacking.append("screens")
        if lacking:
            rep.fail("eval-incomplete", who, "missing %s (what was scored, by whom, how and against which ruler)"
                     % ", ".join("`%s`" % k for k in lacking))
        if "reference" in ev and not isinstance(ev["reference"], bool):
            rep.fail("eval-incomplete", who, "`reference` is true or false")
        if has_text(ev.get("id")):
            if ev["id"] in seen:
                rep.fail("eval-duplicate", who, "two evaluations with the same `id`")
            seen.add(ev["id"])
        keys = [r["k"] for r in ruler]
        for t in rows:
            name = t.get("name") if has_text(t.get("name")) else t.get("screen")
            if not has_text(name):
                rep.fail("eval-incomplete", who, "a screen of the evaluation has no `name`")
                name = "?"
            if is_filled(t.get("screen")) and screens is not None and t["screen"] not in known:
                rep.fail("eval-screen-unknown", who, "the screen %s is not in the screen inventory of the map"
                         % jd(t.get("screen")))
            notes = t.get("notes") if isinstance(t.get("notes"), dict) else {}
            for k in keys:
                note = notes.get(k)
                if not isinstance(note, dict):
                    rep.fail("eval-note-missing", who, "screen %s has no note for `%s`: every screen has one note per "
                             "criterion, or says why not" % (name, k))
                    continue
                score, fact = note.get("n"), note.get("fact")
                if score is None:
                    if not (has_text(fact) and fact.strip().lower().startswith(EVAL_NO_SCORE)):
                        rep.fail("eval-note-empty", who, "screen %s, `%s`: with no score, `fact` starts with \"not "
                                 "measured:\" or \"does not apply:\" and gives the reason" % (name, k))
                elif not is_int(score) or score not in EVAL_SCORES:
                    rep.fail("eval-scale", who, "screen %s, `%s`: the score is 2, 1 or 0 (or null); got %s"
                             % (name, k, jd(score)))
                elif not has_text(fact) or not has_text(note.get("ev")):
                    rep.fail("eval-note-empty", who, "screen %s, `%s`: every score carries what was measured or seen "
                             "(`fact`) and its evidence (`ev`: the picture, the measure or the step of a proof)"
                             % (name, k))
    rep.summary["evaluations"] = [{"id": e.get("id"), "target": e.get("target"), "d": e.get("d"),
                                   "screens": len(e.get("screens") or [])} for e in evals if isinstance(e, dict)]


def image_size(path):
    """(width, height) of a PNG or JPEG file, or None when it cannot be told (another format, a broken file)."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(32)
            if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
                return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
            if head[:2] != b"\xff\xd8":
                return None
            fh.seek(2)
            while True:
                marker = fh.read(4)
                if len(marker) < 4 or marker[0] != 0xff:
                    return None
                size = int.from_bytes(marker[2:4], "big")
                if 0xc0 <= marker[1] <= 0xcf and marker[1] not in (0xc4, 0xc8, 0xcc):
                    data = fh.read(5)
                    return (int.from_bytes(data[3:5], "big"), int.from_bytes(data[1:3], "big")) if len(data) == 5 \
                        else None
                fh.seek(size - 2, 1)
    except (OSError, ValueError):
        return None


def read_live(path):
    """What screen_inventory.js left for one screen: {"w", "h", "items": [[type, name, n, region], ...], ...}."""
    text = read_text(path).strip()
    if "INV::" in text:
        text = text[text.index("INV::") + 5:]
    try:
        data = json.loads(text)
    except ValueError:
        return None
    if isinstance(data, str):  # a tool that returned the JSON as a quoted string
        try:
            data = json.loads(data[data.index("{"):] if "{" in data else data)
        except ValueError:
            return None
    return data if isinstance(data, dict) and isinstance(data.get("items"), list) else None


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def screens_scan(args, rep, repo, data_path, old, day):
    plan_path = os.path.abspath(args.plan) if args.plan else os.path.join(os.path.dirname(data_path), SCREENS_PLAN)
    if not os.path.isfile(plan_path):
        usage_exit("no screen plan at %s: write the list of screens (id, name, group, col, serves, address, root, "
                   "pieces) and run again" % plan_path)
    try:
        plan = json.loads(read_text(plan_path))
    except ValueError as e:
        usage_exit("the screen plan is not valid JSON (%s)" % str(e).split("\n")[0])
    rows = plan.get("screens") if isinstance(plan, dict) else None
    if not isinstance(rows, list) or not isinstance(plan.get("real_data"), bool):
        usage_exit("the screen plan is {\"real_data\": true|false, \"frame\": \"file#Component\", \"screens\": [...]}")
    if args.depth < 0:
        usage_exit("--depth is 0 or more")
    path = screens_path(data_path)
    index = UiIndex(repo)
    before = dict((s.get("id"), s) for s in (old or {}).get("screens", []) if isinstance(s, dict))
    out_rows, unread, total, unnamed = [], [], 0, 0
    for n, row in enumerate(rows):
        if not isinstance(row, dict) or not has_text(row.get("id")):
            rep.fail("screen-incomplete", "screens[%d]" % n, "each screen of the plan has at least an `id`")
            continue
        s = dict((k, row[k]) for k in ("id", "name", "group", "col", "serves", "address", "pieces", "same", "root")
                 if k in row)
        s.setdefault("pieces", [])
        if has_text(row.get("root")):
            block, files, why = scan_screen(index, row["root"], args.depth)
        else:
            block, files, why = None, [], "no `root`"
        if block is None:
            unread.append("%s (%s)" % (row["id"], why))
            block = {"total": 0, "types": {}}
        s["files"], s["n_files"] = files[:12], len(files)
        s["code"] = block
        was = before.get(row["id"]) or {}
        for keep in ("captures", "live"):
            if keep in was:
                s[keep] = was[keep]
        s.setdefault("captures", [])
        if not is_filled(s.get("same")):
            total += block["total"]
            unnamed += sum(b["unnamed"] for b in block["types"].values())
        out_rows.append(s)
    if rep.findings:
        return rep.finish("", "a screen of the plan has no `id`; nothing was written")
    out = {"schema": 1, "d": day, "real_data": plan["real_data"],
           "source": dict((old or {}).get("source") or {}), "screens": out_rows}
    out["source"]["code"] = "%d screen(s) read in the code by `journey_map.py screens scan`" % (len(out_rows) - len(unread))
    if has_text(plan.get("frame")):
        frame, _, why = scan_screen(index, plan["frame"], 0)
        if frame is None:
            unread.append("frame (%s)" % why)
        else:
            out["frame"] = dict((k, [g["label"] for g in b["names"]]) for k, b in frame["types"].items() if b["names"])
            blind = sum(b["unnamed"] for b in frame["types"].values())
            rep.say("frame (side menu and top bar): %d control(s) in the code, %d without a name (a name built when the "
                    "page runs shows only in a live reading)" % (frame["total"], blind))
    elif isinstance((old or {}).get("frame"), dict):
        out["frame"] = old["frame"]
    if has_text((old or {}).get("unverified")):
        out["unverified"] = old["unverified"]
    gone = sorted(set(before) - set(s["id"] for s in out_rows))
    write_json(path, out)
    rep.say("Inventory written: %s" % shown(repo, path))
    rep.say("screens: %d | controls in the code: %d (screens marked `same` count once) | without a name: %d"
            % (len(out_rows), total, unnamed))
    for u in unread:
        rep.say("- not read in the code: %s" % u)
    if gone:
        rep.say("left the inventory (no longer in the plan): %s" % ", ".join(str(g) for g in gone))
    rep.summary.update({"screens": len(out_rows), "controls": total, "unnamed": unnamed, "unread": unread,
                        "gone": gone, "out": path})
    return rep.finish("%d screen(s) in the inventory; %d not read in the code" % (len(out_rows), len(unread)))


def screens_live(args, rep, repo, data_path, old, day):
    path = screens_path(data_path)
    if old is None:
        usage_exit("there is no %s yet: run `journey_map.py screens scan` first" % SCREENS_NAME)
    if not args.id or not (args.from_file or args.capture):
        usage_exit("screens live takes --id SCREEN and --from FILE (what screen_inventory.js returned) and/or "
                   "--capture IMAGE")
    screen = next((s for s in old["screens"] if isinstance(s, dict) and s.get("id") == args.id), None)
    if screen is None:
        usage_exit("no screen `%s` in the inventory (it has: %s)" % (args.id, ", ".join(
            str(s.get("id")) for s in old["screens"] if isinstance(s, dict))[:300]))
    width = args.width
    if width is not None and width <= 0:
        usage_exit("--width is a number of pixels")
    if args.capture:
        # refuse a bad picture before anything is written
        ext = os.path.splitext(args.capture)[1].lower()
        if not os.path.isfile(args.capture) or ext not in CAPTURE_EXT:
            usage_exit("--capture is a %s file" % ", ".join(CAPTURE_EXT))
        if not SCREEN_ID_RE.match(args.id):
            usage_exit("the screen `id` names the picture file: use letters, digits, dot, hyphen and underscore only")
        size = image_size(args.capture)
        if size is not None and min(size) < CAPTURE_MIN:
            usage_exit("the image is %d x %d pixels: it is not a picture of a screen. Take it again; without one, the "
                       "screen has no picture and the report says so" % size)
    if args.from_file:
        if not os.path.isfile(args.from_file):
            usage_exit("--from is not a file: %s" % args.from_file)
        live = read_live(args.from_file)
        if live is None:
            usage_exit("%s is not what screen_inventory.js returns ({\"w\", \"h\", \"items\": [[type, name, n, region]]})"
                       % args.from_file)
        width = width or (live.get("w") if is_int(live.get("w")) else None)
        if not is_int(width):
            usage_exit("the width of the window is not known: pass --width N")
        real = old.get("real_data") is True
        known = code_names(old, screen)
        types, total, only_live, frame = {}, 0, 0, 0
        for row in live["items"]:
            if not (isinstance(row, list) and len(row) >= 3 and row[0] in CONTROL_TYPES and is_int(row[2])):
                usage_exit("a line of the reading is out of shape: %s" % jd(row)[:120])
            kind, label, n = row[0], str(row[1] or "").strip(), row[2]
            if len(row) > 3 and row[3] not in ("screen", "", None):
                frame += n
                continue
            b = types.setdefault(kind, {"n": 0, "names": [], "unnamed": 0})
            b["n"] += n
            total += n
            if not label:
                b["unnamed"] += n
            elif real and norm_label(label) not in known:
                only_live += n
            elif label[:LABEL_MAX] not in b["names"] and len(b["names"]) < NAMES_MAX:
                b["names"].append(label[:LABEL_MAX])
        facts = dict((k, live[k]) for k in ("scroll", "first_view") if is_number(live.get(k)))
        prev = screen.get("live") if isinstance(screen.get("live"), dict) else None
        if prev is None or not is_int(prev.get("width")) or prev["width"] <= width:
            screen["live"] = {"d": day, "width": width, "total": total, "live_only": only_live,
                              "types": dict((k, types[k]) for k in CONTROL_TYPES if k in types)}
            screen["live"].update(facts)
            if prev is not None and is_int(prev.get("width")) and prev["width"] < width:
                # a phone reading taken first moves aside: its numbers stay as the narrow look
                screen["live"]["narrow"] = dict((k, prev[k]) for k in ("d", "width", "total", "scroll", "first_view")
                                                if k in prev)
            elif prev is not None and isinstance(prev.get("narrow"), dict) and is_int(prev["narrow"].get("width")) \
                    and prev["narrow"]["width"] < width:
                screen["live"]["narrow"] = prev["narrow"]
            rep.say("screen %s live (%d wide): %d control(s), %d seen only live (counted, not listed), %d in the frame"
                    % (args.id, width, total, only_live, frame))
        else:
            # the wider reading stays; of the narrower one, the facts of the first view are kept (a phone look)
            prev["narrow"] = {"d": day, "width": width, "total": total}
            prev["narrow"].update(facts)
            rep.say("screen %s: the reading at %d wide did not replace the one at %d; its numbers (%d controls) are kept "
                    "in `live.narrow`" % (args.id, width, prev["width"], total))
    if args.capture:
        if not is_int(width):
            usage_exit("a capture needs --width N")
        ext = os.path.splitext(args.capture)[1].lower()
        name = "%s/%s-%d%s" % (CAPTURE_DIR, args.id, width, ext)
        dst = os.path.join(os.path.dirname(data_path), name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not (os.path.exists(dst) and os.path.samefile(args.capture, dst)):
            shutil.copyfile(args.capture, dst)
        caps = [c for c in (screen.get("captures") or []) if isinstance(c, dict) and c.get("width") != width]
        caps.append({"file": name, "width": width, "d": day})
        screen["captures"] = sorted(caps, key=lambda c: -(c["width"] if is_int(c.get("width")) else 0))
        rep.say("picture kept: %s" % shown(repo, dst))
        ignore = os.path.join(os.path.dirname(dst), ".gitignore")
        if old.get("real_data") is True and not os.path.exists(ignore):
            # pictures of real customers never enter git: the folder ignores its own content, this file included
            write_text(ignore, "*\n")
            rep.say("the pictures show customer data: %s keeps the folder out of git" % shown(repo, ignore))
    source = old.setdefault("source", {})
    if has_text(args.source):
        source["live"] = " ".join(args.source.split())
    write_json(path, old)
    rep.summary.update({"screen": args.id, "out": path})
    return rep.finish("screen %s updated in the inventory" % args.id)


def cmd_screens(args):
    repo, data_path = locate(args)
    rep = Report("screens", args.json)
    data = load_data(data_path, rep)
    if data is None:
        return rep.finish("", "the map could not be read")
    day = args.date or today()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", day) or parse_date(day) is None:
        usage_exit("--date is YYYY-MM-DD")
    old = load_screens(data_path, rep)
    if rep.findings:
        return rep.finish("", "the screen inventory that exists could not be read; nothing was written")
    if args.action == "scan":
        return screens_scan(args, rep, repo, data_path, old, day)
    return screens_live(args, rep, repo, data_path, old, day)


# ---------------------------------------------------------------- template and page
def find_template(explicit, repo=None):
    """--template, then <repo>/.journey-map/, then beside this script, then the skill's assets/."""
    if explicit:
        if not os.path.isfile(explicit):
            usage_exit("--template is not a file: %s" % explicit)
        return os.path.abspath(explicit)
    here = os.path.dirname(os.path.abspath(__file__))
    places = [os.path.join(repo, VENDOR_REL, "template.html")] if repo else []
    places += [os.path.join(here, "template.html"), os.path.join(here, "..", "assets", "template.html")]
    for p in places:
        if os.path.isfile(p):
            return os.path.normpath(p)
    return None


def template_missing(rep):
    rep.fail("template-missing", "template.html", "template.html not found next to the tool or in the skill's "
                                                  "assets/; pass --template FILE")
    return rep.finish("", "template.html is missing", result="SKIP")


def ascii_html(text):
    out = []
    for ch in text:
        if ch in "&<>":
            out.append({"&": "&amp;", "<": "&lt;", ">": "&gt;"}[ch])
        elif ord(ch) > 127:
            out.append("&#%d;" % ord(ch))
        else:
            out.append(ch)
    return "".join(out)


def fill_template(template, data):
    proj = project_of(data)
    short = proj.get("short") if has_text(proj.get("short")) else str(proj.get("name") or "")
    title = ascii_html(("%s %s journey map" % (short, "·") if short else "Journey map").strip())
    m = TITLE_RE.search(template)
    if m:
        template = template[:m.start(2)] + title + template[m.end(2):]
    m = DATA_OPEN_RE.search(template)
    end = SCRIPT_CLOSE_RE.search(template, m.end()) if m else None
    if not end:
        return None
    blob = json.dumps(data, indent=1, ensure_ascii=True).replace("</", "<\\/").replace("<!--", "\\u003c!--")
    return template[:m.end()] + "\n" + blob + "\n" + template[end.start():]


def first_non_ascii_line(text):
    for n, line in enumerate(text.split("\n"), 1):
        if any(ord(ch) > 127 for ch in line):
            return n
    return None


def page_script(html):
    bodies = [body for attrs, body in re.findall(r"<script\b([^>]*)>(.*?)</script\s*>", html, re.S | re.I)
              if not re.search(r"\btype\s*=", attrs, re.I)]
    return bodies[-1] if bodies else None


def node_check(js):
    folder = tempfile.mkdtemp(prefix="journey-map-")
    try:
        path = os.path.join(folder, "page.js")
        write_text(path, js)
        rc, _, err = run(["node", "--check", path])
        if rc == 0:
            return None
        return " ".join(err.replace(folder + os.sep, "").split())[:300] or "node did not run"
    finally:
        shutil.rmtree(folder, True)


# ---------------------------------------------------------------- commands
def skeleton(args):
    pt = args.lang == "pt"
    proj = {"name": args.name.strip(), "short": (args.short or "").strip(),
            "customer": (args.customer or ("o cliente" if pt else "the customer")).strip(),
            "team": (args.team or ("a equipe" if pt else "the team")).strip(),
            "repo": (args.repo_url or "").strip().rstrip("/"), "branch": (args.branch or "main").strip(),
            "lang": args.lang or "en"}
    return {"schema": 1, "project": proj, "updated": today(), "reviewed": "", "published": {"url": "", "d": ""},
            "sources": [], "prs": [], "tickets": [], "columns": [], "pieces": [], "notes": {}, "flows": [],
            "next": [], "asks": [], "footer": []}


def cmd_init(args):
    repo, data_path = locate(args)
    rep = Report("init", args.json)
    if not has_text(args.name):
        usage_exit("init needs --name \"<product name>\"")
    if args.lang and args.lang not in LANGS:
        usage_exit("--lang is en or pt")
    if os.path.exists(data_path):
        rep.fail("data-exists", data_path, "a map already exists here and init never overwrites it")
        return rep.finish("", "the map already exists; nothing was written")
    write_json(data_path, skeleton(args))
    rep.say("Map skeleton written: %s" % shown(repo, data_path))
    rep.say("Next: journey_map.py inventory, then write the columns (the customer's steps) and the pieces.")
    rep.summary.update({"data": data_path})
    return rep.finish("skeleton written at %s" % shown(repo, data_path))


def cmd_fetch(args):
    rep = Report("fetch", args.json)
    url = args.url.strip()
    if url.startswith("-") or not re.match(r"^(https://|ssh://|git@[\w.-]+:|file://)", url):
        usage_exit("fetch takes a git URL (https://, ssh://, git@host:owner/repo or file://)")
    if shutil.which("git") is None:
        rep.fail("git-missing", "git", "git is not installed")
        return rep.finish("", "git is missing", result="SKIP")
    dest = os.path.abspath(args.dest) if args.dest else os.path.join(cache_root(), cache_name(url))
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    marker = os.path.join(dest, ".git", "journey-mapper-cache")
    depth = str(args.depth or 300)
    if os.path.isdir(os.path.join(dest, ".git")):
        if not os.path.isfile(marker):
            rep.say("Folder already holds a git repo that this tool did not clone; it was left as it is: %s" % dest)
            rep.summary.update({"repo": dest, "updated": False})
            return rep.finish("use --repo %s" % dest)
        rc, _, err = run(["git", "-C", dest, "fetch", "--depth", depth, "origin"], env=env, timeout=600)
        if rc == 0:
            rc, _, err = run(["git", "-C", dest, "reset", "--hard", "-q", "FETCH_HEAD"], env=env)
        if rc != 0:
            rep.fail("fetch-failed", url, "could not update the cached clone: %s" % (err.strip().split("\n") or [""])[0])
            return rep.finish("", "the cached clone was not updated")
        rep.say("Updated the cached clone: %s" % dest)
    else:
        if os.path.exists(dest) and os.listdir(dest):
            usage_exit("--dest exists and is not empty: %s" % dest)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        rc, _, err = run(["git", "clone", "--depth", depth, "--", url, dest], env=env, timeout=900)
        if rc != 0:
            first = (err.strip().split("\n") or [""])[-1][:200]
            rep.fail("fetch-failed", url, "git clone failed (%s). A private repo needs your git credentials: for "
                     "GitHub run `gh auth login` and `gh auth setup-git`, or clone it yourself and pass --repo" % first)
            return rep.finish("", "the repo was not cloned")
        write_text(marker, "cloned by journey_map.py fetch from %s on %s\n" % (re.sub(r"//[^@/]+@", "//", url), today()))
        rep.say("Cloned into: %s" % dest)
    git = Git(dest)
    head = git.head()
    rep.say("Commit: %s. Pass --repo \"%s\" to the other commands; keep the map outside this cache folder "
            "(for example --data journey-map/journey-map.json in your current folder)." % (head, dest))
    rep.summary.update({"repo": dest, "commit": head, "github": github_slug(url)})
    return rep.finish("repo ready at %s (commit %s)" % (dest, head))


def cmd_inventory(args):
    repo, _ = locate(args)
    rep = Report("inventory", args.json)
    facts = scan_repo(repo)
    git = Git(repo)
    facts["branches"] = git.branches() if git.ok else []
    facts["git"] = git.ok
    facts["commit"] = git.head() if git.ok else ""
    if args.no_gh or not git.ok:
        facts["prs"], facts["gh"] = None, ("gh-off" if args.no_gh else "no-git")
    else:
        raw, problem = fetch_prs(repo)
        if problem:
            facts["prs"], facts["gh"] = None, problem[0]
        else:
            facts["prs"], _ = convert_prs(raw)
            facts["gh"] = "ok"
    rep.summary.update(facts)
    rep.say("Inventory of %s (read-only; nothing was changed)" % repo)
    rep.say("Files: %d, of which code: %d%s" % (facts["files"], facts["code_files"],
                                                 " | commit %s" % facts["commit"] if facts["commit"] else ""))
    rep.say("Dependencies per manifest (%d):" % len(facts["manifests"]))
    for m in facts["manifests"]:
        rep.say("  %s (%d): %s" % (m["path"], len(m["deps"]), ", ".join(d["name"] for d in m["deps"][:60])))
    rep.say("Screens (%d):" % len(facts["screens"]))
    for s in facts["screens"]:
        rep.say("  %s %s (%s)" % (s["where"], s["path"], s["via"]))
    rep.say("API routes (%d):" % len(facts["routes"]))
    for r in facts["routes"]:
        rep.say("  %s %s %s" % (r["where"], r["method"], r["path"]))
    rep.say("Tables (%d):" % len(facts["tables"]))
    for t in facts["tables"]:
        rep.say("  %s %s (%s)" % (t["where"], t["name"], t["via"]))
    for title, key in (("Outside services in the dependencies", "services"), ("AI SDKs in the dependencies", "ai")):
        rep.say("%s (%d):" % (title, len(facts[key])))
        for s in facts[key]:
            rep.say("  %s %s" % (s["where"], s["name"]))
    rep.say("Outside addresses named in the code (%d): a service used without a package, for example" % len(facts["hosts"]))
    for h in facts["hosts"]:
        rep.say("  %s %s" % (h["where"][0], h["name"]))
    rep.say("Environment variables, names only (%d):" % len(facts["env"]))
    for e in facts["env"]:
        rep.say("  %s %s" % (e["where"][0], e["name"]))
    docs = facts["documents"]
    rep.say("Documents by kind: %s" % ", ".join("%s %d" % (k, len(v)) for k, v in docs.items()))
    for kind in ("transcript", "tracker", "spec", "design", "sheet", "doc"):
        for d in docs[kind][:40]:
            rep.say("  [%s] %s (%d KB)" % (kind, d["path"], max(1, d["bytes"] // 1024)))
        if len(docs[kind]) > 40:
            rep.say("  [%s] ... and %d more" % (kind, len(docs[kind]) - 40))
    if git.ok:
        rep.say("Branches (%d): %s" % (len(facts["branches"]), ", ".join(facts["branches"][:30]) or "none"))
    else:
        rep.say("Branches: not a git repo (or git is missing).")
    if facts["prs"] is None:
        rep.say("Pull requests: not read (%s)." % {"gh-off": "--no-gh", "no-git": "not a git repo",
                                                   "gh-missing": "gh is not installed"}.get(facts["gh"], "gh did not answer"))
    else:
        rep.say("Pull requests (%d):" % len(facts["prs"]))
        for p in facts["prs"]:
            rep.say("  PR %d [%s] %s (+%d -%d, %d files)" % (p["n"], p["state"], p["title"], p["add"], p["del"],
                                                             p["files"]))
    return rep.finish("inventory done: %d screen(s), %d route(s), %d table(s), %d document(s)"
                      % (len(facts["screens"]), len(facts["routes"]), len(facts["tables"]),
                         sum(len(v) for v in docs.values())))


def add_source(data, kind, ref, note):
    srcs = data.get("sources") if isinstance(data.get("sources"), list) else []
    srcs = [s for s in srcs if not (isinstance(s, dict) and s.get("kind") == kind and s.get("ref") == ref)]
    srcs.append({"kind": kind, "ref": ref, "read": today(), "note": note})
    data["sources"] = srcs


def cmd_ingest_transcript(args):
    repo, data_path = locate(args)
    rep = Report("ingest-transcript", args.json)
    out_dir = os.path.abspath(args.out) if args.out else os.path.join(os.path.dirname(data_path), "sources")
    written = []
    for path in args.files:
        if not os.path.isfile(path):
            rep.fail("file-missing", path, "no such file")
            continue
        if is_env_file(path):
            rep.fail("file-missing", path, "a .env file is never read")
            continue
        try:
            cues = merge_cues(read_transcript(path))
        except (ValueError, OSError, KeyError, zipfile.BadZipFile) as e:
            rep.fail("transcript-unreadable", path, str(e))
            continue
        if not cues:
            rep.fail("transcript-unreadable", path, "no words found")
            continue
        stem = re.sub(r"[^A-Za-z0-9._-]+", "-", os.path.splitext(os.path.basename(path))[0]).strip("-") or "transcript"
        out = os.path.join(out_dir, stem + ".txt")
        write_text(out, render_transcript(os.path.basename(path), cues))
        speakers = {}
        for _, who, txt in cues:
            if who:
                speakers[who] = speakers.get(who, 0) + len(txt.split())
        times = [at for at, _, _ in cues if at is not None]
        words = sum(len(t.split()) for _, _, t in cues)
        rel = os.path.relpath(out, os.path.dirname(data_path)).replace(os.sep, "/")
        rep.say("%s -> %s | turns: %d | words: %d | length: %s" % (os.path.basename(path), rel, len(cues), words,
                                                                   hms(max(times)) if times else "no timestamps"))
        if speakers:
            rep.say("  speakers (words): %s" % ", ".join("%s (%d)" % (k, v) for k, v in
                                                         sorted(speakers.items(), key=lambda x: -x[1])))
        else:
            rep.signal("no-speakers", rel, "speakers are not marked in this file: quotes can still be checked, but "
                                           "`who` must come from the user")
        written.append({"src": rel, "turns": len(cues), "words": words, "speakers": sorted(speakers)})
    if written:
        gi = os.path.join(out_dir, ".gitignore")
        if not os.path.exists(gi):
            write_text(gi, "# Meeting transcripts stay out of git unless the owner decides otherwise.\n*\n!.gitignore\n")
            rep.say("Wrote %s: transcripts stay out of git until the owner says otherwise."
                    % os.path.relpath(gi, os.path.dirname(data_path)))
        if os.path.isfile(data_path):
            data = load_data(data_path, rep)
            if data is not None:
                for w in written:
                    add_source(data, "transcript", w["src"], "%d turns, %d words" % (w["turns"], w["words"]))
                write_json(data_path, data)
                rep.say("Sources added to the map.")
    rep.summary.update({"written": written, "out": out_dir})
    return rep.finish("%d transcript(s) normalized into %s" % (len(written), shown(repo, out_dir)),
                      "%d file(s) could not be read" % len(rep.findings))


def cmd_ingest_tracker(args):
    repo, data_path = locate(args)
    rep = Report("ingest-tracker", args.json)
    path = args.files[0] if args.files else None
    if not path or len(args.files) != 1:
        usage_exit("ingest tracker takes one export file")
    if not os.path.isfile(path):
        usage_exit("no such file: %s" % path)
    overrides = {}
    for m in args.map or []:
        if "=" not in m:
            usage_exit("--map takes \"Status=stage\"")
        k, v = m.rsplit("=", 1)
        if v.strip() not in STAGES:
            usage_exit("--map stage must be one of %s" % ", ".join(STAGES))
        overrides[norm_status(k)] = v.strip()
    try:
        rows, guessed = read_tracker_rows(path)
    except (ValueError, OSError) as e:
        rep.fail("tracker-unreadable", path, str(e))
        return rep.finish("", "the export could not be read")
    tool = args.tool if args.tool and args.tool != "auto" else (guessed or "generic")
    tickets, unmapped, dup = normalize_tickets(rows, tool, overrides)
    per = {}
    for t in tickets:
        per[t["stage"] or "?"] = per.get(t["stage"] or "?", 0) + 1
    rep.say("%s: %d row(s), %d ticket(s), tool %s%s" % (os.path.basename(path), len(rows), len(tickets), tool,
                                                         "" if guessed or args.tool not in (None, "auto") else
                                                         " (not recognized; read as generic)"))
    rep.say("by stage: %s" % ", ".join("%s %d" % (k, per[k]) for k in STAGES + ("?",) if k in per))
    for k, n in sorted(dup.items()):
        rep.signal("ticket-duplicate", k, "appears %d times in the export; the last row was kept" % n)
    for st, n in sorted(unmapped.items(), key=lambda x: -x[1]):
        rep.fail("status-unmapped", st, "%d ticket(s) have this status and no stage; pass --map \"%s=<%s>\""
                 % (n, st, "|".join(STAGES)))
    rep.summary.update({"tool": tool, "tickets": len(tickets), "per_stage": per, "unmapped": unmapped})
    if not tickets:
        rep.fail("tracker-unreadable", path, "no ticket found: the export needs a key or a title column")
    if rep.findings:
        return rep.finish("", "nothing written: %d problem(s)" % len(rep.findings))
    if args.dry_run:
        for t in tickets[:30]:
            rep.say("  %s [%s -> %s] %s" % (t["key"], t["status"], t["stage"], t["title"]))
        return rep.finish("dry run: %d ticket(s) read, nothing written" % len(tickets))
    data = load_data(data_path, rep)
    if data is None:
        return rep.finish("", "the map could not be read; run init first")
    old = [t for t in dicts(data, "tickets") if t.get("key") not in set(x["key"] for x in tickets)]
    data["tickets"] = sorted(old + tickets, key=lambda t: natural_key(t.get("key", "")))
    add_source(data, "tracker", "%s (%s export)" % (os.path.basename(path), tool), "%d tickets" % len(tickets))
    write_json(data_path, data)
    rep.say("tickets in the map: %d (%d from this export)" % (len(data["tickets"]), len(tickets)))
    return rep.finish("%d ticket(s) merged into the map" % len(tickets))


def cmd_ingest(args):
    if args.what == "transcript":
        return cmd_ingest_transcript(args)
    return cmd_ingest_tracker(args)


def cmd_check(args):
    repo, data_path = locate(args)
    rep = Report("check", args.json)
    data = load_data(data_path, rep)
    if data is None:
        return rep.finish("", "the map could not be read")
    check_map(data, repo, data_path, rep, stale=args.stale)
    return rep.finish("the map is coherent: %d piece(s)" % rep.summary["pieces"],
                      "%d problem(s) in the map" % len(rep.findings))


def cmd_sync(args):
    repo, data_path = locate(args)
    rep = Report("sync", args.json)
    raw = read_prs_file(args.from_file) if args.from_file else None
    data = load_data(data_path, rep)
    if data is None:
        return rep.finish("", "the map could not be read")
    pr_note = "from %s" % os.path.basename(args.from_file) if raw is not None else ""
    if raw is None and not args.no_gh:
        git = Git(repo)
        slug = github_slug(project_of(data).get("repo") or "")
        if git.ok or slug:
            raw, problem = fetch_prs(repo if git.ok else None, None if git.ok else slug)
            if problem:
                rep.signal("pr-not-synced", "gh", problem[1])
                pr_note = "not synced (%s)" % problem[0]
            else:
                pr_note = "from gh"
        else:
            pr_note = "not synced (no git repo and no GitHub URL in project.repo)"
    elif raw is None:
        pr_note = "not synced (--no-gh)"
    before = copy.deepcopy(data)
    if raw is not None:
        fetched, bad = convert_prs(raw)
        if bad:
            rep.fail("pr-state-unknown", "prs", "entries without a number or with an unknown state: %s"
                     % ", ".join(jd(n) for n in bad))
            return rep.finish("", "the PR list could not be read; nothing was written")
        numbers = set(p["n"] for p in fetched)
        kept = [p for p in dicts(data, "prs") if is_int(p.get("n")) and p["n"] not in numbers]
        data["prs"] = sorted(fetched + kept, key=lambda p: p["n"])
    pr_state = dict((p["n"], p.get("state")) for p in dicts(data, "prs") if is_int(p.get("n")))
    stage = dict((t["key"], t.get("stage")) for t in dicts(data, "tickets") if has_text(t.get("key")))
    changes, repointed = [], []
    git = Git(repo)
    main = main_branch(data)
    for it in dicts(data, "pieces"):
        level = it.get("level")
        if not is_int(level):
            continue
        merged, opened, done, active, _ = proofs(it, pr_state, stage)
        new, why = level, ""
        if (merged or done) and level < 3:
            new, why = 3, ("PR %d merged" % merged[0]) if merged else ("ticket %s %s" % (done[0], stage[done[0]]))
        elif not (merged or done) and (opened or active) and level < 2:
            new, why = 2, ("PR %d open" % opened[0]) if opened else ("ticket %s %s" % (active[0], stage[active[0]]))
        if new != level:
            it["level"] = new
            if it.get("proposal") is True:
                it.pop("proposal")
            changes.append({"id": it.get("id"), "from": level, "to": new, "why": why})
            rep.say("level: %s %d -> %d (%s)" % (it.get("id"), level, new, why))
        if merged and git.ok and isinstance(it.get("files"), list):
            for entry in it["files"]:
                if (isinstance(entry, list) and len(entry) == 2 and all(isinstance(x, str) for x in entry)
                        and entry[1] != main and path_inside(entry[0]) and git.exists(main, entry[0])):
                    rep.say("file: %s %s: %s -> %s" % (it.get("id"), entry[0], entry[1], main))
                    repointed.append({"id": it.get("id"), "file": entry[0], "from": entry[1], "to": main})
                    entry[1] = main
        mine = [n for n in (it.get("prs") or []) if n in pr_state] if isinstance(it.get("prs"), list) else []
        if it.get("level") == 2 and mine and all(pr_state[n] == "closed" for n in mine) and not active:
            rep.signal("pr-closed", it.get("id"), "level 2 and its PRs were closed without merging; reopen the work or "
                                                  "set the level back by hand")
    changed = data != before
    if changed:
        write_json(data_path, data)
    rep.say("prs: %d (%s) | tickets: %d | levels raised: %d | files pointed to %s: %d | file %s"
            % (len(pr_state), pr_note, len(stage), len(changes), main, len(repointed),
               "written" if changed else "unchanged"))
    rep.summary.update({"prs": len(pr_state), "pr_source": pr_note, "tickets": len(stage), "changes": changes,
                        "repointed": repointed, "written": changed})
    return rep.finish("%d level(s) raised" % len(changes) if changed else "nothing changed")


def cmd_touched(args):
    repo, data_path = locate(args)
    rep = Report("touched", args.json)
    head = args.head or "HEAD"
    for name in (args.base, head):
        if not REF_RE.match(name):
            usage_exit("invalid ref: %s" % name)
    data = load_data(data_path, rep)
    if data is None:
        return rep.finish("", "the map could not be read")
    git = Git(repo)
    if not git.ok:
        rep.signal("no-git", repo, "not a git repo: two commits cannot be compared")
        return rep.finish("", "skipped: no git", result="SKIP", code=0)
    for name in (args.base, head):
        rc, _, _ = run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", name + "^{commit}"])
        if rc != 0:
            usage_exit("git does not know the ref %s" % name)
    rc, out, _ = run(["git", "-C", repo, "diff", "--name-only", "--relative", args.base, head])
    own = ("docs/journey-map/", VENDOR_REL + "/")
    changed = sorted(l.strip() for l in out.split("\n") if l.strip() and not l.strip().startswith(own))
    cited, touched = set(), []
    for it in dicts(data, "pieces"):
        pairs, _ = file_pairs(it)
        paths = set(p for p, _ in pairs)
        cited |= paths
        hit = sorted(paths & set(changed))
        if hit:
            touched.append({"id": it.get("id"), "name": it.get("name"), "level": it.get("level"), "files": hit})
    uncited = [f for f in changed if f not in cited]
    inventory = load_screens(data_path) or {"screens": []}
    reread = sorted(str(s.get("id")) for s in inventory["screens"] if isinstance(s, dict)
                    and set(s.get("files") if isinstance(s.get("files"), list) else []) & set(changed))
    rep.say("files changed between %s and %s: %d (the map itself left out)" % (args.base, head, len(changed)))
    rep.say("pieces touched (%d): re-read each card against the code" % len(touched))
    for t in touched:
        rep.say("- %s  %s: %s" % (t["id"], t["name"], ", ".join(t["files"])))
    rep.say("changed files no piece cites (%d): a new piece, or a file to add to a card" % len(uncited))
    for f in uncited[:60]:
        rep.say("- %s" % f)
    if len(uncited) > 60:
        rep.say("- ... and %d more" % (len(uncited) - 60))
    if inventory["screens"]:
        rep.say("screens to re-read (%d): run `screens scan` again and open again the ones the person sees "
                "changed%s" % (len(reread), ": " + ", ".join(reread) if reread else ""))
    rep.summary.update({"base": args.base, "head": head, "changed": len(changed), "touched": touched,
                        "uncited": uncited, "screens": reread})
    return rep.finish("%d piece(s) touched, %d file(s) without a piece" % (len(touched), len(uncited)))


def cmd_summary(args):
    repo, data_path = locate(args)
    rep = Report("summary", args.json)
    data = load_data(data_path, rep)
    if data is None:
        return rep.finish("", "the map could not be read")
    pieces = dicts(data, "pieces")

    def lvl(it):
        n = it.get("level")
        return n if is_int(n) and 0 <= n <= 4 else None

    per_level = [sum(1 for it in pieces if lvl(it) == n) for n in range(5)]
    unverified = [it.get("id") for it in pieces if has_text(it.get("unverified"))]
    proposals = [it.get("id") for it in pieces if it.get("proposal") is True]
    owner_open = [it.get("id") for it in pieces if open_decision(it) and it["decision"].get("who") == "owner"]
    team_open = [it.get("id") for it in pieces if open_decision(it) and it["decision"].get("who") == "team"]
    leaks = [it.get("id") for it in pieces if isinstance(it.get("leak"), dict)]
    ticket_only = [it.get("id") for it in pieces if lvl(it) is not None and lvl(it) >= 2 and it.get("files") == []]
    rep.say("pieces: %d | per level 0-4: %s" % (len(pieces), per_level))
    rep.say("cards with 'unverified': %d | proposals not yet approved: %d | proven only by a ticket: %d"
            % (len(unverified), len(proposals), len(ticket_only)))
    rep.say("owner decisions open: %d | team decisions open: %d | leaks: %d | next steps: %d | asks: %d"
            % (len(owner_open), len(team_open), len(leaks), len(dicts(data, "next")), len(dicts(data, "asks"))))
    rep.say("sources: %s" % ("; ".join("%s %s" % (s.get("kind"), s.get("ref")) for s in dicts(data, "sources"))
                             or "none"))
    inventory = load_screens(data_path)
    screens = {}
    if inventory is not None:
        rows = [s for s in inventory["screens"] if isinstance(s, dict)]
        screens = {"n": len(rows), "opened": sum(1 for s in rows if isinstance(s.get("live"), dict)),
                   "with_picture": sum(1 for s in rows if s.get("captures")), "d": inventory.get("d"),
                   "unnamed": sum(b.get("unnamed", 0) for s in rows if not is_filled(s.get("same"))
                                  for b in (obj_of(obj_of(s.get("code")).get("types"))).values()
                                  if isinstance(b, dict) and is_int(b.get("unnamed")))}
        rep.say("screens in the inventory: %d | opened live: %d | with a picture: %d | controls without a name in the "
                "code: %d | inventory of %s" % (screens["n"], screens["opened"], screens["with_picture"],
                                                 screens["unnamed"], screens["d"]))
    evals = [e for e in (load_evals(data_path) or []) if isinstance(e, dict)]
    for e in evals:
        rep.say("scores of the screens: %s | target: %s | %s | by %s | %d screen(s)%s" % (
            e.get("name"), e.get("target"), e.get("d"), e.get("by"), len(e.get("screens") or []),
            " | reference" if e.get("reference") is True else ""))
    since = args.since or "HEAD"
    if not REF_RE.match(since):
        usage_exit("invalid ref: %s" % since)
    new, rose, fell, old = [], [], [], None
    git = Git(repo)
    rel = os.path.relpath(data_path, repo).replace(os.sep, "/")
    if git.ok and not rel.startswith(".."):
        rc, out, _ = run(["git", "-C", repo, "show", "%s:%s%s" % (since, git.prefix, rel)])
        if rc == 0:
            try:
                old = json.loads(out)
            except ValueError:
                old = None
    if isinstance(old, dict):
        before = dict((it.get("id"), it) for it in dicts(old, "pieces"))
        for it in pieces:
            was = before.get(it.get("id"))
            entry = {"id": it.get("id"), "name": it.get("name"), "level": lvl(it), "prs": it.get("prs"),
                     "tickets": it.get("tickets")}
            if was is None:
                new.append(entry)
            elif lvl(was) is not None and lvl(it) is not None and lvl(it) != lvl(was):
                entry["from"] = lvl(was)
                (rose if lvl(it) > lvl(was) else fell).append(entry)
        for title, group in (("new pieces", new), ("rose", rose), ("fell", fell)):
            rep.say("%s since %s (%d):" % (title, since, len(group)))
            for e in group:
                rep.say("- %s  %s%s" % (e["id"], e["name"], "" if "from" not in e else ": %d -> %d" % (e["from"],
                                                                                                    e["level"])))
    else:
        rep.signal("no-baseline", since, "no earlier map at %s to compare with: every piece counts as new" % since)
        new = [{"id": it.get("id"), "name": it.get("name"), "level": lvl(it)} for it in pieces]
    rep.summary.update({"pieces": len(pieces), "per_level": per_level, "unverified": unverified,
                        "proposals": proposals, "owner_open": owner_open, "team_open": team_open, "leaks": leaks,
                        "ticket_only": ticket_only, "next": len(dicts(data, "next")), "asks": len(dicts(data, "asks")),
                        "since": since, "compared": isinstance(old, dict), "new": new, "rose": rose, "fell": fell,
                        "screens": screens, "evaluations": [e.get("id") for e in evals]})
    return rep.finish("%d piece(s); %d new, %d rose" % (len(pieces), len(new), len(rose)))


def cmd_stamp(args):
    repo, data_path = locate(args)
    rep = Report("stamp", args.json)
    day = args.date or today()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", day) or parse_date(day) is None:
        usage_exit("--date is YYYY-MM-DD")
    data = load_data(data_path, rep)
    if data is None:
        return rep.finish("", "the map could not be read")
    before = copy.deepcopy(data)
    git = Git(repo)
    stamped = 0
    if git.ok:
        for it in dicts(data, "pieces"):
            pairs, _ = file_pairs(it)
            old = it.pop("commit", None)
            if not pairs:
                continue
            path, branch = pairs[0]
            last = git.last_commit(branch, path) if path_inside(path) else None
            if last is None:
                rep.fail("file-missing", it.get("id"), "no stamp: the main file %s has no commit on %s" % (path, branch))
                if old is not None:
                    it["commit"] = old
                continue
            it["commit"] = {"h": last[1], "d": last[2], "ref": branch}
            stamped += 1
            if it["commit"] != old:
                rep.say("stamp: %s %s (%s, %s)" % (it.get("id"), last[1], last[2], path))
    data["updated"] = day
    changed = data != before
    if changed:
        write_json(data_path, data)
    rep.summary.update({"stamped": stamped, "updated": day, "written": changed, "git": git.ok})
    if not git.ok:
        rep.signal("no-git", repo, "not a git repo: commits were not stamped")
        return rep.finish("", "`updated` set to %s; no commits stamped (not a git repo)" % day, result="SKIP", code=0)
    rep.say("stamped: %d piece(s) | updated: %s" % (stamped, day))
    return rep.finish("%d piece(s) stamped, updated %s" % (stamped, day),
                      "%d piece(s) left without a stamp" % len(rep.findings))


def cmd_build(args):
    repo, data_path = locate(args)
    rep = Report("build", args.json)
    tpl_path = find_template(args.template, repo)
    if tpl_path is None:
        return template_missing(rep)
    template = read_text(tpl_path)
    if fill_template(template, {}) is None:
        usage_exit("the template %s has no <script type=\"application/json\" id=\"data\"> block" % tpl_path)
    data = load_data(data_path, rep)
    if data is None:
        return rep.finish("", "the map could not be read; no page written")
    check_map(data, repo, data_path, rep, stale=False)
    if rep.findings:
        return rep.finish("", "%d problem(s) in the map; no page written (run check)" % len(rep.findings))
    html = fill_template(template, page_payload(data, load_screens(data_path), load_evals(data_path)))
    if args.no_fonts:
        html = "\n".join(l for l in html.split("\n") if "fonts.googleapis.com" not in l and "fonts.gstatic.com" not in l)
    if first_non_ascii_line(html) is not None:
        usage_exit("the template %s must be pure ASCII: a character beyond ASCII is on line %s"
                   % (tpl_path, first_non_ascii_line(template) or "%d of the page" % first_non_ascii_line(html)))
    out = os.path.abspath(args.out) if args.out else os.path.join(os.path.dirname(data_path), "index.html")
    write_text(out, html)
    rep.say("Page written: %s (%d bytes)" % (shown(repo, out), len(html)))
    rep.summary.update({"out": out, "template": tpl_path, "bytes": len(html)})
    js = page_script(html)
    if shutil.which("node") is None:
        rep.signal("node-missing", "node", "node is not installed: the page script was not syntax-checked")
    elif js is not None:
        problem = node_check(js)
        if problem:
            rep.fail("page-script-invalid", shown(repo, out), "the page script fails node --check: %s" % problem)
    return rep.finish("page written at %s" % shown(repo, out), "the page was written but its script is broken")


BROWSERS = (
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "microsoft-edge", "msedge",
    "brave-browser", "brave",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
)
RE_EXPORT_SIZE = re.compile(r"<meta\b[^>]*name=[\"']export-size[\"'][^>]*content=[\"'](\d+)x(\d+)[\"']", re.I)
EXPORT_MAX_H = 16000


def find_browser():
    """A Chromium-family browser that runs headless: $JOURNEY_MAPPER_BROWSER first, then the usual places."""
    for cand in (os.environ.get("JOURNEY_MAPPER_BROWSER"),) + BROWSERS:
        if not cand:
            continue
        if os.sep in cand or cand.startswith("/") or ":\\" in cand:
            if os.path.isfile(cand):
                return cand
        else:
            found = shutil.which(cand)
            if found:
                return found
    return None


def crop_png(path, width, height):
    """Crop an 8-bit RGB or RGBA PNG (what Chromium writes) to its top-left width x height, in place.
    Standard library only: undo the scanline filters, cut, write back with no filter."""
    import struct
    import zlib
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos, chunks, idat = 8, [], b""
    while pos < len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + n]
        pos += 12 + n
        if kind == b"IDAT":
            idat += body
        else:
            chunks.append((kind, body))
    w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", chunks[0][1])
    if depth != 8 or ctype not in (2, 6) or interlace:
        raise ValueError("unsupported PNG layout")
    bpp = 3 if ctype == 2 else 4
    stride = w * bpp
    raw = zlib.decompress(idat)
    rows, prev = [], bytearray(stride)
    for y in range(min(h, height)):
        ftype, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if ftype == 1:
                line[i] = (line[i] + a) & 255
            elif ftype == 2:
                line[i] = (line[i] + b) & 255
            elif ftype == 3:
                line[i] = (line[i] + ((a + b) >> 1)) & 255
            elif ftype == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(bytes(line))
        prev = line
    cw, ch = min(w, width), len(rows)
    out = b"".join(b"\x00" + r[:cw * bpp] for r in rows)

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xffffffff)
    head = struct.pack(">IIBBBBB", cw, ch, 8, ctype, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(out, 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(blob)
    return cw, ch


def page_url(page, query, card=None):
    import pathlib
    url = pathlib.Path(page).resolve().as_uri() + ("?" + query if query else "")
    return url + ("#card/" + card if card else "")


def headless(browser, profile, extra, url, timeout=120):
    return run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                "--no-default-browser-check", "--user-data-dir=" + profile, "--virtual-time-budget=6000"]
               + extra + [url], timeout=timeout)


def cmd_export(args):
    repo, data_path = locate(args)
    rep = Report("export", args.json)
    page = os.path.abspath(args.page) if args.page else os.path.join(os.path.dirname(data_path), "index.html")
    if not os.path.isfile(page):
        rep.fail("page-missing", page, "no page to export; run: journey_map.py build")
        return rep.finish("", "no page to export")
    if args.lang and args.lang not in LANGS:
        usage_exit("--lang is en or pt")
    if args.card and not re.match(r"^[A-Za-z0-9_.:-]+$", args.card):
        usage_exit("--card takes a piece id")
    browser = find_browser()
    if browser is None:
        rep.fail("browser-missing", "browser", "export needs Chrome, Chromium, Edge or Brave; install one, or set "
                                               "JOURNEY_MAPPER_BROWSER to its path")
        return rep.finish("", "no browser to render the page", result="SKIP")
    png = args.png
    pdf = args.pdf
    if not png and not pdf:
        base = os.path.join(os.path.dirname(page), "journey-map" + ("-" + args.card if args.card else ""))
        png = base + ".png"
    width = args.width or (390 if args.mobile else 1440)
    query = "lang=" + args.lang if args.lang else ""
    profile = tempfile.mkdtemp(prefix="journey-map-browser-")
    written = []
    try:
        crop = None
        if png:
            if args.mobile:
                # Chromium will not lay a window out narrower than 500 px: the phone view renders in a frame of
                # the right size inside a wider window, and the picture is cropped to the frame.
                height = args.height or 844
                frame = os.path.join(profile, "phone.html")
                write_text(frame, "<!doctype html><meta charset=utf-8><style>html,body{margin:0;background:#fff}"
                                  "iframe{display:block;border:0;width:%dpx;height:%dpx}</style><iframe src=\"%s\">"
                                  "</iframe>" % (width, height, page_url(page, query, args.card)))
                crop = (width, height)
                url = page_url(frame, "")
                width, height = max(width, 520), height + 120
            elif args.card:
                # one card: the page as a person sees it, one screen tall
                height = args.height or 1000
                url = page_url(page, query, args.card)
            else:
                url = page_url(page, "export=1" + ("&" + query if query else ""))
                rc, dom, _ = headless(browser, profile, ["--dump-dom", "--window-size=%d,1000" % width], url)
                m = RE_EXPORT_SIZE.search(dom or "")
                if m:
                    width, height = max(width, int(m.group(1))), int(m.group(2)) + 8
                else:
                    height = args.height or 2400
                    rep.signal("export-size-missing", page, "the page did not report its size in export mode (an older "
                               "template?): the picture is %d px tall and may be cut or padded" % height)
                if height > EXPORT_MAX_H:
                    rep.signal("export-cut", page, "the map is %d px tall; the picture stops at %d" % (height, EXPORT_MAX_H))
                    height = EXPORT_MAX_H
            out = os.path.abspath(png)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            rc, _, err = headless(browser, profile, ["--window-size=%d,%d" % (width, height),
                                                     "--force-device-scale-factor=%d" % args.scale,
                                                     "--screenshot=" + out], url)
            if rc != 0 or not os.path.isfile(out):
                rep.fail("export-failed", out, "the browser did not write the picture (%s)"
                         % ((err or "").strip().split("\n")[-1][:160] or "no message"))
            else:
                if crop:
                    try:
                        width, height = crop_png(out, crop[0] * args.scale, crop[1] * args.scale)
                        width, height = width // args.scale, height // args.scale
                    except (ValueError, OSError) as e:
                        rep.signal("export-cut", out, "could not crop the phone picture (%s): it keeps the wider "
                                                      "window" % e)
                written.append(out)
                rep.say("PNG: %s (%dx%d css px, scale %d)" % (shown(repo, out), width, height, args.scale))
        if pdf:
            out = os.path.abspath(pdf)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            url = page_url(page, "export=1" + ("&" + query if query else ""))
            rc, _, err = headless(browser, profile, ["--no-pdf-header-footer", "--print-to-pdf=" + out], url)
            if rc != 0 or not os.path.isfile(out):
                rep.fail("export-failed", out, "the browser did not write the PDF (%s)"
                         % ((err or "").strip().split("\n")[-1][:160] or "no message"))
            else:
                written.append(out)
                rep.say("PDF: %s" % shown(repo, out))
    finally:
        shutil.rmtree(profile, True)
    rep.summary.update({"written": written, "browser": browser})
    return rep.finish("exported %s" % ", ".join(shown(repo, w) for w in written), "export failed")


def cmd_vendor(args):
    repo, _ = locate(args)
    rep = Report("vendor", args.json)
    tpl = find_template(None)
    if tpl is None:
        return template_missing(rep)
    dest = os.path.join(repo, VENDOR_REL)
    os.makedirs(dest, exist_ok=True)
    shutil.copyfile(os.path.abspath(__file__), os.path.join(dest, "journey_map.py"))
    shutil.copyfile(tpl, os.path.join(dest, "template.html"))
    collector = os.path.join(os.path.dirname(os.path.abspath(__file__)), COLLECTOR_NAME)
    if os.path.isfile(collector):  # the read-only script a browser runs for `screens live`
        shutil.copyfile(collector, os.path.join(dest, COLLECTOR_NAME))
    rep.say("Copied the tool, the template and %s into %s" % (COLLECTOR_NAME, shown(repo, dest)))
    rep.say("CI step: python3 -I -B %s/journey_map.py check --stale" % VENDOR_REL)
    return rep.finish("tool vendored into %s" % shown(repo, dest))


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = Parser(prog="journey_map.py", description="journey-mapper: the product on its customer's journey.",
                allow_abbrev=False)
    sub = ap.add_subparsers(dest="cmd")
    sub.required = True
    parsers = {}
    for name in ("init", "fetch", "inventory", "ingest", "check", "sync", "touched", "summary", "stamp", "build",
                 "export", "vendor", "screens"):
        p = sub.add_parser(name, allow_abbrev=False)
        p.add_argument("--repo")
        p.add_argument("--data")
        p.add_argument("--json", action="store_true")
        parsers[name] = p
    p = parsers["init"]
    p.add_argument("--name")
    p.add_argument("--short")
    p.add_argument("--customer")
    p.add_argument("--team")
    p.add_argument("--repo-url", dest="repo_url")
    p.add_argument("--branch")
    p.add_argument("--lang", default="en")
    p = parsers["fetch"]
    p.add_argument("url")
    p.add_argument("--dest")
    p.add_argument("--depth", type=int)
    p = parsers["ingest"]
    p.add_argument("what", choices=("transcript", "tracker"))
    p.add_argument("files", nargs="+")
    p.add_argument("--out")
    p.add_argument("--tool", default="auto", choices=("auto", "jira", "clickup", "linear", "asana", "trello",
                                                      "github", "notion", "monday", "generic"))
    p.add_argument("--map", action="append")
    p.add_argument("--dry-run", dest="dry_run", action="store_true")
    parsers["check"].add_argument("--stale", action="store_true")
    parsers["sync"].add_argument("--from", dest="from_file")
    parsers["sync"].add_argument("--no-gh", dest="no_gh", action="store_true")
    parsers["inventory"].add_argument("--no-gh", dest="no_gh", action="store_true")
    parsers["touched"].add_argument("--base", required=True)
    parsers["touched"].add_argument("--head")
    parsers["summary"].add_argument("--since")
    parsers["stamp"].add_argument("--date")
    parsers["build"].add_argument("--out")
    parsers["build"].add_argument("--template")
    parsers["build"].add_argument("--no-fonts", dest="no_fonts", action="store_true")
    p = parsers["export"]
    p.add_argument("--png")
    p.add_argument("--pdf")
    p.add_argument("--card")
    p.add_argument("--page")
    p.add_argument("--lang")
    p.add_argument("--mobile", action="store_true")
    p.add_argument("--width", type=int)
    p.add_argument("--height", type=int)
    p.add_argument("--scale", type=int, choices=(1, 2), default=1)
    p = parsers["screens"]
    p.add_argument("action", choices=("scan", "live"))
    p.add_argument("--plan")
    p.add_argument("--depth", type=int, default=TREE_DEPTH)
    p.add_argument("--id")
    p.add_argument("--from", dest="from_file")
    p.add_argument("--capture")
    p.add_argument("--width", type=int)
    p.add_argument("--source")
    p.add_argument("--date")
    args = ap.parse_args(argv)
    return {"init": cmd_init, "fetch": cmd_fetch, "inventory": cmd_inventory, "ingest": cmd_ingest,
            "check": cmd_check, "sync": cmd_sync, "touched": cmd_touched, "summary": cmd_summary, "stamp": cmd_stamp,
            "build": cmd_build, "export": cmd_export, "vendor": cmd_vendor, "screens": cmd_screens}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

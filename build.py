"""Build SYNTAX's site and its syntax files. Run from this folder: python3 build.py

Each syntax is read from the instance that holds it, never copied by hand: the board game syntax comes from
boardgameBuilder's palette.py and block_meta.py, the record syntax from Zariia's website/record-syntax.json, the personhood and life syntaxes from
Split-Domain Cognition's personhood-syntax.json and life-syntax.json, the framework syntax from the Museum of
Vestigial Desire's framework-syntax.json. It is written to site/<name>.json (the syntax as data)
and site/<name>/index.html (the syntax as a page). The build stops if VERSION and the newest entry in
CHANGELOG.md disagree, or if a syntax is not named by a primary name.
"""
import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BGB = HERE.parent / "boardgame-builder"
ZARIIA = HERE.parent / "zariia"
sys.path.insert(0, str(BGB))

import palette  # noqa: E402
from block_meta import meta_for  # noqa: E402
from site_config import TOOL_URL, WIKI_URL  # noqa: E402

VERSION = (HERE / "VERSION").read_text().strip()
newest = re.search(r"^## (\S+)", (HERE / "CHANGELOG.md").read_text(), re.M).group(1)
if newest != VERSION:
    sys.exit(f"VERSION is {VERSION} but the newest CHANGELOG entry is {newest}")

# A syntax is named by the primary name of the kind of thing it breaks up, in plain lower case: never a tool or a brand
# One exception, his word of 13 November 2026 ("NSM is" the name of the syntax): a name in capitals, for NSM, written NSMnum
# from 15 November 2026 to avoid a collision with the Natural Semantic Metalanguage (his words: "find something with no collissions").
# A hyphenated word is still one plain word (agent-based, 30 November 2026), and an acronym is shown beside the name, never in it.
PRIMARY_NAME = re.compile(r"^([a-z]+(-[a-z]+)*( [a-z]+(-[a-z]+)*)*|[A-Z]{2,}|NSMnum)$")

games = json.loads((BGB / "games.json").read_text())
SYNTAXES = [{
    "name": "board game",
    "read_from": "boardgameBuilder",
    "slug": "board-game",
    "breaks_up": "a board game, or any game played at a table with things at hand",
    "left_out": palette.LEFT_OUT,
    "element_types": [{
        "name": d["display"],
        "holds": "several" if d.get("multi") else "one",
        "need": d["need"],
        **({"helps": d["helps"]} if "helps" in d else {}),
        "description": d["description"],
        "elements": [{"name": b["display"], "description": meta_for(b["id"])["description"]} for b in d["blocks"]],
    } for d in palette.DIMENSIONS],
    "instances": [{"name": "boardgameBuilder", "url": TOOL_URL,
                   "what": "a tool for designing a board game from these elements, with a public wiki of what each combination tends to produce",
                   "links": [("the wiki", WIKI_URL)]}],
    "described_entities": [{"name": g["title"].split(" — ")[0], "url": f"{TOOL_URL}/#games/{g['id']}"} for g in games],
}]

record = json.loads((ZARIIA / "website" / "record-syntax.json").read_text())
SYNTAXES.append({
    "name": record["name"],
    "read_from": "Zariia",
    "slug": record["name"],
    "breaks_up": record["breaks_up"],
    "left_out": record["left_out"],
    "element_types": record["element_types"],
    "instances": [{"name": "Zariia", "url": "https://zariia.org/simulator",
                   "what": "a record simulator: upload two tracks and download one record, the second track sealed inside it with a key",
                   "links": [("zariia.org", "https://zariia.org")]}],
    "described_entities": [],
})

personhood = json.loads((HERE.parent / "splitdomaincognition" / "personhood-syntax.json").read_text())
SYNTAXES.append({
    "name": personhood["name"],
    "read_from": "Split-Domain Cognition",
    "slug": personhood["name"],
    "breaks_up": personhood["breaks_up"],
    "left_out": personhood["left_out"],
    "element_types": personhood["element_types"],
    "instances": [
        {"name": "Split-Domain Cognition", "url": "https://splitdomaincognition.org",
         "what": "the principle that language work and judgement work are unlike kinds of thinking, kept apart in the service of the intent of the person doing the work",
         "links": []},
        {"name": "Koher", "url": "https://koher.app",
         "what": "Split-Domain Cognition's child: free, open-source tools built on the principle",
         "links": []},
    ],
    "described_entities": [],
})

framework = json.loads((HERE.parent / "museumofvestigialdesire.net" / "framework-syntax.json").read_text())
SYNTAXES.append({
    "name": framework["name"],
    "read_from": "the Museum of Vestigial Desire",
    "slug": framework["name"],
    "breaks_up": framework["breaks_up"],
    "left_out": framework["left_out"],
    "element_types": framework["element_types"],
    "instances": [
        {"name": "Museum of Vestigial Desire", "url": "https://museumofvestigialdesire.net",
         "what": "the framework the syntax is read from: a museum, begun in 2012, of desires that have outlived their objects",
         "links": []},
    ],
    "described_entities": [],
})

life = json.loads((HERE.parent / "splitdomaincognition" / "life-syntax.json").read_text())
SYNTAXES.append({
    "name": life["name"],
    "read_from": "Split-Domain Cognition",
    "slug": life["name"],
    "breaks_up": life["breaks_up"],
    "left_out": life["left_out"],
    "note": life["note"],
    "element_types": life["element_types"],
    "instances": [
        {"name": "Split-Domain Cognition's animal-rights variant", "url": "https://splitdomaincognition.org/variants/animal-rights-and-veganism/v1/",
         "what": "the rights position the syntax is read from: whether a use of an animal should exist, never how well the animal is treated inside it",
         "links": []},
    ],
    "described_entities": [],
})

# The small model syntax and its builder (his words, 13 November 2026: "can a small model builder (qith approx reading
# of the kind of outout and accuracy) be made? -- syntax", then "make builder and deploy"). The syntax and the table of
# models built so far, each with what was measured on it, are kept with the builder, ungli, in projects/ungli/.
SMB = HERE / "projects" / "ungli"
small = json.loads((SMB / "nsmnum-syntax.json").read_text())
MODELS = json.loads((SMB / "models.json").read_text())
SYNTAXES.append({
    "name": small["name"],
    "read_from": "ungli",
    "slug": "nsmnum",
    "breaks_up": small["breaks_up"],
    "left_out": small["left_out"],
    "note": small["note"],   # which NSMnum this is, and which it is not (13 November 2026)
    "element_types": small["element_types"],
    "instances": [{"name": "ungli", "url": "https://ungli.syntax.prayasabhinav.net",
                   "what": "a builder: design a task as steps of NSMnum (Narrow Small Models [numerating]) and plain code, and read beside each model what the nearest models already built were measured to do and what their records say to check. Its name is from ungli rakhna, to put a finger on the exact spot, which is all a model here does",
                   "links": [("the ungli skill for Claude Code", "https://github.com/koherarchitecture/ungli#the-ungli-skill-for-claude-code")]},
                  {"name": "ek-ungli", "url": "https://ek-ungli.syntax.prayasabhinav.net",
                   "what": "a variant of ungli for one model (Prayas, 1 December 2026: \"link ek-ungli from nsmnum syntax page\"): lay out one NSMnum from blocks, key your own texts on a blind sheet, train it in the page from nothing, and download it once it agrees with keys it was not trained on",
                   "links": []}],
    "described_entities": [{"name": m["name"], "url": f"https://ungli.syntax.prayasabhinav.net/#{m['slug']}"} for m in MODELS if m.get("listed", True)],
    # small tasks from ordinary work, none built, read from ungli's own file (his words, 15 November 2026: "Put examples of
    # small tasks on syntax site and ungli"); each opens in ungli at #task/<slug>
    "small_tasks": json.loads((SMB / "small-tasks.json").read_text()),
})

# The band syntax, read from Bairang (his words, 13 November 2026: "bairang is a kind of thing which has syntax - it is
# example"). Bairang is the band described in it; until then it had a page and a place in the menu of its own here.
band = json.loads((HERE.parent / "koher" / "bairang" / "band-syntax.json").read_text())
SYNTAXES.append({
    "name": band["name"],
    "read_from": "Bairang",
    "slug": band["name"],
    "breaks_up": band["breaks_up"],
    "left_out": band["left_out"],
    "note": band["note"],
    "element_types": band["element_types"],
    "instances": [],
    "described_entities": [{"name": "Bairang", "url": "https://bairang.koher.app"}],
})

# The intelligence syntax, read from the Museum of Vestigial Desire's Intelligence section (his words, 14 November 2026:
# "create a intelligence syntax and builder"). It is kept with its builder in projects/jaisa-des-waisa-bhes/; each element
# carries the passage of the Museum page it is read from. Its builder is jaisa (his word, 14 November 2026: "jaisa locked"),
# at jaisa.syntax.prayasabhinav.net.
INTEL = HERE / "projects" / "jaisa-des-waisa-bhes"
intelligence = json.loads((INTEL / "intelligence-syntax.json").read_text())
SYNTAXES.append({
    "name": intelligence["name"],
    "read_from": "the Museum of Vestigial Desire's Intelligence section, Split-Domain Cognition and Koher",
    "slug": intelligence["name"],
    "breaks_up": intelligence["breaks_up"],
    "left_out": intelligence["left_out"],
    "note": intelligence["note"],
    "sources": intelligence["sources"],   # the three pages, cited and linked on its page (his words: "Cite and link intelligence text")
    "element_types": intelligence["element_types"],
    "instances": [{"name": "jaisa", "url": "https://jaisa.syntax.prayasabhinav.net",
                   "what": "a builder: choose an element of each type and read, cited and linked, the passages of the Museum your choices rest on. Its name is from jaisa des waisa bhes, as the land, so the dress",
                   "links": []}],
    "described_entities": [],
})

# The agent-based model (ABM) syntax, adopted by Prayas on 30 November 2026 (his word: "approved"), with its acronym beside
# its name (his words: "put acronym (ABM) next to it"). It is kept with its builder, taali, inside the AgentJS repository (agentjs/AgentJS/taali/, from 30 November 2026); its
# builder, taali, is at taali.syntax.prayasabhinav.net (deployed 30 November 2026 on his word).
ABM = HERE.parent / "agentjs" / "AgentJS" / "taali"
abm = json.loads((ABM / "abm-syntax.json").read_text())
SYNTAXES.append({
    "name": abm["name"],
    "acronym": abm["acronym"],
    "read_from": "AgentJS",
    "slug": "agent-based-model",
    "breaks_up": abm["breaks_up"],
    "left_out": abm["left_out"],
    "element_types": abm["element_types"],
    "instances": [{"name": "taali", "url": "https://taali.syntax.prayasabhinav.net",
                   "what": "a builder: make an agent-based model by dragging one block into each slot, set its numbers with sliders and watch it run, with no code typed; save it as JSON or YAML, or as a web page and plain JavaScript to keep. Its name is from taali ek haath se nahi bajti, a clap does not ring from one hand",
                   "links": []},
                  {"name": "AgentJS", "url": "https://prayasabhinav.github.io/AgentJS/",
                   "what": "the JavaScript library a model of this kind runs on, in taali and in the code taali writes",
                   "links": [("source", "https://github.com/prayasabhinav/AgentJS")]}],
    "described_entities": [],
})

# Every element type says whether a thing of that kind needs it, so completeness can be checked by type: a thing is
# complete when every essential type is decided, and an optional type says what deciding it does (Prayas, 19 October 2026).
for s in SYNTAXES:
    # An exclusion said only by absence from a list is not said: every syntax states what it leaves out.
    if not s.get("left_out"):
        sys.exit(f"'{s['name']}' does not state what it leaves out")
    if not PRIMARY_NAME.match(s["name"]):
        sys.exit(f"'{s['name']}' is not a primary name: name a syntax for the kind of thing it breaks up")
    for t in s["element_types"]:
        if t.get("need") not in ("essential", "optional"):
            sys.exit(f"'{s['name']}': element type '{t['name']}' does not say whether it is essential or optional")
        if t["need"] == "optional" and not t.get("helps"):
            sys.exit(f"'{s['name']}': optional element type '{t['name']}' does not say what deciding it does")

e = html.escape
label = lambda s: s['name'] + (f" ({s['acronym']})" if s.get('acronym') else '')
STYLE = (HERE / "style.css").read_text()


MARK = (HERE / "brand" / "syntax-mark.svg").read_text()
SOURCE = "https://github.com/syntax-context/core"


def nav(current):
    links = [("/", "Home", "home"), ("/syntaxes/", "Syntaxes", "syntaxes"), ("/notes/", "Notes", "notes")]
    mark = lambda key: ' aria-current="page"' if key == current else ""
    return "".join(f'<a href="{href}"{mark(key)}>{e(text)}</a>' for href, text, key in links)


def family_mark(s):
    """A syntax's mark, by the family rule: one row per element type, three cells a row, one lit in
    each row at a place set by the syntax's name, the last row's lit cell warm. SYNTAX's own mark is
    the same rule drawn by hand for three rows."""
    rows = len(s["element_types"])
    cells = ""
    for i, t in enumerate(s["element_types"]):
        lit = hashlib.sha256(f'{s["name"]}/{t["name"]}'.encode()).digest()[0] % 3
        for c in range(3):
            fill = "#12213f" if c != lit else "#e8a53a" if i == rows - 1 else "#1848c0"
            cells += f'<rect x="{4 + 40 * c}" y="{4 + 40 * i}" width="32" height="32" rx="3" fill="{fill}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 {40 * rows}" role="img" aria-label="The {e(s["name"])} syntax">'
            f'<title>The {e(s["name"])} syntax: {rows} element types, one element chosen from each</title>'
            f'<rect width="120" height="{40 * rows}" rx="6" fill="#0a1428"/>{cells}</svg>')


SITE = "https://syntax.prayasabhinav.net"
DESCRIPTION = "SYNTAX breaks kinds of things into element types and elements, so that each thing of that kind can be described, compared and made from the same parts."


def small_tasks(tasks):
    """the Small tasks section of a syntax's page: each task, its steps and their blocks, and where it opens in ungli"""
    if not tasks: return ""
    def step(x):
        blocks = " · ".join(e(v) for v in {**x.get("slots", {}), **x.get("code", {})}.values())
        if x["kind"] == "code": return f'<li>Code: {e(x["does"])}<br><span class="aside">Blocks: {blocks}</span></li>'
        return f'<li>An NSMnum: {e(x["does"])} Then code: {e(x["then"])}<br><span class="aside">Blocks: {blocks}</span></li>'
    return ('<h2 id="small-tasks">Small tasks</h2><p>Tasks from ordinary work, each set out as a few steps of code and at most one NSMnum. None of them is built. '
            'Each opens in ungli, which shows beside it the NSMnum I have built for the most similar jobs, with what each was measured to do. An NSMnum that points hands back a place in the text, never words of its own.</p>'
            + "".join(f'<h3>{e(x["name"])}</h3><p>{e(x["task"])}</p><ol>{"".join(step(s) for s in x["steps"])}</ol>'
                      f'<p><a href="https://ungli.syntax.prayasabhinav.net/#task/{e(x["slug"])}">Open it in ungli</a></p>' for x in tasks))

def page(title, body, current, field=None, og="home", description=DESCRIPTION, path="/"):
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SYNTAX">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/og/{og}.png?v={VERSION}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}: its mark beside its name">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/fonts/mukta-400.woff2" as="font" type="font/woff2" crossorigin>
<style>{STYLE}</style>
</head>
<body>
<div class="page">
<div class="field">{field or f'<a href="/">{MARK}<span class="word">SYNTAX</span></a>'}<span class="v">{"" if field is None else '<a href="/">SYNTAX</a> · '}Version {VERSION}</span></div>
<div class="sheet">
<nav class="nav">{nav(current)}</nav>
<main>{body}</main>
<footer><p>SYNTAX is a project of <a href="https://prayasabhinav.net">Prayas Abhinav</a>, licensed <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, with its source at <a href="{SOURCE}">github.com/syntax-context/core</a>. No analytics and no counters. Set in Mukta by Ek Type (<a href="/fonts/OFL.txt">SIL Open Font License</a>).</p></footer>
</div>
</div>
</body>
</html>
"""


for s in SYNTAXES:
    types = "".join(
        f"""<section class="type"><h3>{e(t['name'])} <span class="holds">holds {t['holds']}</span>{f' <span class="holds">{t["need"]}</span>' if t.get("need") else ""}</h3>
<p class="aside">{e(t['description'])}{f" Optional: {e(t['helps'])}" if t.get("helps") else ""}</p>
{f"<dl>{''.join(f'<dt>{e(x["name"])}{' <span class="holds">thing</span>' if x.get("thing") else ''}</dt><dd>{e(x["description"])}{f' <span class="shown">shown in <a href="{e(x["shown_by"]["url"])}">{e(x["shown_by"]["cite"])}</a></span>' if x.get("shown_by") else ""}</dd>' for x in t['elements'])}</dl>" if t['elements'] else ""}</section>"""
        for t in s["element_types"])
    inst = "".join(f'<li><a href="{e(i["url"])}">{e(i["name"])}</a>: {e(i["what"])}{"".join(f' (<a href="{e(u)}">{e(label)}</a>)' for label, u in i["links"])}</li>' for i in s["instances"])
    ents = "".join(f'<li><a href="{e(x["url"])}">{e(x["name"])}</a></li>' for x in s["described_entities"])
    n_el = sum(len(t["elements"]) for t in s["element_types"])
    body = f"""<h1>The {e(label(s))} syntax</h1>
<p class="lede">It breaks up {e(s['breaks_up'])}. It has {len(s['element_types'])} element types and {n_el} elements, and {'an' if s['name'][0] in 'aeiou' else 'a'} {e(s['name'])} described in it is one choice of elements from each type.</p>
{f'<p>{e(s["note"])}</p>' if s.get("note") else ""}
{('<h2>Read from</h2><ol>' + ''.join(f'<li>{e(x["author"])}, <a href="{e(x["url"])}"><i>{e(x["title"])}</i></a>, {e(x["site"])}, {("first published " + e(x["published"])) if x.get("published") else ("read " + e(x["read"]))}.</li>' for x in s["sources"].values()) + '</ol>') if s.get("sources") else ""}
<h2>Instances</h2>{f'<ul>{inst}</ul>' if inst else '<p>No tool is built on it yet.</p>'}
<h2>Element types and elements</h2>{types}
<h2>Left out</h2><p>{e(s["left_out"])}</p>
<h2>Described in it</h2>{f'<ul class="entities">{ents}</ul>' if ents else '<p>Nothing is described in it yet.</p>'}
{small_tasks(s.get("small_tasks"))}
<p class="aside">The syntax as data: <a href="/{s['slug']}.json">{s['slug']}.json</a>. It is read from {e(s['read_from'])} each time this site is built, so the two never differ.</p>"""
    out = HERE / "site" / s["slug"]
    out.mkdir(parents=True, exist_ok=True)
    mark = family_mark(s)
    (out / "mark.svg").write_text(mark + "\n")
    field = f'<a href="/{s["slug"]}/">{mark}<span class="word">{e(label(s))}</span></a>'
    (out / "index.html").write_text(page(f"The {label(s)} syntax · SYNTAX", body, "syntaxes", field, og=s["slug"],
                                         description=f"The {label(s)} syntax breaks up {s['breaks_up']}.", path=f"/{s['slug']}/"))
    (HERE / "site" / f"{s['slug']}.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")

rows = "".join(
    f'<li><a href="/{s["slug"]}/">{family_mark(s)}<span class="name">{e(label(s))}</span>'
    f'<span class="what">{len(s["element_types"])} element types · {sum(len(t["elements"]) for t in s["element_types"])} elements · ' +
    (f'instance: {", ".join(e(i["name"]) for i in s["instances"])}' if s["instances"] else f'described in it: {", ".join(e(x["name"]) for x in s["described_entities"])}') + '</span></a></li>'
    for s in SYNTAXES)
index = f"""<h1>Kinds of things, broken into parts</h1>
<p class="aside">SYNTAX: Sorting Your Notions into Types, Alternatives and eXclusions. A syntax writes down the element types of a kind of thing, the elements to choose among under each, and what it leaves out.</p>
<p class="lede">A kind of thing can be broken into the same parts every time. SYNTAX writes those parts down: the element types a kind of thing has, and the elements of each type. Once they are written, each thing of that kind can be described as a choice of elements, compared with others, and made by choosing differently.</p>
<h2>The words</h2>
<dl class="words">
<dt>syntax</dt><dd>how one kind of thing breaks into element types and elements. A syntax is named by the primary name of the kind of thing it breaks up, never by a tool or a brand.</dd>
<dt>element type</dt><dd>one group of parts every thing of that kind has. It holds one element or several.</dd>
<dt>element</dt><dd>one part.</dd>
<dt>entity</dt><dd>one particular thing of that kind, described as its choice of elements.</dd>
<dt>instance</dt><dd>a tool built on a syntax. Each syntax's page names its instances and the things described in it.</dd>
<dt>left out</dt><dd>what a syntax does not describe, or who cannot hold a part of it, said in words. Every syntax states it, so an exclusion is never only an absence from a list.</dd>
<dt>thing</dt><dd>a holder that is not a person, such as a model or code. It holds a part only as a tool a person set up, and has no personhood; its pages mark it as a thing.</dd>
</dl>
<h2>Syntaxes</h2>
<ul class="syntaxes">{rows}</ul>
<p class="aside">Version {VERSION}. What changed and what comes next are in the <a href="{SOURCE}/blob/main/CHANGELOG.md">changelog</a> and the <a href="{SOURCE}/blob/main/ROADMAP.md">roadmap</a>, kept with the <a href="{SOURCE}">source</a>.</p>"""
(HERE / "site" / "index.html").write_text(page("SYNTAX", index, "home"))
listing = f"""<h1>Syntaxes</h1>
<p class="lede">Each syntax breaks one kind of thing into element types and elements, and is named by the primary name of that kind of thing.</p>
<ul class="syntaxes">{rows}</ul>"""
(HERE / "site" / "syntaxes").mkdir(parents=True, exist_ok=True)
(HERE / "site" / "syntaxes" / "index.html").write_text(page("Syntaxes · SYNTAX", listing, "syntaxes", path="/syntaxes/"))
# Notes, written in his editor and brought here by notes-pull.py (his words,
# 13 November 2026: "there is no syntax notes page - why? mount it in editor too"). The text is the editor's Markdown;
# this turns the few marks the editor uses into HTML, and attachments point at the editor's server, where they are kept.
def inline(t):
    t = e(html.unescape(t))   # the text may already carry entities such as &lt;; read them as characters, then escape once
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", lambda m: f'<img src="{media(m.group(2))}" alt="{m.group(1)}">', t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{media(m.group(2))}">{m.group(1)}</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"(?<![*\w])\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
# Where a note's attachments are served from is not in this file: MEDIA= in the git-ignored NOTES_SOURCE.
NOTES_MEDIA = next((l.split("=", 1)[1] for l in ((HERE / "NOTES_SOURCE").read_text().split() if (HERE / "NOTES_SOURCE").exists() else []) if l.startswith("MEDIA=")), "")
def media(url):
    return NOTES_MEDIA.rstrip("/") + url if url.startswith("/media/") and NOTES_MEDIA else url
def markdown(text):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.split("\n")
        if block.lstrip().startswith("<"):   # a block of HTML the note carries, such as a diagram, goes through as it is
            out.append(block)
        elif re.match(r"^#{1,6} ", lines[0]) and len(lines) == 1:
            n = min(len(lines[0].split(" ")[0]) + 1, 4); out.append(f"<h{n}>{inline(lines[0].split(' ', 1)[1])}</h{n}>")
        elif all(re.match(r"^\s*[-•] ", l) for l in lines):
            out.append("<ul>" + "".join(f"<li>{inline(re.sub(r'^\s*[-•] ', '', l))}</li>" for l in lines) + "</ul>")
        elif all(re.match(r"^\s*\d+\. ", l) for l in lines):
            out.append("<ol>" + "".join(f"<li>{inline(re.sub(r'^\s*\d+\. ', '', l))}</li>" for l in lines) + "</ol>")
        elif all(l.startswith(">") for l in lines):
            out.append("<blockquote><p>" + "<br>".join(inline(l.lstrip("> ")) for l in lines) + "</p></blockquote>")
        else:   # as the editor shows it: a line break stays a line break, and a blank line between blocks is a gap (style.css, .note)
            out.append("<p>" + "<br>".join(inline(l) for l in lines if l.strip()) + "</p>")
    return "\n".join(out)
NOTES = sorted((json.loads(f.read_text()) for f in (HERE / "site-notes").glob("*.json")), key=lambda n: (n.get("date") or "", n["title"]), reverse=True) if (HERE / "site-notes").is_dir() else []
shutil.rmtree(HERE / "site" / "notes", ignore_errors=True)
(HERE / "site" / "notes").mkdir(parents=True)
when = lambda d: f"{int(d[8:10])} {['January','February','March','April','May','June','July','August','September','October','November','December'][int(d[5:7]) - 1]} {d[:4]}" if d else ""
for n in NOTES:
    slug = n["url"].rstrip("/").split("/")[-1]
    (HERE / "site" / "notes" / slug).mkdir()
    (HERE / "site" / "notes" / slug / "index.html").write_text(page(f'{n["title"]} · Notes · SYNTAX', f'<h1>{e(n["title"])}</h1>\n<p class="aside">{when(n.get("date"))}</p>\n<div class="note">{markdown(n.get("text") or "")}</div>\n<p class="aside"><a href="/notes/">All notes</a></p>', "notes", path=f"/notes/{slug}/", description=n["title"]))
listing = "".join(f'<li><a href="/notes/{n["url"].rstrip("/").split("/")[-1]}/"><span class="name">{e(n["title"])}</span><span class="what">{when(n.get("date"))}</span></a></li>' for n in NOTES)
(HERE / "site" / "notes" / "index.html").write_text(page("Notes · SYNTAX", f'<h1>Notes</h1>\n<p class="lede">Notes on syntaxes and the tools built on them.</p>\n' + (f'<ul class="syntaxes notes">{listing}</ul>' if NOTES else '<p>No notes yet.</p>'), "notes", path="/notes/", description="Notes on SYNTAX, its syntaxes and the tools built on them."))
(HERE / "site" / "favicon.svg").write_text(MARK)
shutil.copytree(HERE / "fonts", HERE / "site" / "fonts", dirs_exist_ok=True)
# The link-preview images are drawn by og.py and kept in og/; a syntax without one is refused, so a new syntax
# cannot go out with another's picture. og.py imports this file, so the check is skipped while it draws.
if __name__ == "__main__":
    missing = [s["slug"] for s in SYNTAXES if not (HERE / "og" / f"{s['slug']}.png").exists()] + \
              ([] if (HERE / "og" / "home.png").exists() else ["home"])
    if missing:
        sys.exit(f"no preview image for {', '.join(missing)}: run python3 og.py")
    shutil.copytree(HERE / "og", HERE / "site" / "og", dirs_exist_ok=True)


def badge(label, value, fill):
    """A badge in SYNTAX's colours, drawn here so the version and the count can never fall behind."""
    lw, vw = round(len(label) * 7 + 12), round(len(value) * 7 + 12)
    ink = "#0a1428" if fill == "#e8a53a" else "#f8f4ec"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{lw + vw}" height="20" role="img" aria-label="{e(label)}: {e(value)}">'
            f'<title>{e(label)}: {e(value)}</title>'
            f'<rect width="{lw + vw}" height="20" rx="3" fill="{fill}"/><rect width="{lw}" height="20" rx="3" fill="#0a1428"/>'
            f'<rect x="{lw - 3}" width="3" height="20" fill="#0a1428"/>'
            f'<g font-family="Verdana,DejaVu Sans,sans-serif" font-size="11" text-anchor="middle">'
            f'<text x="{lw / 2}" y="14" fill="#f8f4ec">{e(label)}</text><text x="{lw + vw / 2}" y="14" fill="{ink}">{e(value)}</text></g></svg>\n')


BADGES = {
    "version": ("version", VERSION, "#1848c0"),
    "syntaxes": ("syntaxes", str(len(SYNTAXES)), "#1848c0"),
    "licence": ("licence", "CC BY 4.0", "#1848c0"),
    "site": ("site", "syntax.prayasabhinav.net", "#1848c0"),
    "names": ("names", "primary only", "#3a6ae0"),
    "left-out": ("left out", "always stated", "#3a6ae0"),
    "ai": ("AI", "a thing, never a person", "#3a6ae0"),
    "build": ("build", "Python, nothing to install", "#3a6ae0"),
    "analytics": ("analytics", "none, by choice", "#e8a53a"),
}
(HERE / "badges").mkdir(exist_ok=True)
for slug, args in BADGES.items():
    (HERE / "badges" / f"{slug}.svg").write_text(badge(*args))

# The README's table of syntaxes is written from the same list the site is, between two markers.
table = "\n".join(
    f'| <img src="site/{s["slug"]}/mark.svg" height="40" alt="the {e(s["name"])} mark"> | [**{s["name"]}**]({SITE}/{s["slug"]}/) | '
    f'{len(s["element_types"])} | {sum(len(t["elements"]) for t in s["element_types"])} | {s["read_from"]} | '
    f'{"; ".join(i["name"] for i in s["instances"])} | [`{s["slug"]}.json`]({SITE}/{s["slug"]}.json) |'
    for s in SYNTAXES)
readme = HERE / "README.md"
r = readme.read_text()
a, b = r.index("<!-- syntaxes:start -->"), r.index("<!-- syntaxes:end -->")
readme.write_text(r[:a] + "<!-- syntaxes:start -->\n| Mark | Syntax | Element types | Elements | Read from | Instances | As data |\n|---|---|---|---|---|---|---|\n"
                  + table + "\n" + r[b:])

print(f"built SYNTAX {VERSION}: {len(SYNTAXES)} syntax(es)")

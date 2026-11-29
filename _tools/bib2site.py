"""Regenerate Academic Pages _publications/*.md from the curated publications.bib.

Usage: python3 -I bib2site.py <publications.bib> <site_dir> [--write]
Without --write it only reports the matching plan.
"""
import difflib, os, re, sys, unicodedata

bibpath, site = sys.argv[1], sys.argv[2]
WRITE = "--write" in sys.argv
pubdir = os.path.join(site, "_publications")

# ---------------------------------------------------------------- parse curated bib
text = open(bibpath, encoding="utf-8").read()
entries = []
for m in re.finditer(r"@(\w+)\{([^,]+),\n(.*?)\n\}", text, re.S):
    etype, key, body = m.group(1).lower(), m.group(2), m.group(3)
    f = {}
    for fm in re.finditer(r"^\s*([\w+]+)\s*=\s*\{(.*)\},?\s*$", body, re.M):
        f[fm.group(1).lower()] = fm.group(2)
    f["_type"], f["_key"], f["_raw"] = etype, key, m.group(0)
    entries.append(f)


def tex2txt(s):
    s = s.replace(r"$\Gamma$", "Γ").replace(r"\{", "{").replace(r"\}", "}").replace(r"\&", "&")
    s = s.replace("$k$", "k").replace("~", " ")
    s = re.sub(r"\\href\{([^}]*)\}\{([^}]*)\}", r"\2", s)
    s = re.sub(r"[{}$]", "", s)
    return s.strip()


def names(field, others=False):
    out = []
    for a in field.split(" and "):
        a = a.strip()
        if a == "others":
            continue
        if "," in a:
            last, first = [x.strip() for x in a.split(",", 1)]
        else:
            p = a.split(); last, first = p[-1], " ".join(p[:-1])
        ini = " ".join((w[0] + ".") if not w.endswith(".") else w for w in re.split(r"[\s]+", first) if w)
        ini = re.sub(r"(\w)\.-(\w)", r"\1.-\2", ini)
        out.append(f"{ini} {last}".strip())
    return out


def authors_str(f):
    if "author" not in f:
        return ""
    a = names(f["author"])
    if "others" in f["author"]:
        return ", ".join(a) + ", et al."
    return ", ".join(a)


def venue(f):
    t = f["_type"]
    pages = f.get("pages", "").replace("--", "–")
    if t == "article":
        v = tex2txt(f.get("journaltitle", ""))
        if f.get("volume"):
            v += f" {f['volume']}"
            if f.get("number"):
                v += f"({f['number']})"
        if pages:
            v += f": {pages}"
        if f.get("pubstate") == "inpress":
            v += ", in press"
        return v
    if t in ("inproceedings", "incollection"):
        v = tex2txt(f.get("booktitle", ""))
        if f.get("editor"):
            v += ", ed. by " + ", ".join(names(f["editor"]))
        if f.get("series"):
            v += f", {f['series']}" + (f" {f['volume']}" if f.get("volume") else "")
        if f.get("chapter"):
            v += f", Chapter {f['chapter']}"
        if f.get("publisher"):
            v += f", {f['publisher']}"
        if pages:
            v += f", pp. {pages}"
        return v
    if t == "book":
        v = f.get("publisher", "")
        if f.get("series"):
            v = f"{f['series']} {f.get('volume', '')}".strip() + (f", {v}" if v else "")
        if f.get("pubstate") == "forthcoming":
            v += ", forthcoming (April 2027)"
        return v
    if t == "thesis":
        return "PhD thesis, Faculty of Computer Science, Vienna University of Technology"
    return ""


TYPE = {"journal": "journal", "conference": "refereedconf", "chapter": "bookchapter", "edited": "editedbook",
        "editorial": "editorial", "book": "book", "thesis": "phdthesis", "submitted": None}


def kind(f):
    return TYPE[f.get("keywords", "journal").split(",")[0]]


def norm(s):
    s = unicodedata.normalize("NFKD", tex2txt(s).lower())
    return re.sub(r"[^a-z0-9]", "", s)


def slugify(s, n=8):
    s = unicodedata.normalize("NFKD", tex2txt(s)).encode("ascii", "ignore").decode().lower()
    w = re.findall(r"[a-z0-9]+", s)
    return "-".join(w[:n])

# ---------------------------------------------------------------- read old site files
old = []
for fn in sorted(os.listdir(pubdir)):
    if not fn.endswith(".md"):
        continue
    raw = open(os.path.join(pubdir, fn), encoding="utf-8").read()
    fm = re.match(r"---\n(.*?)\n---\n?(.*)", raw, re.S)
    head, body = (fm.group(1), fm.group(2)) if fm else ("", raw)
    def g(k):
        mm = re.search(rf"^{k}:\s*\"?(.*?)\"?\s*$", head, re.M)
        return mm.group(1).strip() if mm else ""
    links = re.findall(r"\[([^\]]*)\]\s*\((https?://[^)\s]+)\)", body)
    pu = g("paperurl")
    old.append(dict(fn=fn, title=g("title"), type=g("type"), date=g("date"), permalink=g("permalink"),
                    paperurl=pu, links=links, body=body))

# ---------------------------------------------------------------- match
plan, used = [], set()
for f in entries:
    k = kind(f)
    if k is None:
        continue
    yr = int(f.get("year", "0"))
    best, score = None, 0.0
    for o in old:
        if o["fn"] in used:
            continue
        oy = int((o["date"] or "0")[:4] or 0)
        if abs(oy - yr) > 2:
            continue
        compat = (o["type"] == k) or (o["type"] == "reportorsubmittedpaper") or (k in ("editorial",) and o["type"] in ("journal", "editorial")) \
            or (k == "book" and o["type"] in ("book", "reportorsubmittedpaper"))
        r = difflib.SequenceMatcher(None, norm(f["title"]), norm(o["title"])).ratio()
        if not compat:
            r -= 0.25
        if r > score:
            best, score = o, r
    if norm(f["title"]) == norm("Undirected arc routing problems"):
        best = next((o for o in old if o["fn"] == "2024-01-10-ArcRoutingChapter.md"), best); score = 1.0
    if best and score >= 0.80:
        used.add(best["fn"])
    else:
        best = None
    plan.append((f, best, score))

unmatched_old = [o for o in old if o["fn"] not in used]

# ---------------------------------------------------------------- report
print(f"bib entries used: {len(plan)}  matched to old files: {sum(1 for p in plan if p[1])}  new: {sum(1 for p in plan if not p[1])}")
print("\n== NEW (no old file):")
for f, o, s in plan:
    if not o:
        print(f"  {f.get('year')} [{kind(f)}] {tex2txt(f['title'])[:90]}")
print("\n== WEAK matches (0.80-0.92):")
for f, o, s in plan:
    if o and s < 0.92:
        print(f"  {s:.2f}  {tex2txt(f['title'])[:60]}  <=>  {o['title'][:60]}")
print("\n== OLD files with no counterpart (would be deleted):")
for o in unmatched_old:
    print(f"  {o['fn']}  [{o['type']}]  {o['title'][:80]}")

if not WRITE:
    sys.exit(0)

# ---------------------------------------------------------------- write
def yq(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


ACC = {"á":"{\\'a}","é":"{\\'e}","í":"{\\'i}","ó":"{\\'o}","ú":"{\\'u}","ć":"{\\'c}","Á":"{\\'A}","É":"{\\'E}",
       "ä":"{\\\"a}","ö":"{\\\"o}","ü":"{\\\"u}","Ö":"{\\\"O}","ñ":"{\\~n}","ç":"{\\c{c}}","š":"{\\v{s}}","č":"{\\v{c}}",
       "ş":"{\\c{s}}","ı":"{\\i}","ł":"{\\l}","ğ":"{\\u{g}}","–":"--"}


def clean_bibtex(f):
    """Standard BibTeX of the published version (no internal fields, LaTeX accents)."""
    t = {"article": "article", "inproceedings": "inproceedings", "incollection": "incollection",
         "book": "book", "thesis": "phdthesis"}[f["_type"]]
    order = ["author", "editor", "title", "journaltitle", "booktitle", "series", "volume", "number", "chapter",
             "pages", "publisher", "school", "year", "isbn", "doi", "note"]
    out = [f"@{t}{{{f['_key']},"]
    for k in order:
        v = f.get(k)
        if k == "school" and t == "phdthesis":
            v = "Vienna University of Technology"
        if not v:
            continue
        if k == "note":
            if f["_type"] == "book" and f.get("pubstate") == "forthcoming":
                v = "Forthcoming"
            elif "80 co-authors" in v:
                v = "Joint article with 80 co-authors"
            elif t == "phdthesis":
                continue
            else:
                continue
        name = "journal" if k == "journaltitle" else k
        for a, b in ACC.items():
            v = v.replace(a, b)
        v = v.replace("Ljubi{\\'c}", "Ljubi\\'c")
        out.append(f"  {name:<9} = {{{v}}},")
    out[-1] = out[-1].rstrip(",")
    out.append("}")
    return "\n".join(out)


for o in old:
    os.remove(os.path.join(pubdir, o["fn"]))

# order inside a year follows the bib order (newest first) -> descending dates
counter = {}
for f, o, s in plan:
    yr = int(f["year"])
    counter[yr] = counter.get(yr, 0) + 1
    day = 365 - counter[yr]
    import datetime
    date = (datetime.date(yr, 1, 1) + datetime.timedelta(days=day - 1)).isoformat()
    if o:
        fn = o["fn"]
        permalink = o["permalink"] or "/publication/" + fn[:-3]
    else:
        fn = f"{yr}-{slugify(f['title'])}.md"
        permalink = "/publication/" + fn[:-3]
    doi = f.get("doi", "")
    links = []
    if doi:
        links.append(("View paper (DOI)", "https://doi.org/" + doi))
    for label, url in (o["links"] if o else []):
        if "doi.org" in url and doi:
            continue
        if url not in [u for _, u in links]:
            lab = "Preprint" if re.search(r"arxiv|optimization-online|hal\.|ssrn", url) else (label.strip() or "Link")
            links.append((lab, url))
    m = re.search(r"\\href\{([^}]*)\}", f.get("note", ""))
    if m and m.group(1) not in [u for _, u in links]:
        links.append(("Pre-publication version", m.group(1)))
    paperurl = next((u for l, u in links if l in ("Preprint", "Pre-publication version")), "")
    front = ["---",
             f"title: {yq(tex2txt(f['title']))}",
             "collection: publications",
             f"type: {kind(f)}",
             f"author: {yq(authors_str(f) or ', '.join(names(f.get('editor', ''))) + ' (eds.)')}",
             f"permalink: {permalink}",
             f"date: {date}",
             f"venue: {yq(venue(f))}"]
    if paperurl:
        front.append(f"paperurl: {yq(paperurl)}")
    if doi:
        front.append(f"doi: {yq(doi)}")
    front.append("---")
    body = []
    if "others" in f.get("author", ""):
        body.append("Joint article with 80 co-authors, including I. Ljubić.\n")
    for l, u in links:
        body.append(f"[{l}]({u})\n")
    bib = clean_bibtex(f)
    os.makedirs(os.path.join(site, "files", "bibtex"), exist_ok=True)
    with open(os.path.join(site, "files", "bibtex", f["_key"] + ".bib"), "w", encoding="utf-8") as bh:
        bh.write(bib + "\n")
    body.append(f"[BibTeX](/files/bibtex/{f['_key']}.bib)\n")
    body.append("### BibTeX\n\n{% raw %}\n```\n" + bib + "\n```\n{% endraw %}\n")
    with open(os.path.join(pubdir, fn), "w", encoding="utf-8") as fh:
        fh.write("\n".join(front) + "\n\n" + "\n".join(body))
print(f"\nwrote {len(plan)} files, removed {len(old)} old files")

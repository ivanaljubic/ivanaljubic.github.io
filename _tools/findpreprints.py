"""Find arXiv / Optimization Online preprints for publications that have none yet.

Usage: python3 -I findpreprints.py <site_dir> <out.json>
Only titles are sent; a hit is accepted if the title is >= 0.90 similar and the
preprint's author list contains "Ljubi" (checked on the returned record/page).
"""
import difflib, html, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

site, outp = sys.argv[1], sys.argv[2]
UA = {"User-Agent": "Mozilla/5.0 (compatible; preprint-lookup)"}


import subprocess
def get(url, timeout=40):
    r = subprocess.run(["curl", "-sL", "--compressed", "--max-time", str(timeout), "-A", UA["User-Agent"], url],
                       capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"curl exit {r.returncode}")
    return r.stdout.decode("utf-8", "replace")


def norm(s):
    s = unicodedata.normalize("NFKD", html.unescape(s).lower())
    return re.sub(r"[^a-z0-9]", "", s)


def sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


todo = []
for fn in sorted(os.listdir(os.path.join(site, "_publications"))):
    s = open(os.path.join(site, "_publications", fn), encoding="utf-8").read()
    if re.search(r"\[(Preprint|Pre-publication version)\]", s):
        continue
    t = re.search(r'^title: "(.*)"$', s, re.M).group(1).replace('\\"', '"')
    typ = re.search(r"^type: (\S+)", s, re.M).group(1)
    if typ in ("editedbook", "phdthesis"):
        continue
    todo.append((fn, t))

results = {}
for i, (fn, title) in enumerate(todo, 1):
    hit = None
    # --- Optimization Online (WordPress search)
    try:
        q = urllib.parse.quote(title[:120])
        data = json.loads(get(f"https://optimization-online.org/wp-json/wp/v2/posts?search={q}&per_page=5&_fields=link,title"))
        for d in data:
            r = sim(title, d["title"]["rendered"])
            if r >= 0.90:
                page = get(d["link"])
                if "Ljubi" in page:
                    hit = ("Optimization Online", d["link"], round(r, 2))
                    break
    except Exception as e:
        print(f"  OO error {fn}: {e}", file=sys.stderr)
    # --- arXiv (title words AND-ed)
    if not hit:
        try:
            words = [w for w in re.findall(r"[A-Za-z0-9]+", title) if len(w) > 3][:8]
            q = "+AND+".join("ti:" + urllib.parse.quote(w) for w in words)
            t = get(f"https://export.arxiv.org/api/query?search_query={q}&max_results=5")
            for e in re.findall(r"<entry>(.*?)</entry>", t, re.S):
                et = re.sub(r"\s+", " ", re.search(r"<title>(.*?)</title>", e, re.S).group(1))
                names = " ".join(re.findall(r"<name>(.*?)</name>", e))
                r = sim(title, et)
                if r >= 0.90 and "Ljubi" in names:
                    aid = re.search(r"<id>http://arxiv.org/abs/([^<v]+)", e).group(1)
                    hit = ("arXiv", f"https://arxiv.org/abs/{aid}", round(r, 2))
                    break
        except Exception as e:
            print(f"  arXiv error {fn}: {e}", file=sys.stderr)
        time.sleep(3.2)
    results[fn] = {"title": title, "hit": hit}
    print(f"[{i}/{len(todo)}] {'+' if hit else '-'} {title[:70]}" + (f"  ->  {hit[0]} {hit[1]} ({hit[2]})" if hit else ""))
    sys.stdout.flush()

json.dump(results, open(outp, "w"), indent=1, ensure_ascii=False)
print("found:", sum(1 for v in results.values() if v["hit"]), "of", len(results))

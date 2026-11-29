"""Add talks from the CV (2016-2026) to _talks/ and fix dates/types of existing files.
Usage: python3 -I talks2site.py <site_dir>
"""
import os, re, sys, unicodedata

site = sys.argv[1]
T = os.path.join(site, "_talks")

# (date, type, title, venue, location, link, extra-markdown)
NEW = [
    # ---- plenary / keynote
    ("2026-09-23", "plenarykeynote", "Modeling Fairness Through the Lenses of Ordered and Bilevel Optimization",
     "KOI 2026, International Conference on Operational Research (Keynote)", "Croatia", "https://hdoi.hr/invited-speakers/", ""),
    ("2026-09-18", "plenarykeynote", "A Bilevel Approach for Compensation and Routing Decisions in Last-Mile Delivery",
     "ÖGOR Annual Meeting 2026, Austrian Society of Operations Research (Plenary)", "BOKU University, Vienna, Austria",
     "https://oegor.wordpress.com/wp-content/uploads/2026/07/oegor-annual-meeting-2026.pdf", ""),
    ("2026-09-04", "plenarykeynote", "Modeling Fairness Through the Lenses of Ordered and Bilevel Optimization",
     "OR 2026, International Conference on Operations Research (Plenary)", "Passau, Germany",
     "https://or2026.de/plenaries-and-semi-plenaries/",
     "An [interview](https://or2026.de/interview-with-plenary-speaker-ivana-ljubic/) with the conference organizers about this talk."),
    ("2026-02-24", "plenarykeynote", "Modeling Fairness in Facility Location and Routing",
     "ROADEF 2026 (Plenary)", "Tours, France", "https://roadef2026.sciencesconf.org/resource/page/id/12", ""),
    ("2025-05-14", "plenarykeynote", "Fairness Models in Facility Location and Routing",
     "Optimization Days (JOPT 2025) (Plenary)", "Montréal, Canada",
     "https://web.archive.org/web/20250713144820/https://symposia.cirrelt.ca/JOPT2025/en/home", ""),
    ("2024-09-23", "plenarykeynote", "Benders Decomposition and Some Applications in Networks",
     "MATHIAS Days 2024, TotalEnergies (Keynote)", "Marne-la-Vallée, France", "", ""),
    ("2024-03-11", "plenarykeynote", "Benders Adaptive-Cuts for Network Design and Facility Location Problems under Uncertainty",
     "INOC 2024, International Network Optimization Conference (Plenary)", "University College Dublin, Ireland",
     "https://inoc2024.sciencesconf.org/", ""),
    ("2023-09-25", "plenarykeynote", "Bilevel Optimization under Uncertainty",
     "KLAIM 2023, Kaiserslautern Applied and Industrial Mathematics Days (Plenary)", "Fraunhofer ITWM, Kaiserslautern, Germany",
     "https://www.itwm.fraunhofer.de/en/fairs_events/2023/2023_09_25_KLAIM2023.html", ""),
    ("2023-08-08", "plenarykeynote", "Bilevel Optimization under Uncertainty",
     "International Conference on Bilevel Optimization (Plenary)", "Southampton, UK", "", ""),
    ("2023-07-24", "plenarykeynote", "Bilevel Optimization under Uncertainty: Challenges and Opportunities",
     "Optimization 2023 (Plenary)", "Aveiro, Portugal", "https://optimization2023.web.ua.pt/", ""),
    ("2023-05-29", "plenarykeynote", "Bilevel Optimization under Uncertainty: Challenges and Opportunities",
     "CPAIOR 2023 (Plenary)", "Nice, France", "https://sites.google.com/view/cpaior2023", ""),
    ("2022-02-03", "plenarykeynote", "A Tailored Benders Decomposition Approach for Last-Mile Delivery with Autonomous Robots",
     "ICORES 2022, International Conference on Operations Research and Enterprise Systems (Keynote)", "online",
     "https://icores.scitevents.org/KeynoteSpeakers.aspx?y=2022", ""),
    # ---- tutorials
    ("2026-01-19", "tutorial", "Network Resilience and Vulnerability: Protecting the Critical Infrastructure",
     "12th Winter School on Network Optimization (NetOpt 2026)", "Estoril, Portugal",
     "https://netopt2026.campus.ciencias.ulisboa.pt/node/1", ""),
    ("2025-05-05", "tutorial", "Complex Networks: Analysis and Modelling Their Dynamics (lecture series as workshop fellow)",
     "Student workshop, Internationale Akademie Traunkirchen", "Traunkirchen, Austria",
     "https://www.akademietraunkirchen.com/event/complex-networks-analysis-and-modelling-their-dynamics/", ""),
    ("2024-02-05", "tutorial", "Interdiction and Blocking Problems",
     "Winter School on Network Optimization (NetOpt 2024)", "Estoril, Portugal", "https://netopt2024.campus.ciencias.ulisboa.pt/", ""),
    ("2023-01-15", "tutorial", "Branch-and-Benders-Cut Implementations Using Modern MIP Solvers",
     "Winter School on Optimization and Operations Research (EPFL)", "Zinal, Switzerland",
     "https://transp-or.epfl.ch/zinal/previousCourses.php", ""),
    ("2018-01-15", "tutorial", "Recent Developments on Exact Solvers for the (Prize-Collecting) Steiner Tree Problem",
     "Winter School on Network Optimization (NetOpt 2018)", "Estoril, Portugal",
     "https://web.archive.org/web/20171216184240/http://netopt2018.campus.ciencias.ulisboa.pt/", ""),
    ("2016-01-11", "tutorial", "Solving (Uniform) Steiner Trees and Related Problems to Optimality",
     "Winter School on Network Optimization (NetOpt 2016)", "Estoril, Portugal",
     "https://arquivo.pt/wayback/20151207232937/https://fc.ul.pt/pt/netopt2016", ""),
    # ---- invited lectures & seminars
    ("2026-06-18", "othertalk", "Recent Advances in Solving Convex Integer Nonlinear Bilevel Optimization Problems",
     "46e Journée Francilienne de Recherche Opérationnelle (JFRO)", "Université Paris Dauphine, France",
     "https://roadef.org/jfro/seminarday.php?id=53", ""),
    ("2026-06-01", "othertalk", "Modeling Fairness in Facility Location and Routing",
     "Operations Management Seminar, Durham University Business School", "Durham, UK", "", ""),
    ("2025-12-09", "othertalk", "Modeling Fairness in Facility Location and Routing",
     "MIP South America 2025 (invited talk)", "Universidad Adolfo Ibáñez, Viña del Mar, Chile",
     "https://www.mixedinteger.org/MIPSouthAmerica/2025/", ""),
    ("2025-10-01", "othertalk", "Modeling Fairness in Facility Location and Routing",
     "Inaugural Lecture (Conferencia Inaugural) of the Doctoral Programme in Mathematics 2025/26", "University of Seville, Spain", "", ""),
    ("2025-01-09", "othertalk", "Computational Approaches to (Mixed) Integer Bilevel Optimization",
     "Combinatorial Optimization Workshop (invited focus talk)", "Aussois, France", "https://cow25.sciencesconf.org/", ""),
    ("2024-11-22", "othertalk", "Introduction to Computational Bilevel Optimization with an Application to Pricing in Last-Mile Delivery",
     "Gerhard Woeginger Research Colloquium", "RWTH Aachen, Germany", "https://algoopt.rwth-aachen.de/#colloquium", ""),
    ("2024-11-20", "othertalk", "Introduction to Computational Bilevel Optimization with an Application to Pricing in Last-Mile Delivery",
     "Workshop on Ordered Structures in Games and Decision (OSGaD)", "Centre d'Économie de la Sorbonne, Paris, France",
     "https://sites.google.com/view/osgad", ""),
    ("2024-10-10", "othertalk", "Benders Decomposition for the Discrete Ordered Median Problem",
     "13èmes journées thématiques du GT « Optimisation dans les réseaux »", "LIP6, Paris, France",
     "https://web.archive.org/web/20241006190542/http://gdrro.lip6.fr/?q=node/338", ""),
    ("2024-05-31", "othertalk", "Benders Adaptive-Cuts for Two-Stage Stochastic Optimization",
     "Benders Day", "Eindhoven University of Technology, Netherlands", "https://chojny.win.tue.nl/bendersday/bendersday.html", ""),
    ("2024-02-13", "othertalk", "Bilevel Optimization under Uncertainty: Challenges and Opportunities",
     "Seminar, INSEAD", "Fontainebleau, France", "", ""),
    ("2023-12-18", "othertalk", "Mathematical Programming Formulations for the Collapsed k-Core Problem",
     "Winter Meeting in Lisbon, CMAFcIO", "University of Lisbon, Portugal", "", ""),
    ("2023-11-13", "othertalk", "Reinforcement Learning Approaches for the Orienteering Problem with Stochastic and Dynamic Release Dates",
     "Models and solution methods for Combinatorial Optimization: Application to Smart Shipping (invited lecture)",
     "University of Cádiz, Spain", "", ""),
    ("2023-10-26", "othertalk", "Bilevel Optimization under Uncertainty: Challenges and Opportunities",
     "Seminar, HEC Paris", "Paris, France", "", ""),
    ("2023-10-11", "othertalk", "Benders Adaptive-Cuts Method for Two-Stage Stochastic Programs",
     "IMUS Seminar", "University of Seville, Spain", "", ""),
    ("2023-06-05", "othertalk", "Benders Adaptive-Cuts Method for Two-Stage Stochastic Programs",
     "Third EUROYoung Workshop (invited lecture)", "ESSEC, Cergy, France", "https://euroyoung.eu/_pages/workshop23/", ""),
    ("2023-05-11", "othertalk", "Bilevel Optimization Models for the Min-Max Connected Component Problem and its Variants",
     "Seminar of the Department of Mathematics", "University of Salerno, Italy", "", ""),
    ("2023-03-15", "othertalk", "Bilevel Optimization under Uncertainty",
     "Second Vienna Workshop on Computational Optimization (invited lecture)", "University of Vienna, Austria",
     "https://ps-mathematik.univie.ac.at/e/index.php?event=VWCO23", ""),
    ("2023-03-06", "othertalk", "Submodular Maximization of Concave Utility Functions Composed with a Set-Union Operator",
     "Machine Learning NeEDS Mathematical Optimization (invited lecture)", "online", "https://congreso.us.es/mlneedsmo/",
     "A recording of the talk is available on [YouTube](https://www.youtube.com/watch?v=aktfh9r7S0k)."),
    ("2022-11-22", "othertalk", "A Tailored Benders Decomposition Approach for Last-Mile Delivery with Autonomous Robots",
     "Seminar on Computer Science and Applied Mathematics, Mathematical Institute of the Serbian Academy of Sciences and Arts",
     "Belgrade, Serbia (online)", "http://www.mi.sanu.ac.rs/novi_sajt/seminars/programs/seminar2.nov2022.php#link4", ""),
    ("2022-11-09", "othertalk", "Bilevel Optimization Models for the Min-Max Connected Component Problem and its Variants",
     "VIII Jornadas Doctorales del Programa de Doctorado en Matemáticas", "University of Cádiz, Spain", "", ""),
    ("2022-10-21", "othertalk", "Last-Mile Delivery with Autonomous Robots",
     "Invited lecture", "University of Brescia, Italy", "", ""),
    ("2022-10-11", "othertalk", "Exact Methods for Discrete Γ-Robust Min-Max Problems",
     "IMUS Seminar", "University of Seville, Spain", "", ""),
    ("2022-09-27", "othertalk", "Casting Light on the Hidden Bilevel Combinatorial Structure of the Capacitated Vertex Separator Problem",
     "OPTIMA Seminars", "online", "https://optima.org.au/",
     "A recording of the talk is available on [YouTube](https://www.youtube.com/watch?v=FkQcxlCpMmM)."),
    ("2022-06-24", "othertalk", "Comparison of Formulations for the Inventory Routing Problem",
     "Combinatorial Optimization Workshop, CMAFcIO", "University of Lisbon, Portugal (online)", "", ""),
    ("2022-06-13", "othertalk", "Untere Schranken für Ramsey-Zahlen auf zirkulanten Graphen: Ein Bilevel-Optimierungsansatz",
     "Women in Optimization 2022", "TU Berlin, Germany",
     "https://www.mathematik.hu-berlin.de/de/termine-und-veranstaltungen-portlet-ordner/konferenzen-kolloquia-workshops-und-seminare/workshop-in-der-reihe-women-in-optimization", ""),
    ("2021-12-10", "othertalk", "Lower Bounds for Ramsey Numbers on Circulant Graphs: A Bilevel Optimization Approach",
     "Discrete Optimization Talks", "online", "https://talks.discreteopt.com/",
     "A recording of the talk is available on [YouTube](https://www.youtube.com/watch?v=ybVCkWYWEGQ)."),
    # ---- conference presentations
    ("2026-07-13", "intlpresentation", "Fairness in Routing through the Lenses of Bilevel Optimisation",
     "IFORS 2026, 24th Conference of the International Federation of Operational Research Societies", "Vienna, Austria",
     "https://ifors2026.at/", ""),
    ("2026-06-02", "intlpresentation", "Fair Vehicle Routing via Bilevel Optimization",
     "SIAM Conference on Optimization (OP26)", "Edinburgh, UK", "https://www.siam.org/conferences-events/siam-conferences/op26/", ""),
    ("2025-06-29", "intlpresentation", "Obtaining k-Degree Anonymous Networks via Mathematical Programming",
     "GO XII, 12th International Colloquium on Graphs and Optimization", "Leukerbad, Switzerland",
     "https://campus.hesge.ch/schindld/GO12/", ""),
    ("2025-06-22", "intlpresentation", "Bilevel Optimization with Sustainability Perspective: A Survey on Applications",
     "EURO 2025, 34th European Conference on Operational Research", "Leeds, UK", "https://euro2025leeds.uk/", ""),
    ("2025-03-14", "intlpresentation", "Bilevel Problems with Γ-Robust Followers: Exact and Heuristic Approaches",
     "INFORMS Computing Society Conference (ICS 2025)", "Toronto, Canada", "https://sites.google.com/view/ics-2025", ""),
    ("2025-02-26", "intlpresentation", "Fairness Models for Facility Location",
     "ROADEF 2025", "École nationale des ponts et chaussées, Champs-sur-Marne, France",
     "https://www.lvmt.fr/congres-roadef-a-lecole-nationale-des-ponts-et-chaussees-du-26-au-28-02-2025/", ""),
    ("2024-09-08", "intlpresentation", "Benders Decomposition for the Discrete Ordered Median Problem",
     "ODS 2024, International Conference on Optimization and Decision Science", "Badesi, Italy", "http://www.airoconference.it/ods2024/", ""),
    ("2023-09-04", "intlpresentation", "Benders Adaptive-Cuts Method for Two-Stage Stochastic Programs",
     "ODS 2023, International Conference on Optimization and Decision Science", "Ischia, Italy", "http://www.airoconference.it/ods2023/", ""),
    ("2023-06-28", "intlpresentation", "Submodular Maximization of Concave Utility Functions Composed with a Set-Union Operator with Applications to Maximal Covering Location Problems",
     "Journées Polyèdres et Optimisation Combinatoire (JPOC13)", "Clermont-Ferrand, France", "https://jpoc13.sciencesconf.org/", ""),
    ("2023-01-09", "intlpresentation", "Bilevel Optimization under Uncertainty",
     "Combinatorial Optimization Workshop", "Aussois, France", "https://www.iasi.cnr.it/aussois/web/home/program/year/2023", ""),
    ("2022-10-30", "intlpresentation", "SOCP-Based Disjunctive Cuts for a Class of Integer Nonlinear Bilevel Programs",
     "Dagstuhl Seminar 22441 \"Optimization at the Second Level\"", "Schloss Dagstuhl, Germany",
     "https://www.dagstuhl.de/seminars/seminar-calendar/seminar-details/22441",
     "The [schedule of the seminar](https://www.dagstuhl.de/22441/schedule.pdf) is available online."),
]

CATEGORY = {"plenarykeynote": "Plenary/Keynote Talk", "tutorial": "Invited Tutorial",
            "othertalk": "Invited Talk", "intlpresentation": "Conference Presentation"}


def slug(s, n=9):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "-".join(re.findall(r"[a-z0-9]+", s)[:n])


def yq(s):
    return '"' + s.replace('"', '\\"') + '"'


existing = {}
for fn in os.listdir(T):
    s = open(os.path.join(T, fn), encoding="utf-8").read()
    t = re.search(r'^title:\s*"?(.*?)"?\s*$', s, re.M)
    existing[fn] = slug(t.group(1) if t else "", 30)

added = 0
for date, typ, title, venue, loc, link, extra in NEW:
    fn = f"{date}-{slug(title)}.md"
    # skip if a file for the same date already carries the same title
    if any(f.startswith(date) and existing[f] == slug(title, 30) for f in existing):
        continue
    front = ["---", f"title: {yq(title)}", "collection: talks", f'category: "{CATEGORY[typ]}"', f'type: "{typ}"',
             f"permalink: /talks/{fn[:-3]}", f"venue: {yq(venue)}", f"date: {date}", f"location: {yq(loc)}", "---", ""]
    body = []
    if link:
        body.append(f"This talk was given at [{venue}]({link}), {loc}.\n")
    else:
        body.append(f"This talk was given at {venue}, {loc}.\n")
    if extra:
        body.append(extra + "\n")
    with open(os.path.join(T, fn), "w", encoding="utf-8") as fh:
        fh.write("\n".join(front) + "\n".join(body))
    added += 1

# ---- fixes to existing files: dates, types
FIX = {
    "2018-06-18-recent-developments-on-exact-solvers-for-the-prize-collecting-steiner-tree-problem.md":
        dict(date="2017-04-21", rename="2017-04-21-recent-developments-on-exact-solvers-for-the-prize-collecting-steiner-tree-problem.md"),
    "2019-06-23-from-game-theory-to-graph-theory-a-bilevel-journey.md": dict(type="tutorial", category="Invited Tutorial"),
    "2020-01-20-branch-and-benders-cut-algorithms-modern-implementations-of-benders-decomposition.md":
        dict(type="tutorial", category="Invited Tutorial"),
    "2020-10-12-branch-and-cut-solvers-for-mixed-integer-bilevel-linear-programs.md": dict(type="tutorial", category="Invited Tutorial"),
}
DATES = {  # files whose front matter has no date
    "solving-two-stage-stochastic-steiner-tree-problems-by-two-stage-branch-and-cut": "2012-01-27",
    "a-new-branch-and-cut-algorithm-for-interdiction-problems-with-monotonicity": "2018-08-23",
    "casting-light-on-the-hidden-bilevel-structure-of-the-capacitated-vertex-separator-problem": "2020-05-18",
    "new-integer-and-bilevel-formulations-for-the-k-vertex-cut-problem": None,  # two files: POC 2020-10-30, AIRO 2021-02-12
    "mixed-integer-bilevel-optimization": "2021-07-20",
}
fixed = 0
for fn in list(os.listdir(T)):
    p = os.path.join(T, fn)
    s = open(p, encoding="utf-8").read()
    orig = s
    f = FIX.get(fn, {})
    if "date" in f:
        s = re.sub(r"^date:.*$", f"date: {f['date']}", s, flags=re.M)
        s = s.replace(f"/talks/{fn[:-3]}", f"/talks/{f['rename'][:-3]}")
    if "type" in f:
        s = re.sub(r'^type:.*$', f'type: "{f["type"]}"', s, flags=re.M)
        s = re.sub(r'^category:.*$', f'category: "{f["category"]}"', s, flags=re.M)
    m = re.search(r"^date:\s*$", s, re.M)
    if m:
        key = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", fn[:-3])
        d = DATES.get(key)
        if d is None and "k-vertex-cut" in key:
            d = "2021-02-12" if "airo" in s.lower() else "2020-10-30"
        if d is None and re.match(r"\d{4}-\d{2}-\d{2}-", fn):
            d = fn[:10]
        if d:
            s = re.sub(r"^date:\s*$", f"date: {d}", s, flags=re.M)
    if s != orig:
        open(p, "w", encoding="utf-8").write(s); fixed += 1
        if "rename" in f:
            os.rename(p, os.path.join(T, f["rename"]))
print(f"added {added} talks, fixed {fixed} existing files; total {len(os.listdir(T))}")

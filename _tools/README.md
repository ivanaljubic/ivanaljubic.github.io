# Site update scripts

The website content is generated from the CV sources in `../CV/`.

* `bib2site.py <../CV/publications.bib> <site_dir> [--write]`
  Regenerates `_publications/*.md` and `files/bibtex/*.bib` from the curated
  BibTeX. Without `--write` it only prints the matching plan. Existing paper
  pages keep their permalinks; preprint links found in old pages are kept.
* `talks2site.py <site_dir>`
  Adds the talks listed in its `NEW` table (taken from the CV) to `_talks/`
  and fixes dates/types of existing files. Add new talks to the table.
* `findpreprints.py <site_dir> <out.json>`
  Looks up arXiv / Optimization Online for publications without a preprint
  link (title search only).

Typical update: edit `../CV/publications.bib` → `python3 -I _tools/bib2site.py ../CV/publications.bib . --write`
→ check `bundle exec jekyll serve` → commit and push.

In `../CV/`: `parsebib.py` cleans a raw ORCID BibTeX export into `works.json`;
`genbib.py` turns that into the curated `publications.bib` (manual fixes live
inside the script).

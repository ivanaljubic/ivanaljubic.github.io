---
layout: archive
title: "Publications"
permalink: /publications/
author_profile: true
---

{% if author.googlescholar %}
You can also find my articles on <u><a href="{{author.googlescholar}}">my Google Scholar profile</a>.</u>
{% endif %}

Each entry links to the published version (DOI) and, where available, to a freely accessible preprint and a BibTeX file of the published version.

{% include base_path %}

{% assign sections = "submitted|Submitted Papers;book|Books;journal|Journal Articles;bookchapter|Book Chapters;refereedconf|Refereed Conference Proceedings;editedbook|Edited Volumes;editorial|Editorials and Other Publications;phdthesis|PhD Thesis" | split: ";" %}

{% for s in sections %}
{% assign parts = s | split: "|" %}
{% assign items = site.publications | where: "type", parts[0] %}
{% if items.size > 0 %}
## {{ parts[1] }} ({{ items.size }})

{% for post in items reversed %}
{% include archive-single.html %}
{% endfor %}
{% endif %}
{% endfor %}

---
layout: archive
title: "Talks and Presentations"
permalink: /talks/
author_profile: true
---

{% include base_path %}

{% if site.talkmap_link == true %}
<p style="text-decoration:underline;"><a href="/talkmap.html">See a map of all the places I've given a talk!</a></p>
{% endif %}

{% assign sections = "plenarykeynote|Plenary and Keynote Talks;tutorial|Invited Tutorials and Lecture Series;othertalk|Invited Lectures and Seminars;intlpresentation|Presentations at Conferences and Workshops" | split: ";" %}

{% for s in sections %}
{% assign parts = s | split: "|" %}
{% assign items = site.talks | where: "type", parts[0] | sort: "date" | reverse %}
{% if items.size > 0 %}
## {{ parts[1] }} ({{ items.size }})

{% for post in items %}
{% include archive-single-talk.html %}
{% endfor %}
{% endif %}
{% endfor %}

## Research Stays Abroad (selection)

- Institute of Mathematics of the University of Seville (IMUS), Spain — October–November 2023 and October 2022
- Sapienza University of Rome, Italy — February 2023
- Universidad Adolfo Ibáñez, Santiago, Chile — February–March 2015
- LAMSADE, Université Paris Dauphine, France — September 2014
- COGA, TU Berlin, Germany — October 2012 – May 2013 (APART Fellowship)
- Faculty of Computer Science, TU Dortmund, Germany — April–September 2012 (APART Fellowship)
- Robert H. Smith School of Business, University of Maryland, USA — July 2011 – March 2012 (APART Fellowship)
- Shorter research visits: University of Lisbon (2010, 2012, 2013), TU Berlin (2010), University of Maryland (2008, 2010), TU Dortmund (2006, 2007, 2009, 2010), University of La Laguna (2004)

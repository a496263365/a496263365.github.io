---
layout: archive
title: "Sitemap"
permalink: /sitemap/
author_profile: true
---

- [Home]({{ '/' | relative_url }})
- [Papers]({{ '/publications/' | relative_url }})
- [CV]({{ '/cv/' | relative_url }})
- [CV PDF]({{ '/files/cv.pdf' | relative_url }})
- [Teaching]({{ '/teaching/' | relative_url }})

## Publications

{% assign papers = site.publications | sort: 'resume_order' %}
{% for paper in papers %}
- [{{ paper.title }}]({{ paper.url | relative_url }})
{% endfor %}

[XML sitemap]({{ '/sitemap.xml' | relative_url }})

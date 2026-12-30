"""The list of pages for search engines: every main page, shelf and book, in Khmer and in English."""
import json, sys
from xml.sax.saxutils import escape
SITE = 'https://chheangg.github.io/khmer-leaves/'
site = sys.argv[1] if len(sys.argv) > 1 else 'site'
leaves = [json.JSONDecoder().raw_decode(l)[0] for l in open(f'{site}/leaves.js') if l.startswith('{"no"')]
assert len(leaves) > 600, len(leaves)
pages = ['', 'model.html', 'paper.html', 'annotate.html', 'search.html'] + [f'read.html?b={l["no"]}' for l in leaves]
out = []
for p in pages:
    km, en = SITE + p, SITE + p + ('&' if '?' in p else '?') + 'lang=en'
    alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{escape(u)}"/>' for h, u in (('km', km), ('en', en), ('x-default', km)))
    out += [f'<url><loc>{escape(u)}</loc>{alt}</url>' for u in (km, en)]
open(f'{site}/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(out) + '\n</urlset>\n')
print(len(out), 'addresses in sitemap.xml')

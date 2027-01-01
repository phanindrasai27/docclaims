#!/usr/bin/env python3
"""Build index.html from paper.md, SPEC.md and RESULTS.md.

The page is generated, never hand-edited: one source of truth for every sentence that
appears on the site. Run `python3 build_page.py` after editing any of the three files.

Requires the `markdown` package (pip install markdown) only to build; the tool itself has
no dependencies.
"""
import re
import pathlib

import markdown

ROOT = pathlib.Path(__file__).parent

TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Claims and Checks: how much of a project's documentation is backed by something that runs</title>
<style>
:root{--bg:#101114;--fg:#e8e6e3;--mut:#a09c97;--acc:#7cc4ff;--line:#2a2c31;--code:#1a1c20}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:760px;margin:0 auto;padding:56px 22px 96px}
h1{font-size:2.1rem;line-height:1.15;margin:0 0 .2em;letter-spacing:-.02em}
h2{font-size:1.25rem;margin:2.2em 0 .6em;padding-top:.6em;border-top:1px solid var(--line)}
h3{font-size:1.05rem;margin:1.6em 0 .4em}
p,li{color:var(--fg)}
.lead{font-size:1.35rem;line-height:1.4;color:#fff;font-weight:600;margin:0 0 1.2em}
code{background:var(--code);padding:.12em .35em;border-radius:4px;font-size:.9em}
pre{background:var(--code);padding:14px 16px;border-radius:8px;overflow:auto;border:1px solid var(--line)}
pre code{background:none;padding:0}
table{border-collapse:collapse;width:100%;margin:1.2em 0;font-size:.93rem}
th,td{border-bottom:1px solid var(--line);padding:.5em .6em;text-align:left}
th{color:var(--mut);font-weight:600}
blockquote{margin:1.4em 0;padding:.6em 1em;border-left:3px solid var(--acc);background:#171a1f;color:var(--mut)}
a{color:var(--acc);text-decoration:none}
a:hover{text-decoration:underline}
hr{border:0;border-top:1px solid var(--line);margin:2.5em 0}
.meta{color:var(--mut);font-size:.92rem;margin:0 0 2em}
section{scroll-margin-top:56px}
nav{position:sticky;top:0;background:#101114f0;border-bottom:1px solid var(--line);padding:10px 22px;font-size:.9rem;z-index:9}
nav a{margin-right:16px;color:var(--mut)}
nav a:hover{color:var(--acc)}
@media (max-width:600px){main{padding:28px 16px 64px}h1{font-size:1.6rem}.lead{font-size:1.15rem}}
</style></head><body>
<nav><a href="#paper">Paper</a><a href="#spec">Spec</a><a href="#results">Results</a><a href="https://github.com/phanindrasai27/docclaims">Repository</a></nav>
<main>
<div class="lead">__LEAD__</div>
<p class="meta">Phanindra Sai Bollarapu &middot; January 2027 &middot; 2,757 claims in 71 repositories &middot; <a href="https://github.com/phanindrasai27/docclaims">code and data</a></p>
<section id="paper">__PAPER__</section>
<hr>
<section id="spec"><h2 style="border:0;padding:0">The spec, in ten minutes</h2>__SPEC__</section>
<hr>
<section id="results"><h2 style="border:0;padding:0">Results and reliability</h2>__RESULTS__</section>
</main></body></html>"""


def conv(text):
    return markdown.markdown(text, extensions=['tables', 'fenced_code', 'sane_lists'])


def strip_title(html):
    return re.sub(r'<h1>.*?</h1>', '', html, count=1, flags=re.S)


def main():
    paper = (ROOT / 'paper.md').read_text()
    # The lead is the first sentence of the abstract: the page opens on the finding.
    abstract = paper.split('## Abstract', 1)[1]
    lead = ' '.join(abstract.strip().split('\n\n')[0].split())
    body = strip_title(conv(paper))
    # The page supplies its own title, author line and lead, so drop the paper's copies.
    body = re.sub(r'<p><strong>.*?</strong></p>', '', body, count=1, flags=re.S)
    body = re.sub(r'<p>Phanindra Sai Bollarapu .*?</p>', '', body, count=1, flags=re.S)
    body = re.sub(r'<p>Draft\. Numbers from run 5.*?</p>\s*', '', body, count=1, flags=re.S)
    spec = strip_title(conv((ROOT / 'SPEC.md').read_text()))
    res = strip_title(conv((ROOT / 'RESULTS.md').read_text()))
    html = (TEMPLATE.replace('__LEAD__', lead)
                    .replace('__PAPER__', body)
                    .replace('__SPEC__', spec)
                    .replace('__RESULTS__', res))
    (ROOT / 'index.html').write_text(html)
    print('index.html written, %d bytes, lead: %s' % (len(html), lead[:80]))


if __name__ == '__main__':
    main()

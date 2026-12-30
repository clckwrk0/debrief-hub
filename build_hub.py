#!/usr/bin/env python3
"""Rebuild hub.html from all debrief Markdown files in this directory.
Run after adding a new edition: python3 build_hub.py
"""
import html
import json
import re
from datetime import datetime
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
OUT = HERE / "hub.html"

FILES_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(morning|evening)(-B)?\.md$")


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:80]


def build() -> None:
    editions = []
    for p in sorted(HERE.glob("*.md"), reverse=True):
        m = FILES_RE.match(p.name)
        if not m:
            continue  # skip INDEX.md etc.
        date, slot, b = m.groups()
        raw = p.read_text(encoding="utf-8")
        # first heading line as title
        title = next((l.lstrip("# ").strip() for l in raw.splitlines() if l.startswith("#")), date)
        body_html = markdown.markdown(raw, extensions=["extra", "sane_lists"])
        editions.append(
            {
                "file": p.name,
                "date": date,
                "slot": slot + ("-B" if b else ""),
                "title": html.escape(title),
                "html": body_html,
            }
        )

    # group editions by date (newest first), morning before evening within a day
    days: dict[str, dict[str, dict]] = {}
    for ed in editions:
        days.setdefault(ed["date"], {})[ed["slot"]] = ed
    day_list = sorted(days, reverse=True)

    def link(ed):
        return (
            f'<a href="#ed-{slugify(ed["file"])}" class="toc-link">'
            f'<span class="dot {ed["slot"]}"></span>{ed["slot"].capitalize()}</a>'
        )

    toc_entries = []
    for d in day_list:
        day = days[d]
        items = ""
        for slot in ("morning", "evening", "evening-B"):
            if slot in day:
                items += link(day[slot])
        toc_entries.append(
            f'<li><div class="toc-day">{d}</div><ul class="toc-slots">{items}</ul></li>'
        )

    sections = []
    for d in day_list:
        day = days[d]
        inner = []
        for slot in ("morning", "evening", "evening-B"):
            if slot in day:
                ed = day[slot]
                inner.append(
                    f'<section class="edition" id="ed-{slugify(ed["file"])}">'
                    f'{ed["html"]}</section>'
                )
        sections.append(
            f'<div class="day" id="day-{d}"><div class="day-head">{d}</div>{"".join(inner)}</div>'
        )

    page = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI/AGI Debrief Hub</title>
<style>
:root{
  --bg:#0b0f14; --panel:#11161d; --panel2:#161d26; --text:#dce4ee;
  --muted:#8b98a9; --accent:#4fc3f7; --accent2:#b388ff;
  --border:#232c38; --link:#6fd0ff; --morning:#ffb74d; --evening:#7986cb;
  --code:#0e1319;
}
*{box-sizing:border-box}
body{margin:0;font:16px/1.65 -apple-system,'Segoe UI',Roboto,'Helvetica Neue',sans-serif;
  background:var(--bg);color:var(--text)}
header{position:sticky;top:0;z-index:10;background:rgba(11,15,20,.92);
  backdrop-filter:blur(8px);border-bottom:1px solid var(--border);
  padding:14px 22px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
header h1{margin:0;font-size:19px;letter-spacing:.3px}
header h1 b{color:var(--accent)}
#search{flex:1;min-width:220px;padding:8px 12px;border-radius:8px;border:1px solid var(--border);
  background:var(--panel);color:var(--text);font-size:14px;outline:none}
#search:focus{border-color:var(--accent)}
.meta{color:var(--muted);font-size:12.5px}
.wrap{display:flex;align-items:flex-start;max-width:1280px;margin:0 auto;padding:22px}
nav{width:290px;flex-shrink:0;position:sticky;top:72px;max-height:calc(100vh - 90px);
  overflow:auto;padding-right:14px}
nav h2{font-size:12px;text-transform:uppercase;letter-spacing:1px;color:var(--muted);margin:6px 0 8px}
nav ul{list-style:none;margin:0;padding:0}
nav li{margin:2px 0}
.toc-day{font-size:11px;text-transform:uppercase;letter-spacing:1px;color:var(--accent);
  margin:10px 4px 4px;font-weight:600}
ul.toc-slots{list-style:none;margin:0;padding:0}
.toc-link{display:block;padding:6px 10px;border-radius:7px;color:var(--text);
  text-decoration:none;font-size:13px;line-height:1.35;border:1px solid transparent}
.toc-link:hover{background:var(--panel2);border-color:var(--border)}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:8px;vertical-align:1px}
.dot.morning{background:var(--morning)} .dot.evening,.dot.evening-B{background:var(--evening)}
main{flex:1;min-width:0;padding-left:8px}
.day{scroll-margin-top:80px}
.day-head{font-size:13px;font-weight:600;letter-spacing:1.5px;text-transform:uppercase;
  color:var(--accent);margin:6px 2px 10px;padding-left:4px;border-left:3px solid var(--accent);
  padding:4px 10px;background:var(--panel2);border-radius:0 8px 8px 0;display:inline-block}
.edition{background:var(--panel);border:1px solid var(--border);border-radius:14px;
  padding:30px 34px;margin-bottom:26px;scroll-margin-top:80px}
.edition>h1{margin-top:0;font-size:21px;color:#fff;border-bottom:1px solid var(--border);
  padding-bottom:12px}
.edition h1{font-size:21px}.edition h2{font-size:17px;color:var(--accent);margin-top:26px}
.edition h3{font-size:15px;color:var(--accent2)}
.edition p{margin:10px 0}
.edition em{color:#a8b6c8}
.edition a{color:var(--link);text-decoration:none}
.edition a:hover{text-decoration:underline}
.edition ul{padding-left:22px}.edition li{margin:6px 0}
.edition code{background:var(--code);border:1px solid var(--border);border-radius:4px;
  padding:1px 5px;font-size:.92em;color:#ffd27d}
.edition blockquote{border-left:3px solid var(--accent);margin:12px 0;padding:2px 16px;
  color:var(--muted);background:var(--panel2);border-radius:0 8px 8px 0}
hr{border:none;border-top:1px solid var(--border);margin:18px 0}
mark{background:rgba(79,195,247,.35);color:#fff;border-radius:2px}
footer{color:var(--muted);text-align:center;padding:20px;font-size:12.5px}
@media(max-width:900px){nav{display:none}.wrap{padding:14px}.edition{padding:20px}}
</style>
</head>
<body>
<header>
  <h1>AI/AGI <b>Debrief Hub</b></h1>
  <input id="search" type="search" placeholder="Search all editions (highlights matches, hides non-matching sections)...">
  <span class="meta" id="count"></span>
</header>
<div class="wrap">
<nav>
  <h2>Editions</h2>
  <ul id="toc">__TOC__</ul>
</nav>
<main id="main">
__SECTIONS__
</main>
</div>
<footer>Wide-Angle AI/AGI Debrief archive &middot; morning 09:00 UTC &middot; evening speculative 20:00 UTC &middot; rebuild via build_hub.py</footer>
<script>
const q=document.getElementById('search'),secs=[...document.querySelectorAll('.edition')],
      links=[...document.querySelectorAll('.toc-link')],count=document.getElementById('count');
function norm(s){return s.toLowerCase();}
count.textContent=secs.length+' editions';
q.addEventListener('input',()=>{
  const t=norm(q.value.trim());
  document.querySelectorAll('mark').forEach(m=>{const p=m.parentNode;p.replaceChild(document.createTextNode(m.textContent),m);p.normalize();});
  let shown=0;
  secs.forEach((s,i)=>{
    let visible=true;
    if(t){
      const rx=new RegExp('('+t.replace(/[.*+?^${}()|[\\]\\\\]/g,'\\\\$&')+')','gi');
      visible=rx.test(s.textContent);
      if(visible){
        const walk=(node)=>{node.childNodes.forEach(c=>{
          if(c.nodeType===3&&rx.test(c.nodeValue)){
            const sp=document.createElement('span');
            sp.innerHTML=c.nodeValue.replace(rx,'<mark>$1</mark>');
            c.replaceWith(sp);
          }else if(c.nodeType===1&&!/^(script|mark)$/i.test(c.tagName)) walk(c);
        });};
        walk(s);
      }
    }
    s.style.display=visible?'':'none';
    links[i].style.display=visible?'':'none';
    if(visible)shown++;
  });
  count.textContent=t?shown+' / '+secs.length+' editions':secs.length+' editions';
});
</script>
</body>
</html>
"""
    page = page.replace("__TOC__", "\n".join(toc_entries)).replace("__SECTIONS__", "\n".join(sections))
    OUT.write_text(page, encoding="utf-8")
    print(f"hub.html written: {OUT} ({OUT.stat().st_size/1024:.0f} KB, {len(editions)} editions)")


if __name__ == "__main__":
    build()

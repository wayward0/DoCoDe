"""Assemble the proposal deck into one self-contained HTML file.

    python3 scripts/build_slides.py

Reads slides/src/deck.json (the slide order and the fonts) and one
slides/src/<id>.html per slide - a <section> on a fixed 1920x1080 canvas with
inline styles - and writes slides/proposal.html: every figure embedded, no
account, server or network needed to open it. Arrow keys page through it, N
shows the speaker notes, F goes full screen, and the browser's print dialog
(landscape, no margins) turns it into a PDF with one page per slide.

Figures are referenced in the sources as /_blob/<id>; FIGURES maps each id to
the file under experiments/figures/.
"""

from __future__ import annotations

import base64
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "slides/src"
OUT = ROOT / "slides/proposal.html"

FIGURES = {
    "2fe336f5a4c2658ad64cf8fe0c752cee": "fig1_scale.png",
    "e718d932988c5aaadbf74517091a6cec": "fig2_placement.png",
    "783ef0675e255c329bc0150ba08879e0": "fig3_split.png",
    "f85441cf72865f19abb73d1f88ad2e57": "fig4_cost.png",
    "badd60ff3446966f0642e5f1af3fa013": "fig5_errors.png",
    "545e4da1bb6ccd14225f422ef1d38a31": "fig6_reasoning.png",
    "526b1e6dbd40f496ebd0fb24f73123e4": "fig7_gated.png",
}

FONT_STACKS = {
    "'Noto Serif SC', Georgia, serif":
        "'Noto Serif SC', 'Songti SC', 'STSong', 'SimSun', 'Source Han Serif SC', Georgia, serif",
    "'Noto Sans SC', Arial, sans-serif":
        "'Noto Sans SC', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Source Han Sans SC', Arial, sans-serif",
}

ARROW = ('<svg width="64" height="32" viewBox="0 0 64 32" aria-hidden="true" style="flex:none">'
         '<path d="M0 10h38V0l26 16-26 16V22H0z" fill="#c3c2b7"/></svg>')

CSS = """
html, body { margin: 0; height: 100%; background: #0f1319; overflow: hidden; }
#stage { position: fixed; left: 50%; top: 50%; width: 1920px; height: 1080px;
         transform-origin: center; transform: translate(-50%, -50%) scale(0.5); }
.slide { display: none; }
.slide.active { display: block; }
section { position: relative; width: 1920px; height: 1080px; box-sizing: border-box; overflow: hidden; }
section * { box-sizing: border-box; }
h1, h2, h3, p, ul, ol, table, hr { margin: 0; }
h1, h2, h3 { font-weight: 600; }
p { line-height: 1.4; }
ul, ol { padding-left: 1.1em; }
li { padding-left: 0.1em; }
b { font-weight: 700; }
img { display: block; }
hr { border: none; }
table { border-collapse: collapse; }
td, th { border: 1px solid #e1e0d9; padding: 0.35em 0.6em; text-align: left; vertical-align: middle; }
th { font-weight: 700; }
aside { display: none; }
#hud { position: fixed; right: 16px; bottom: 12px; font: 14px/1.4 -apple-system, "Segoe UI", sans-serif;
       color: rgba(255,255,255,.55); user-select: none; }
#hud b { color: rgba(255,255,255,.85); font-weight: 600; }
#notes { position: fixed; left: 0; right: 0; bottom: 0; max-height: 34vh; overflow: auto; display: none;
         background: rgba(20,24,30,.96); color: #e8e6df; padding: 18px 28px 22px;
         font: 20px/1.6 "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif;
         border-top: 1px solid rgba(255,255,255,.12); }
#notes.open { display: block; }
#notes small { display: block; color: #9aa3b0; font-size: 13px; letter-spacing: 1px; margin-bottom: 6px; }
@media print {
  html, body { background: #ffffff; overflow: visible; height: auto; }
  #stage { position: static; transform: none; width: auto; height: auto; }
  .slide { display: block !important; width: 1920px; height: 1080px; page-break-after: always; break-after: page; }
  .slide:last-child { page-break-after: auto; break-after: auto; }
  #hud, #notes { display: none !important; }
  @page { size: 1920px 1080px; margin: 0; }
}
"""

JS = """
(function () {
  var hud = document.getElementById('hud');
  try {
    var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
    var notes = document.getElementById('notes');
    var stage = document.getElementById('stage');
    var i = 0;
    function fit() {
      var s = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
      stage.style.transform = 'translate(-50%, -50%) scale(' + s + ')';
    }
    function show(n) {
      i = Math.max(0, Math.min(slides.length - 1, n));
      for (var k = 0; k < slides.length; k++) slides[k].className = k === i ? 'slide active' : 'slide';
      var aside = slides[i].querySelector('aside');
      notes.innerHTML = '<small>演讲者备注 · ' + (i + 1) + ' / ' + slides.length + '</small>' +
        (aside ? aside.textContent : '（本页无备注）');
      hud.innerHTML = '<b>' + (i + 1) + '</b> / ' + slides.length + ' &nbsp;·&nbsp; ← → 翻页 · N 备注 · F 全屏';
      // Safari refuses history changes on file:// pages; the hash is a convenience only.
      try { if (location.hash !== '#' + (i + 1)) history.replaceState(null, '', '#' + (i + 1)); } catch (err) {}
    }
    function fullscreen() {
      var doc = document, root = doc.documentElement;
      if (doc.fullscreenElement || doc.webkitFullscreenElement) {
        (doc.exitFullscreen || doc.webkitExitFullscreen).call(doc);
      } else {
        (root.requestFullscreen || root.webkitRequestFullscreen).call(root);
      }
    }
    document.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') { show(i + 1); e.preventDefault(); }
      else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { show(i - 1); e.preventDefault(); }
      else if (e.key === 'Home') show(0);
      else if (e.key === 'End') show(slides.length - 1);
      else if (e.key === 'n' || e.key === 'N') notes.classList.toggle('open');
      else if (e.key === 'f' || e.key === 'F') fullscreen();
    });
    stage.addEventListener('click', function (e) {
      show(e.clientX > window.innerWidth / 2 ? i + 1 : i - 1);
    });
    window.addEventListener('resize', fit);
    fit();
    var start = parseInt(location.hash.slice(1), 10);
    show(start > 0 ? start - 1 : 0);
  } catch (err) {
    hud.innerHTML = '脚本出错：' + (err && err.message ? err.message : err) + '（请把这句话发给我）';
    hud.style.color = '#ffb4a2';
  }
})();
"""


def embed(match: re.Match) -> str:
    blob = match.group(1)
    if blob not in FIGURES:
        raise SystemExit(f"no figure known for /_blob/{blob}; add it to FIGURES")
    data = (ROOT / "experiments/figures" / FIGURES[blob]).read_bytes()
    return 'src="data:image/png;base64,' + base64.b64encode(data).decode() + '"'


def main() -> int:
    deck = json.loads((SRC / "deck.json").read_text())
    faces = deck.get("faces", {}).values()
    # Web fonts load without blocking the first paint (media="print" until loaded): where
    # fonts.googleapis.com is slow or unreachable the page still shows at once, in the
    # system CJK faces named below.
    links = "".join(f'<link rel="stylesheet" href="{face["href"]}" media="print" onload="this.media=\'all\'">'
                    for face in faces if "href" in face)
    body = []
    for index, slide_id in enumerate(deck["order"]):
        html = (SRC / f"{slide_id}.html").read_text()
        html = re.sub(r'src="/_blob/([0-9a-f]{32})"', embed, html)
        html = re.sub(r'<x-shape kind="arrow-right"[^>]*></x-shape>', ARROW, html)
        for web, system in FONT_STACKS.items():
            html = html.replace(web, system)
        if "<x-" in html:
            raise SystemExit(f"{slide_id}: an <x-…> element this build does not translate")
        # the first slide shows even before (or without) the script
        body.append(f'<div class="slide{" active" if index == 0 else ""}">{html}</div>')
    page = (f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{deck["title"]}</title>{links}<style>{CSS}</style></head>'
            f'<body><div id="stage">{"".join(body)}</div>'
            f'<div id="hud"></div><div id="notes"></div><script>{JS}</script></body></html>')
    OUT.write_text(page)
    print(f"wrote {OUT.relative_to(ROOT)}: {len(deck['order'])} slides, {OUT.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())

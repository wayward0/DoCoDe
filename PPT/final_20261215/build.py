"""由 deck.src.html 生成自包含的 deck.html（把两张校徽以 base64 内嵌）。

用法：python PPT/final_20261215/build.py
只改 deck.src.html；deck.html 是生成物，改完后重新运行本脚本。
"""
import base64
from pathlib import Path

here = Path(__file__).resolve().parent
images = here.parent / "docode_kaiti_20260928" / "images"
html = (here / "deck.src.html").read_text(encoding="utf-8")
for key, name in (("__LOGO_WHITE__", "ruc_logo_white.png"), ("__LOGO_RED__", "ruc_logo_red.png")):
    assert key in html, key
    data = base64.b64encode((images / name).read_bytes()).decode()
    html = html.replace(key, "data:image/png;base64," + data)
(here / "deck.html").write_text(html, encoding="utf-8")
print(f"deck.html: {len(html):,} bytes")

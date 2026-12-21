"""Rendu des slides HTML en PNG et JPEG 1080 x 1350, avec contrôle de débordement.

Usage :
  python scripts/render.py posts/<slug>             -> export/01.png ... + 01.jpg ...
  python scripts/render.py posts/<slug> --contact   -> en plus, export/contact.png (planche contact)

Instagram n'accepte que le JPEG : ig_publish.py utilise les .jpg.
Prérequis : pip install playwright pillow && python -m playwright install chromium
"""
import argparse
import json
import sys
from pathlib import Path

W, H = 1080, 1350
FOOTER_TOP = H - 130  # le texte ne doit pas descendre dans la zone du pied de page
FONTS = Path(__file__).resolve().parent.parent / "templates" / "fonts"

# Polices de marque chargées depuis templates/fonts, quel que soit le chemin écrit dans le post :
# sans elles, Chromium prend Arial, bien plus large, et les titres débordent.
FONT_CSS = """
@font-face { font-family: Anton; src: url("%s") format("truetype"); font-display: block; }
@font-face { font-family: Inter; src: url("%s") format("truetype"); font-weight: 100 900; font-display: block; }
""" % ((FONTS / "Anton-Regular.ttf").as_uri(), (FONTS / "Inter.ttf").as_uri())

# Polices demandées par la slide (premier nom de font-family) mais pas chargées : rendu de secours.
FONT_JS = """
(sec) => {
  const missing = new Set();
  [sec, ...sec.querySelectorAll('*')].forEach(el => {
    if (!el.childNodes.length || ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return;
    const fam = getComputedStyle(el).fontFamily.split(',')[0].trim().replace(/["']/g, '');
    const ok = [...document.fonts].some(f => f.family.replace(/["']/g, '') === fam && f.status === 'loaded');
    if (['Anton', 'Inter'].includes(fam) && !ok) missing.add(fam);
  });
  return [...missing].map(f => 'police ' + f + ' non chargée (rendu avec une police de secours)');
}
"""

CHECK_JS = """
(sec) => {
  const issues = [];
  const box = sec.getBoundingClientRect();
  sec.querySelectorAll('.content *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    // Un mot en ligne (<em>, <b>, <span>) a une boîte plus haute que sa ligne : son bloc parent suffit.
    if (getComputedStyle(el).display === 'inline') return;
    const name = el.tagName.toLowerCase() + (el.className ? '.' + el.className : '');
    if (r.right > box.right - 40 || r.left < box.left + 40) issues.push('déborde sur les côtés : ' + name);
    if (r.bottom > box.top + %d) issues.push('descend dans le pied de page : ' + name);
    if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflow !== 'visible') issues.push('texte coupé : ' + name);
  });
  return issues;
}
""" % FOOTER_TOP


# Image agrandie au-delà de sa taille réelle : elle sera floue sur la slide (et plus encore une fois recompressée).
IMG_JS = """
(sec) => {
  const out = [];
  sec.querySelectorAll('img').forEach(img => {
    const r = img.getBoundingClientRect();
    if (!img.naturalWidth || !r.width) return;
    const sx = r.width / img.naturalWidth, sy = r.height / img.naturalHeight;
    const fit = getComputedStyle(img).objectFit;
    const scale = fit === 'contain' ? Math.min(sx, sy) : Math.max(sx, sy);
    if (scale > 1.1) {
      const name = (img.getAttribute('src') || '').split('/').pop();
      out.push('image floue : ' + name + ' (' + img.naturalWidth + ' x ' + img.naturalHeight +
               ' px, agrandie x' + scale.toFixed(2) + ' ; il faut au moins ' + Math.ceil(r.width) + ' x ' + Math.ceil(r.height) + ' px)');
    }
  });
  return out;
}
"""

def render(post_dir: Path, contact: bool):
    from playwright.sync_api import sync_playwright

    html = post_dir / "slides.html"
    if not html.exists():
        raise SystemExit(f"Fichier introuvable : {html}")
    out = post_dir / "export"
    out.mkdir(exist_ok=True)
    for old in out.glob("*"):
        old.unlink()

    report = {}
    paths = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        page.goto(html.resolve().as_uri())
        page.wait_for_load_state("networkidle")
        page.add_style_tag(content=FONT_CSS)
        page.evaluate("Promise.allSettled([document.fonts.load('40px Anton'), document.fonts.load('700 40px Inter')]).then(() => document.fonts.ready)")
        slides = page.query_selector_all("section.slide")
        if not 2 <= len(slides) <= 10:
            print(f"ATTENTION : {len(slides)} slides (Instagram : 2 à 10).")
        for i, sec in enumerate(slides, 1):
            issues = page.evaluate(CHECK_JS, sec) + page.evaluate(FONT_JS, sec) + page.evaluate(IMG_JS, sec)
            if issues:
                report[f"{i:02d}"] = sorted(set(issues))
            png = out / f"{i:02d}.png"
            sec.screenshot(path=str(png))
            paths.append(png)
        browser.close()

    from PIL import Image

    for png in paths:
        img = Image.open(png).convert("RGB")
        if img.size != (W, H):
            img = img.resize((W, H))
            img.save(png)
        img.save(png.with_suffix(".jpg"), "JPEG", quality=92)

    if contact and paths:
        cols = min(5, len(paths))
        rows = (len(paths) + cols - 1) // cols
        tw, th = W // 4, H // 4
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * 10, rows * th + (rows + 1) * 10), (30, 30, 30))
        for k, png in enumerate(paths):
            thumb = Image.open(png).convert("RGB").resize((tw, th))
            sheet.paste(thumb, (10 + (k % cols) * (tw + 10), 10 + (k // cols) * (th + 10)))
        sheet.save(out / "contact.png")

    (out / "render_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(paths)} slides rendues dans {out}")
    if report:
        print("Problèmes de mise en page :")
        for k, v in report.items():
            for issue in v:
                print(f"  slide {k} : {issue}")
        return 1
    print("Mise en page : aucun débordement détecté.")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("post_dir")
    ap.add_argument("--contact", action="store_true")
    a = ap.parse_args()
    sys.exit(render(Path(a.post_dir), a.contact))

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

CHECK_JS = """
(sec) => {
  const issues = [];
  const box = sec.getBoundingClientRect();
  sec.querySelectorAll('.content *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    const name = el.tagName.toLowerCase() + (el.className ? '.' + el.className : '');
    if (r.right > box.right - 40 || r.left < box.left + 40) issues.push('déborde sur les côtés : ' + name);
    if (r.bottom > box.top + %d) issues.push('descend dans le pied de page : ' + name);
    if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflow !== 'visible') issues.push('texte coupé : ' + name);
  });
  return issues;
}
""" % FOOTER_TOP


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
        slides = page.query_selector_all("section.slide")
        if not 2 <= len(slides) <= 10:
            print(f"ATTENTION : {len(slides)} slides (Instagram : 2 à 10).")
        for i, sec in enumerate(slides, 1):
            issues = page.evaluate(CHECK_JS, sec)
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

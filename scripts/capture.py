"""Capture d'une page source en largeur téléphone, avec la phrase clé surlignée en jaune.

Usage :
    python scripts/capture.py <url> "<phrase exacte>" --out posts/<slug>/assets/capture-source.jpg
        [--context 220] [--dark] [--width 430]

- Ouvre la page à 430 px de large (un téléphone), rendue en haute définition (x2,5 → environ 1075 px),
  pour que le texte reste lisible une fois posé dans une slide (`<div class="media fit">`).
- Cherche la phrase mot pour mot (casse et espaces ignorés) et la surligne en jaune #FFD23F.
- Découpe la zone autour : le paragraphe de la phrase plus `--context` px au-dessus et en dessous.
- Affiche le cadre de la phrase en pixels : utile pour vérifier qu'elle est bien dans l'image.
Si la phrase n'est pas trouvée, rien n'est écrit : une citation doit exister mot pour mot (CLAUDE.md, Faits).
"""
import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

YELLOW = "#FFD23F"

MARK_JS = """
([needle, color]) => {
  const norm = s => s.replace(/\\s+/g, ' ').toLowerCase();
  const target = norm(needle).trim();
  // texte complet de la page, avec la correspondance caractère → nœud texte
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
    acceptNode: n => {
      const p = n.parentElement;
      if (!p || ['SCRIPT', 'STYLE', 'NOSCRIPT'].includes(p.tagName)) return NodeFilter.FILTER_REJECT;
      const cs = getComputedStyle(p);
      return (cs.display === 'none' || cs.visibility === 'hidden') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
    }
  });
  const nodes = []; let text = '';
  for (let n; (n = walker.nextNode());) { nodes.push([n, text.length]); text += n.data; }
  // recherche en ignorant les écarts d'espaces : on normalise en gardant la position d'origine
  let flat = '', map = [];
  for (let i = 0; i < text.length; i++) {
    const c = /\\s/.test(text[i]) ? ' ' : text[i].toLowerCase();
    if (c === ' ' && flat.endsWith(' ')) continue;
    flat += c; map.push(i);
  }
  const at = flat.indexOf(target);
  if (at < 0) return null;
  const start = map[at], end = map[at + target.length - 1] + 1;
  const locate = pos => {
    for (let k = nodes.length - 1; k >= 0; k--) if (nodes[k][1] <= pos) return [nodes[k][0], pos - nodes[k][1]];
  };
  const [sn, so] = locate(start), [en, eo] = locate(end - 1);
  const range = document.createRange();
  range.setStart(sn, so); range.setEnd(en, eo + 1);
  const mark = document.createElement('mark');
  mark.style.cssText = `background:${color};color:#000;padding:0 .08em;border-radius:3px;box-decoration-break:clone;-webkit-box-decoration-break:clone`;
  try { range.surroundContents(mark); }
  catch (e) { mark.appendChild(range.extractContents()); range.insertNode(mark); }
  mark.scrollIntoView({block: 'center'});
  let block = mark.parentElement;
  while (block && getComputedStyle(block).display.startsWith('inline')) block = block.parentElement;
  const r = mark.getBoundingClientRect(), b = block.getBoundingClientRect();
  return {mark: [r.left + scrollX, r.top + scrollY, r.width, r.height],
          block: [b.left + scrollX, b.top + scrollY, b.width, b.height]};
}
"""


def capture(url, phrase, out, context, dark, width):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": 932}, device_scale_factor=2.5,
                                color_scheme="dark" if dark else "light",
                                user_agent=("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) "
                                            "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"))
        page.goto(url, wait_until="networkidle", timeout=60000)
        found = page.evaluate(MARK_JS, [phrase, YELLOW])
        if not found:
            browser.close()
            raise SystemExit(f"Phrase introuvable mot pour mot sur la page : « {phrase} ». Rien n'est écrit.")
        bx, by, bw, bh = found["block"]
        doc_h = page.evaluate("document.documentElement.scrollHeight")
        top = max(0, by - context)
        bottom = min(doc_h, by + bh + context)
        clip = {"x": 0, "y": top, "width": width, "height": bottom - top}
        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(out), clip=clip, full_page=True, type="jpeg", quality=92)
        browser.close()
    mx, my, mw, mh = found["mark"]
    s = 2.5
    print(f"Capture : {out} ({round(width * s)} × {round(clip['height'] * s)} px)")
    print(f"Phrase surlignée : x={round(mx * s)} y={round((my - top) * s)} "
          f"l={round(mw * s)} h={round(mh * s)} px dans l'image")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("url")
    ap.add_argument("phrase")
    ap.add_argument("--out", required=True)
    ap.add_argument("--context", type=int, default=220, help="px CSS gardés au-dessus et en dessous du paragraphe")
    ap.add_argument("--dark", action="store_true", help="demander le mode sombre à la page")
    ap.add_argument("--width", type=int, default=430)
    a = ap.parse_args()
    capture(a.url, a.phrase, a.out, a.context, a.dark, a.width)
    return 0


if __name__ == "__main__":
    sys.exit(main())

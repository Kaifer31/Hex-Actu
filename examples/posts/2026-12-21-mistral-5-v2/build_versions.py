"""Génère deux versions du carrousel Mistral 5 (grand public et spécialisée) pour un test A/B."""
from pathlib import Path
import shutil

HERE = Path(__file__).parent
STYLE = Path("/tmp/style.css").read_text()
STYLE += """
<style>
.spec { margin-top: 10px; display: grid; gap: 22px; }
.spec div { background: #15181D; border: 2px solid #2a2f37; border-radius: 20px; padding: 26px 30px; font-size: 38px; font-weight: 700; line-height: 1.25; }
.spec small { display: block; font-size: 24px; font-weight: 500; color: #9AA0A8; margin-top: 6px; }
</style>
"""

HEAD = '<div class="handle"><div class="logo">h</div>hexa.actu</div>'


def cover(kicker, title):
    return f"""<section class="slide cover">
  <img class="bleed" src="assets/mensch-scene.jpg" style="object-position: center 5%">
  <div class="fade"></div>
  <div class="credit">Photo : Wikimedia Commons, CC0</div>
  <div class="content">
    <div class="brandline">HEXA.ACTU</div>
    <div class="kicker">{kicker}</div>
    <div class="big">{title}</div>
    <div class="swipe">SWIPE →</div>
  </div>
</section>"""


def media(n, total, text, img, src, bottom=70, side=60):
    return f"""<section class="slide">
  <div class="top content">{HEAD}<div class="say">{text}</div></div>
  <div class="media" style="bottom: {bottom}px; left: {side}px; right: {side}px; border: 2px solid #2a2f37"><img src="assets/{img}"></div>
  <div class="src">{src}</div><div class="num">{n}/{total}</div>
</section>"""


def jensen(n, total, title):
    return f"""<section class="slide photo">
  <img class="bleed" src="assets/jensen.jpg" style="object-position: center 15%">
  <div class="fade"></div>
  <div class="credit">Photo : Anders Eidesvik, CC BY-SA 4.0</div>
  <div class="content"><div class="big" style="font-size: 96px">{title}</div></div>
  <div class="num" style="color:#ccc">{n}/{total}</div>
</section>"""


def final(n, total, title):
    return f"""<section class="slide final">
  <div class="content">
    <div class="big">{title}</div>
    <div class="cta">Dis-le en commentaire.<br><span>Suis @hexa.actu</span> pour l'IA en 30 secondes.</div>
  </div>
  <div class="num">{n}/{total}</div>
</section>"""


T = 7
public = [
    cover("MISTRAL 5", "La meilleure IA gratuite hors de Chine est <em>française</em>"),
    media(2, T, "Sortie façon film piraté : <b>deux liens torrent</b> sur X.", "tweet-magnet.jpg", "Post X de @MistralAI, 17 décembre", 90, 140),
    media(3, T, "Leur promesse : faire mieux que <b>tous les modèles ouverts américains</b>.", "receipt-us.jpg", "Capture : annonce officielle de Mistral", 150),
    media(4, T, "Et elle talonne le meilleur chinois : <b>40,4 contre 40,6</b>.", "chart.jpg", "Graphique : Mistral, indice Artificial Analysis"),
    media(5, T, "Sauf qu'un détail fait tiquer. Elle a été <b>créée avec Nvidia</b>.", "receipt-nvidia.jpg", "Capture : annonce officielle de Mistral", 520),
    jensen(6, T, "Une IA <em>française</em>… co-entraînée par le géant américain des puces"),
    final(7, T, "Alors, IA <em>française</em> ou pas&nbsp;?"),
]

spec = [
    cover("MISTRAL 5 FLASH", "422 Md de paramètres, 24 Md actifs. Et ça passe devant tout l'open-weight <em>US</em>"),
    media(2, T, "Release à la Mistral : <b>deux magnets</b>, zéro blog.", "tweet-magnet.jpg", "Post X de @MistralAI, 17 décembre", 90, 140),
    media(3, T, "Nouvelle frontière de Pareto : <b>le niveau de DeepSeek V4.1 Flash</b>, pour un coût un poil plus bas.", "chart.jpg", "Graphique : Mistral, indice Artificial Analysis"),
    f"""<section class="slide">
  <div class="top content">{HEAD}<div class="say">La fiche technique, <b>en 30 secondes</b>.</div>
    <div class="spec">
      <div>Mixture of Experts<small>422 Md de paramètres, 24 Md utilisés par token</small></div>
      <div>1 million de tokens<small>de fenêtre de contexte</small></div>
      <div>Nano tient sur 1 GPU<small>95 Md de paramètres, un seul Nvidia Hopper</small></div>
      <div>Licence MIT modifiée<small>accord requis au-delà d'1 Md $ de chiffre d'affaires</small></div>
    </div>
  </div>
  <div class="src">Sources : annonce Mistral, fiche Hugging Face</div><div class="num">4/{T}</div>
</section>""",
    media(5, T, "Pré-entraîné à deux, <b>avec l'équipe Nemotron de Nvidia</b>. Post-entraîné par Mistral.", "receipt-nvidia.jpg", "Capture : annonce officielle de Mistral", 520),
    jensen(6, T, "Pré-training : avec <em>Nvidia</em>. Post-training : Mistral."),
    final(7, T, "Post-entraîné par Mistral = modèle <em>français</em>&nbsp;?"),
]

for name, slides in (("v-grand-public", public), ("v-specialise", spec)):
    d = HERE.parent / f"2026-12-21-mistral-5-{name}"
    d.mkdir(exist_ok=True)
    if (d / "assets").exists():
        shutil.rmtree(d / "assets")
    shutil.copytree(HERE / "assets", d / "assets")
    shutil.copy(HERE / "facts.md", d / "facts.md")
    html = '<!DOCTYPE html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n' + STYLE + "\n</head>\n<body>\n" + "\n\n".join(slides) + "\n</body>\n</html>\n"
    (d / "slides.html").write_text(html)
    print(d)

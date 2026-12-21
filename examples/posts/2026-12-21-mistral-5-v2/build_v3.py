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
    <div class="cta">Donnez votre avis en commentaire.<br><span>Suivez @hexa.actu</span> pour l'essentiel de l'IA.</div>
  </div>
  <div class="num">{n}/{total}</div>
</section>"""



T = 8
pro = [
    cover("ACTU IA · MISTRAL 5", "Mistral dévoile le modèle ouvert le plus performant conçu <em>hors de Chine</em>"),
    media(2, T, "Le 17 décembre, Mistral a publié deux modèles en accès libre : <b>Mistral 5 Flash et Nano</b>. Les fichiers ont d'abord été partagés en torrent sur X.", "tweet-magnet.jpg", "Post X de @MistralAI, 17 décembre", 70, 160),
    media(3, T, "Sur l'indice d'Artificial Analysis, Flash obtient <b>40,4 points</b>, au niveau de DeepSeek V4.1 Flash (40,6), pour un coût inférieur.", "chart.jpg", "Graphique : Mistral, indice Artificial Analysis"),
    media(4, T, "Mistral affirme que Flash <b>dépasse tous les modèles ouverts développés aux États-Unis</b>.", "receipt-us.jpg", "Capture : annonce officielle de Mistral", 150),
    media(5, T, "Le modèle a été <b>pré-entraîné avec Nvidia</b>, au sein de la coalition Nemotron, puis finalisé par Mistral.", "receipt-nvidia.jpg", "Capture : annonce officielle de Mistral", 480),
    f"""<section class="slide">
  <div class="top content">{HEAD}<div class="say">Ce qu'il faut <b>retenir</b>.</div>
    <div class="spec">
      <div>422 milliards de paramètres<small>dont 24 milliards utilisés à chaque réponse</small></div>
      <div>1 million de tokens de contexte<small>de quoi lire plusieurs livres d'un coup</small></div>
      <div>Nano tient sur une seule carte graphique<small>95 milliards de paramètres, un GPU Nvidia Hopper</small></div>
      <div>Gratuit, avec une limite<small>accord requis au-delà d'1 milliard $ de chiffre d'affaires</small></div>
    </div>
  </div>
  <div class="src">Sources : annonce Mistral, fiche Hugging Face</div><div class="num">6/{T}</div>
</section>""",
    jensen(7, T, "Un modèle français, développé avec <em>Nvidia</em>"),
    final(8, T, "IA française ou partenariat américain&nbsp;?"),
]

d = HERE.parent / "2026-12-21-mistral-5-v3-pro"
d.mkdir(exist_ok=True)
if (d / "assets").exists():
    shutil.rmtree(d / "assets")
shutil.copytree(HERE / "assets", d / "assets")
shutil.copy(HERE / "facts.md", d / "facts.md")
html = '<!DOCTYPE html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n' + STYLE + "\n</head>\n<body>\n" + "\n\n".join(pro) + "\n</body>\n</html>\n"
(d / "slides.html").write_text(html)
print(d)

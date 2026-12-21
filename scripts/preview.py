"""Aperçu vidéo d'un carrousel : les slides défilent comme quand on swipe sur Instagram.

Usage :
    python scripts/preview.py posts/<slug> [--hold 2.5] [--swipe 0.35]

Lit export/01.jpg, 02.jpg… (lancer render.py avant) et écrit export/preview.mp4
(1080 × 1350, H.264, sans son). C'est l'aperçu à montrer à chaque validation, avec la couverture
et la légende : il fait voir le rythme du carrousel tel qu'un lecteur le vit.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def build(post: Path, hold: float, swipe: float) -> Path:
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg absent : installer ffmpeg (apt-get install -y ffmpeg).")
    slides = sorted((post / "export").glob("[0-9][0-9].jpg"))
    if not slides:
        raise SystemExit(f"Aucune slide dans {post / 'export'} : lancer render.py d'abord.")
    out = post / "export" / "preview.mp4"

    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for s in slides:
        # chaque image dure le temps affiché plus le temps du swipe qui la recouvre
        cmd += ["-loop", "1", "-t", f"{hold + swipe:.3f}", "-i", str(s)]

    parts = [f"[{i}:v]scale=1080:1350,setsar=1,fps=30,format=yuv420p[v{i}]" for i in range(len(slides))]
    last = "v0"
    for i in range(1, len(slides)):
        offset = i * hold  # début du swipe vers la slide i
        tag = f"x{i}"
        parts.append(f"[{last}][v{i}]xfade=transition=slideleft:duration={swipe}:offset={offset:.3f}[{tag}]")
        last = tag
    cmd += ["-filter_complex", ";".join(parts), "-map", f"[{last}]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("post_dir")
    ap.add_argument("--hold", type=float, default=2.5, help="secondes par slide (défaut 2,5)")
    ap.add_argument("--swipe", type=float, default=0.35, help="durée du glissement (défaut 0,35 s)")
    a = ap.parse_args()
    out = build(Path(a.post_dir), a.hold, a.swipe)
    n = len(list((Path(a.post_dir) / "export").glob("[0-9][0-9].jpg")))
    print(f"Aperçu : {out} ({n} slides, environ {n * a.hold + a.swipe:.0f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

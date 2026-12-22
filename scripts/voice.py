"""Voix clonée des Reels, avec ElevenLabs (Eleven v4).

Usage :
    python scripts/voice.py <texte.txt> --out posts/<slug>/export/voix.mp3

Écrit le MP3 et, à côté, <nom>.json : le début et la fin de chaque mot, pour les sous-titres.

- .env : ELEVENLABS_API_KEY et ELEVENLABS_VOICE_ID (la voix « Lucas », créée à la main sur elevenlabs.io).
- L'enregistrement de la voix ne va jamais dans ce dépôt, qui est public. L'audio généré n'y va que sous
  posts/<slug>/export/ (ignoré par git).
- Ton : balises entre crochets et en anglais, placées là où le ton change, par exemple [curious] ou [laughs].
- À la publication, un Reel avec cette voix porte l'étiquette IA (is_ai_generated=true).
Doc : https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps
"""
import argparse
import base64
import json
import os
import re
from pathlib import Path

import requests

from common import POSTS, ROOT, env

API = os.getenv("ELEVENLABS_API_BASE", "https://api.elevenlabs.io/v1")
MODEL = os.getenv("ELEVENLABS_MODEL", "eleven_v4")
STABILITY = 0.5  # point de départ, à régler à l'oreille avec l'utilisateur : plus bas = plus expressif


def speak(text):
    key = env("ELEVENLABS_API_KEY")
    try:
        r = requests.post(f"{API}/text-to-speech/{env('ELEVENLABS_VOICE_ID')}/with-timestamps",
                          params={"output_format": "mp3_44100_128"}, headers={"xi-api-key": key}, timeout=180,
                          json={"text": text, "model_id": MODEL, "voice_settings": {"stability": STABILITY}})
    except requests.RequestException as e:
        raise SystemExit(f"ElevenLabs injoignable : {str(e).replace(key, '***')}")
    if r.status_code >= 400:
        raise SystemExit(f"ElevenLabs HTTP {r.status_code} : {r.text[:500].replace(key, '***')}")
    return r.json()


def words(alignment):
    """Regroupe les lettres en mots, sans les balises de ton."""
    chars = alignment["characters"]
    starts = alignment["character_start_times_seconds"]
    ends = alignment["character_end_times_seconds"]
    text = re.sub(r"\[[^\]]*\]", lambda m: " " * len(m.group()), "".join(chars))
    if len(text) != len(chars):
        raise SystemExit("Minutage inattendu : une entrée contient plusieurs caractères.")
    return [{"word": m.group(), "start": starts[m.start()], "end": ends[m.end() - 1]}
            for m in re.finditer(r"\S+", text)]


def check_out(out):
    out = Path(out).resolve()
    if out.is_relative_to(ROOT):
        parts = out.relative_to(POSTS).parts if out.is_relative_to(POSTS) else ()
        if len(parts) < 3 or parts[1] != "export":
            raise SystemExit("Refusé : dans le dépôt, l'audio va dans posts/<slug>/export/ (ignoré par git).")
    if out.suffix != ".mp3":
        raise SystemExit("Le fichier de sortie doit finir par .mp3.")
    return out


def main():
    ap = argparse.ArgumentParser(description="Voix clonée des Reels (ElevenLabs)")
    ap.add_argument("text")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    out = check_out(a.out)
    text = Path(a.text).read_text(encoding="utf-8").strip()
    if not text:
        raise SystemExit("Texte vide.")
    result = speak(text)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(base64.b64decode(result["audio_base64"]))
    timed = words(result["alignment"]) if result.get("alignment") else []
    if timed:
        out.with_suffix(".json").write_text(json.dumps(timed, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{out} : {len(text)} caractères, {len(timed)} mots minutés")


if __name__ == "__main__":
    main()

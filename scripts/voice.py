"""Voix clonée des Reels, avec Mistral (Voxtral Mini TTS 3.1).

Usage :
    python scripts/voice.py create <enregistrement> --name lucas     # crée la voix, affiche son identifiant
    python scripts/voice.py say <texte.txt> --out posts/<slug>/export/voix.mp3
    python scripts/voice.py say <texte.txt> --ref <enregistrement> --out ...   # sans enregistrer la voix
    python scripts/voice.py delete <voice_id>

- .env : MISTRAL_API_KEY, puis MISTRAL_VOICE_ID (l'identifiant donné par `create`).
- Mistral accepte 30 s de référence au plus : le script garde les 29 premières secondes.
- Le dépôt est public : le script refuse un enregistrement de voix placé dans le dépôt, et n'écrit
  l'audio généré dans le dépôt que sous posts/<slug>/export/ (ignoré par git).
- Ton : balises devant une phrase courte, [emotion=surprised], [emotion=curious], [emotion=excited],
  [emotion=amused]..., [pace=fast]. Liste : https://docs.mistral.ai/studio/audio/text-to-speech/emotion-tags
- Chaque audio porte le marquage « généré par IA » de Mistral. À la publication, un Reel avec cette voix
  doit aussi porter l'étiquette IA (is_ai_generated=true).
Doc : https://docs.mistral.ai/studio/audio/text-to-speech/voice-cloning
"""
import argparse
import base64
import json
import os
import subprocess
import tempfile
from pathlib import Path

import requests

from common import POSTS, ROOT, env

API = os.getenv("MISTRAL_API_BASE", "https://api.mistral.ai/v1")
MODEL = os.getenv("MISTRAL_TTS_MODEL", "voxtral-mini-tts-3-1")
EXPRESSIVENESS = 3  # réglage validé par l'utilisateur le 22/12/2026 (défaut de Mistral : 2, maximum 4)
MAX_REF_SECONDS = 29  # le MP3 ajoute quelques centièmes : on reste sous la limite de 30 s


def call(method, path, body=None):
    key = env("MISTRAL_API_KEY")
    try:
        r = requests.request(method, f"{API}{path}", json=body, timeout=180,
                             headers={"Authorization": f"Bearer {key}"})
    except requests.RequestException as e:
        raise SystemExit(f"Mistral injoignable : {str(e).replace(key, '***')}")
    if r.status_code >= 400:
        raise SystemExit(f"Mistral HTTP {r.status_code} : {r.text[:500].replace(key, '***')}")
    return r.json() if r.content else {}


def speak(body):
    """Audio lu en flux, comme le mode « Realtime » de la console avec lequel la voix a été validée."""
    key = env("MISTRAL_API_KEY")
    audio = b""
    try:
        with requests.post(f"{API}/audio/speech", json={**body, "stream": True}, timeout=180, stream=True,
                           headers={"Authorization": f"Bearer {key}"}) as r:
            if r.status_code >= 400:
                raise SystemExit(f"Mistral HTTP {r.status_code} : {r.text[:500].replace(key, '***')}")
            for line in r.iter_lines(decode_unicode=True):
                if line and line.startswith("data:") and line[5:].strip() != "[DONE]":
                    event = json.loads(line[5:])
                    if event.get("type") == "speech.audio.delta":
                        audio += base64.b64decode(event["audio_data"])
    except requests.RequestException as e:
        raise SystemExit(f"Mistral injoignable : {str(e).replace(key, '***')}")
    if not audio:
        raise SystemExit("Mistral n'a renvoyé aucun audio.")
    return audio


def sample_b64(path):
    """Enregistrement (m4a, wav, mp3...) converti en MP3 mono, 29 s au plus, en base64."""
    path = Path(path).resolve()
    if not path.is_file():
        raise SystemExit(f"Enregistrement introuvable : {path}")
    if path.is_relative_to(ROOT):
        raise SystemExit("Refusé : ce dépôt est public. Range l'enregistrement de ta voix ailleurs.")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "ref.mp3"
        p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-t", str(MAX_REF_SECONDS),
                            "-ac", "1", "-b:a", "192k", str(out)], capture_output=True, text=True)
        if p.returncode:
            raise SystemExit(f"Conversion impossible : {p.stderr[:300]}")
        return base64.b64encode(out.read_bytes()).decode()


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
    ap = argparse.ArgumentParser(description="Voix clonée des Reels (Mistral)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create")
    c.add_argument("sample")
    c.add_argument("--name", required=True)
    s = sub.add_parser("say")
    s.add_argument("text")
    s.add_argument("--out", required=True)
    s.add_argument("--ref", help="enregistrement de référence, au lieu de MISTRAL_VOICE_ID")
    d = sub.add_parser("delete")
    d.add_argument("voice_id")
    a = ap.parse_args()

    if a.cmd == "create":
        voice = call("POST", "/audio/voices", {
            "name": a.name, "sample_audio": sample_b64(a.sample), "sample_filename": "ref.mp3",
            "languages": ["fr"], "retention_notice": 1})  # effacée 1 jour après une suppression, au lieu de 30
        print(f"Voix créée. À mettre dans .env : MISTRAL_VOICE_ID={voice['id']}")
    elif a.cmd == "say":
        out = check_out(a.out)
        text = Path(a.text).read_text(encoding="utf-8").strip()
        if not text:
            raise SystemExit("Texte vide.")
        body = {"model": MODEL, "input": text, "language": "fr",
                "response_format": "mp3", "watermarking": True, "expressiveness": EXPRESSIVENESS}
        if a.ref:
            body["ref_audio"] = sample_b64(a.ref)
        else:
            body["voice_id"] = env("MISTRAL_VOICE_ID")
        audio = speak(body)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(audio)
        print(f"{out} : {len(text)} caractères, environ {len(text) * 13 / 1e6:.3f} $")
    else:
        call("DELETE", f"/audio/voices/{a.voice_id}")
        print("Voix supprimée : inutilisable tout de suite, effacée par Mistral après son délai de conservation.")


if __name__ == "__main__":
    main()

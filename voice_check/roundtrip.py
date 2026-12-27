"""Round-trip speech check: text -> TTS -> Saaras -> character error rate per line."""

import argparse
import base64
import hashlib
import itertools
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

OUT = Path("out")
STT_MODEL = "saaras:v4"


def expand(pattern):
    """'{a|b} c' -> ['a c', 'b c']: every reading we accept as correct."""
    parts = [p.split("|") for p in re.split(r"[{}]", pattern)]
    return ["".join(choice) for choice in itertools.product(*parts)]


def normalise(text):
    """Remove differences that are only spelling, so CER counts what was said."""
    text = unicodedata.normalize("NFD", text.lower())
    text = text.replace("\u093c", "")  # nukta: ज़ and ज
    text = text.replace("\u0901", "\u0902")  # chandrabindu and anusvara: पाँच and पांच
    text = text.replace("छः", "छह")  # two spellings of six
    # Keep letters, vowel signs and digits. Drop spaces, punctuation and joiners.
    return "".join(c for c in text if unicodedata.category(c)[0] in "LMN")


def edit_distance(a, b):
    row = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        previous, row[0] = row[0], i
        for j, cb in enumerate(b, 1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (ca != cb))
    return row[-1]


def best_match(accepted, heard):
    """Return (CER, reading) for the accepted reading closest to the transcript."""
    heard = normalise(heard)
    scored = []
    for reading in accepted:
        expected = normalise(reading)
        scored.append((edit_distance(expected, heard) / len(expected), reading))
    return min(scored)


def speak(client, line, model, speaker):
    """Return the path of the spoken clip. Clips are cached, so reruns are free."""
    key = json.dumps([model, speaker, line["lang"], line["text"]])
    path = OUT / f"{line['id']}-{hashlib.sha256(key.encode()).hexdigest()[:10]}.wav"
    if not path.exists():
        options = {"speaker": speaker} if speaker else {}
        reply = client.text_to_speech.convert(
            text=line["text"], language_code=line["lang"], model=model, **options
        )
        path.write_bytes(base64.b64decode(reply.audios[0]))
    return path


def listen(client, clip, lang):
    """Return the transcript. Verbatim mode keeps spoken numbers as words."""
    cache = clip.with_suffix(".txt")
    if not cache.exists():
        with clip.open("rb") as audio:
            reply = client.speech_to_text.transcribe(
                file=(clip.name, audio, "audio/wav"),
                model=STT_MODEL,
                mode="verbatim",
                language_code=lang,
            )
        cache.write_text(reply.transcript, encoding="utf-8")
    return cache.read_text(encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lines", type=Path, default=Path("lines_hi.jsonl"))
    args = parser.parse_args()

    load_dotenv()
    key = os.environ.get("SARVAM_API_KEY")
    if not key:
        sys.exit("Set SARVAM_API_KEY in .env first (see .env.example).")
    model = os.environ.get("TTS_MODEL") or "bulbul:v3"
    speaker = os.environ.get("TTS_SPEAKER")
    label = os.environ.get("TTS_LABEL") or "baseline"  # safe to publish, unlike the model ID

    client = SarvamAI(api_subscription_key=key)
    OUT.mkdir(exist_ok=True)
    lines = [json.loads(row) for row in args.lines.read_text(encoding="utf-8").splitlines() if row]
    results, failed = [], 0

    for line in lines:
        try:
            clip = speak(client, line, model, speaker)
            heard = listen(client, clip, line["lang"])
        except ApiError as error:
            failed += 1
            print(f"{line['id']}  API error {error.status_code}: {error.body}", file=sys.stderr)
            continue
        cer, expected = best_match(expand(line["spoken"]), heard)
        results.append(
            {**line, "voice": label, "expected": expected, "heard": heard, "cer": round(cer, 4), "clip": clip.name}
        )
        print(f"{line['id']}  CER {cer:6.1%}  {line['category']}")
        if cer:
            print(f"    expected: {expected}\n    heard:    {heard}")

    if results:
        report = OUT / f"results-{label}.json"
        report.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        mean = sum(r["cer"] for r in results) / len(results)
        print(f"\nMean CER {mean:.1%} over {len(results)} lines. Saved to {report}")
    if failed:
        sys.exit(f"{failed} of {len(lines)} lines failed.")


if __name__ == "__main__":
    main()

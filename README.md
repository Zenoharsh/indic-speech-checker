# Indian-language speech checker

Reads hard text aloud with Sarvam text-to-speech, has Saaras write down what it hears, and scores the difference.

## Run it

1. `python -m venv .venv`, then activate it: `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your [Sarvam API key](https://indus.sarvam.ai/key-management)
4. `python roundtrip.py`

Clips, transcripts and results are saved in `out/`. Reruns reuse them, so they cost no credits. Delete `out/` to start fresh.

## How a line is scored

Each line in `lines_hi.jsonl` has the `text` sent to the voice and the `spoken` form expected back. `{a|b}` lists readings that are all correct. The score is the character error rate (CER) against the closest one. Spaces, punctuation, nukta, and chandrabindu versus anusvara are ignored.

A mismatch can come from the voice or from the listener, so play the clip before calling it a voice error.

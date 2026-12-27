# अपने शब्द (Apne Shabd)

Adults learn to read from sentences they have spoken themselves, in Hindi and Marathi.

India's literacy rate is 81.1% (PLFS 2025), so nearly one person in five still can't read. Many reading apps are made for children and start with letters. Apne Shabd starts with something the learner already knows: what they did today.

## A lesson

1. The learner says a sentence, like "आज मैंने आलू के पराठे बनाए". It appears on the page in large letters.
2. The app reads it back and lights up each word.
3. The learner reads it aloud. Words that weren't heard correctly are marked, and the app says them again.
4. The learner reads a new sentence made from words they know. They can't recite this one from memory.
5. Their own sentence goes into a book they can print.

The app speaks every instruction, so nobody has to read to use it. Tapping a word says it.

Learners who don't know what to say can start from an example sentence. Hindi speakers can use the same lessons to learn Marathi: they hear a sentence and its Hindi meaning, then read it aloud.

This follows the [Language Experience Approach](https://www.cal.org/caela/esl_resources/digests/LEA.html), an established way to teach adults to read from their own spoken words.

## How it uses Sarvam

| Product | What it does here |
| --- | --- |
| Saaras v4 (speech to text) | Writes the learner's sentence, hears them read, and times each word for the highlight |
| Bulbul v3 (text to speech) | Speaks sentences, single words and instructions |
| Sarvam 105B | Writes a new sentence from the words the learner knows |
| Mayura (translation) | Gives the Hindi meaning of Marathi examples |
| Transliteration | Puts English words such as "meeting" into Devanagari |

The code checks every sentence from Sarvam 105B before showing it: at most one word may be new. If three attempts fail, the learner gets their own words in a different order.

## Run it

You need Python 3.10 or later and a [Sarvam API key](https://dashboard.sarvam.ai).

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Put your key in `.env`, then start the app and open http://localhost:8000:

```powershell
uvicorn app:app --reload
```

Run the tests, which don't use your key:

```powershell
pip install pytest httpx
python -m pytest
```

## Put it online

Import the repository at [vercel.com/new](https://vercel.com/new) and add `SARVAM_API_KEY` as an environment variable. No other settings are needed.

## Privacy

Recordings go to Sarvam AI to be turned into text. This app doesn't store them. The learner's book and word list stay in their browser.

## Limits

- Saaras may correct a small slip instead of writing what was said, so a misread word can be marked right.
- The daily limit in `.env` is counted separately by each running copy of the server.

The `voice_check` folder holds an earlier tool that checks whether Bulbul reads numbers, dates and names correctly.

The Mukta font is by Ek Type, under the [Open Font License](public/fonts/LICENSE.txt).

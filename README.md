# अपने शब्द (Apne Shabd)

Adults learn to read from sentences they have spoken themselves, in 10 Indian languages: Hindi, Bengali, Marathi, Telugu, Tamil, Gujarati, Kannada, Odia, Malayalam and Punjabi.

India's literacy rate is 81.1% (PLFS 2025), so nearly one person in five still can't read. Many reading apps are made for children and start with letters. Apne Shabd starts with something the learner already knows: what they did today.

**[Try it](https://apne-shabd.vercel.app/)**. To see a whole lesson without a microphone, press "Watch a sample lesson". A computer voice plays the learner, and its speech goes through the same checks as a person's.

![Four screens: the start screen in Hindi, the language picker saying each name aloud, a Tamil reading with one missed word, and a finished Bengali lesson with a red stamp](docs/screens.png)

## A lesson

1. The learner says a sentence, like "आज मैंने आलू के पराठे बनाए". It appears on the page in large letters.
2. The app reads it back and lights up each word.
3. The learner reads it aloud. Words that weren't heard correctly are marked, and the app says them again.
4. The learner reads a new sentence made from words they know. They can't recite this one from memory.
5. Their own sentence goes into a book they can print.

The app remembers every word a learner misses, and Sarvam 105B brings it back in later sentences. A word counts as learned after they read it correctly, on the first try, in two new sentences. The book shows which words they can read and which ones still need practice.

The app speaks every instruction, so nobody has to read to use it. Tapping a word says it.

Learners who don't know what to say can tap a picture, such as tea or a house, and learn a sentence about it. Hindi speakers can use the same lessons to learn Marathi: they hear a sentence and its Hindi meaning, then read it aloud.

They can also photograph a sign on a shop, bus or street, and learn the words on it. If the photo has no words, such as a photo of a stove, the app writes a sentence about what it shows.

This follows the [Language Experience Approach](https://www.cal.org/caela/esl_resources/digests/LEA.html), an established way to teach adults to read from their own spoken words.

## Designed for older learners

- **Languages that say their own names.** Someone who can't read can't pick a language from a list. When the list opens, each language says its name in turn and lights up, so the learner taps the one they understand. A phone set to one of the 10 languages starts in it.
- **One place to look, one place to press.** The words are on white paper at the top. The next step is always the big button at the bottom. Google's [research on Material 3 Expressive](https://design.google/library/expressive-material-design-google-research) found that people spot a larger, contrasting button faster.
- **Voice and pictures before text.** [Studies of people who can't read](https://journals.sagepub.com/doi/full/10.1177/21582440231172741) recommend spoken guidance, drawings and few words.
- **Recording that is hard to get wrong.** Two notes say the app is listening, bars move with the voice, and recording ends by itself after a pause.
- **Marks that don't depend on colour.** A tick or a speaker sits below each word, clear of the vowel signs.
- **Room for large text and small phones.** Buttons are at least 48 pixels tall, and the lesson works at 360 pixels wide, on its side, and with text enlarged by a third.

## How it uses Sarvam

| Product | What it does here |
| --- | --- |
| Dictate | Turns what the learner says into their first sentence, without "umm" and false starts |
| Saaras v4 (speech to text) | Hears them read, slips included, and times each word for the highlight |
| Bulbul v3 (text to speech) | Speaks sentences, single words and instructions |
| Sarvam 105B | Writes new sentences from the words the learner knows, and brings back the ones they missed |
| Sarvam Prism | Judges each new sentence before the learner sees it: is it correct, natural and polite? |
| Mayura (translation) | Gives the Hindi meaning of Marathi examples |
| Document AI (Sarvam Vision) | Reads the words on a photographed sign |
| Token Factory (Gemma 4) | Says what is in a photo that has no words, so Sarvam 105B can write a sentence about it |
| Transliteration | Puts English words such as "meeting" into the learner's script |

Every sentence from Sarvam 105B is checked twice before it is shown. The code allows only the learner's script and, except in photo lessons, at most one new word. Then Prism gives the chance that the sentence is fit to teach, and anything under 50% is dropped. If none passes, the learner gets their own words in a different order.

Dictate writes numbers as digits, which can't be checked when read aloud, so sentences with numbers go to Saaras instead. If Dictate, Prism or Gemma is unavailable, the lesson carries on without it.

## How well it checks reading

The [accuracy test](https://apne-shabd.vercel.app/accuracy.html) has 20 Hindi sentences, and 10 of them have one word changed on purpose. It counts how many of those changes the app marks, and how many correct words it marks by mistake. You can read the sentences yourself or use a computer voice.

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

Recordings and photos go to Sarvam AI to be turned into text. Photos are made smaller first, which also removes their location. This app doesn't store either, but Sarvam [keeps documents for 45 days](https://docs.sarvam.ai/doc-ai/resources/data-retention) by default. The learner's book and word list stay in their browser.

## Limits

- The app's text was written with AI. People have tried the Hindi lessons, but no native speaker has checked the other nine languages yet. To fix a line, edit `public/languages.js`.
- Photo lessons leave out numbers and use up to seven words. The app can misread a photo, so don't use it for medicine labels or anything where a mistake could hurt someone.
- Saaras may correct a small slip instead of writing what was said, so a misread word can be marked right.
- The daily limit in `.env` is counted separately by each running copy of the server.

The `voice_check` folder holds an earlier tool that checks whether Bulbul reads numbers, dates and names correctly.

The Mukta and Anek fonts are by Ek Type, under the [Open Font License](public/fonts/LICENSE.txt).

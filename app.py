"""Apne Shabd: adults learn to read from sentences they have spoken themselves."""

import base64
import io
import json
import logging
import os
import random
import re
import threading
import time
import wave
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

from scoring import check_reading, in_block, normalise, split_words, uses_known_words

load_dotenv()
log = logging.getLogger("apne-shabd")

STT_MODEL = "saaras:v4"
CHAT_MODEL = "sarvam-105b-conversations"
JUDGE_MODEL = "sarvam-prism"
SEEING_MODEL = "gemma4"  # an open model on Sarvam's Token Factory that can look at photos
TRANSLATE_MODEL = "mayura:v1"
TTS_MODEL = "bulbul:v3"
TTS_SPEAKER = "priya"
LEARNER_SPEAKER = "shubh"  # plays the learner in the sample lesson
DAILY_LIMIT = int(os.environ.get("DAILY_LIMIT") or 1500)
MAX_AUDIO_BYTES = 2_000_000
MAX_WORDS = 14
MAX_PHOTO_BYTES = 4_000_000  # Vercel accepts requests of up to 4.5 MB
PHOTO_WORDS = 7
PHOTO_WAIT = 40  # seconds to wait for Document AI
GOOD_ENOUGH = 0.5  # how sure Prism must be that a sentence is fit to teach

Language = Literal["hi-IN", "bn-IN", "te-IN", "mr-IN", "ta-IN", "gu-IN", "kn-IN", "ml-IN", "pa-IN", "od-IN"]
# Each language's name, its script, and where that script starts in Unicode.
LANGUAGES = {
    "hi-IN": ("Hindi", "Devanagari", 0x0900),
    "bn-IN": ("Bengali", "Bengali", 0x0980),
    "te-IN": ("Telugu", "Telugu", 0x0C00),
    "mr-IN": ("Marathi", "Devanagari", 0x0900),
    "ta-IN": ("Tamil", "Tamil", 0x0B80),
    "gu-IN": ("Gujarati", "Gujarati", 0x0A80),
    "kn-IN": ("Kannada", "Kannada", 0x0C80),
    "ml-IN": ("Malayalam", "Malayalam", 0x0D00),
    "pa-IN": ("Punjabi", "Gurmukhi", 0x0A00),
    "od-IN": ("Odia", "Odia", 0x0B00),
}
# The lesson can go on without these answers, so their failures are caught.
UNAVAILABLE = (ApiError, httpx.HTTPError)

app = FastAPI(title="Apne Shabd")


class DailyLimit:
    """Stops one busy day from using all the credits. Counts per server process."""

    def __init__(self, limit):
        self.limit, self.day, self.used = limit, None, 0
        self.lock = threading.Lock()

    def spend(self):
        with self.lock:
            if self.day != date.today():
                self.day, self.used = date.today(), 0
            if self.used >= self.limit:
                raise HTTPException(429, "daily_limit")
            self.used += 1


daily = DailyLimit(DAILY_LIMIT)


@lru_cache(maxsize=1)
def sarvam():
    key = os.environ.get("SARVAM_API_KEY")
    if not key:
        raise HTTPException(500, "missing_key")
    return SarvamAI(api_subscription_key=key)


@app.exception_handler(ApiError)
def sarvam_failed(request: Request, error: ApiError):
    log.error("Sarvam returned %s: %s", error.status_code, error.body)
    return JSONResponse({"detail": "sarvam_error"}, status_code=502)


def transcribe(name, audio, content_type, language, **options):
    daily.spend()
    return sarvam().speech_to_text.transcribe(
        file=(name, audio, content_type),
        model=STT_MODEL,
        mode="verbatim",  # keeps slips and spoken numbers as they were said
        language_code=language,
        **options,
    )


def in_own_script(text, language):
    """Saaras can write English words in English letters. Learners need one script."""
    if not re.search("[a-zA-Z]", text):
        return text
    daily.spend()
    reply = sarvam().text.transliterate(
        input=text, source_language_code="en-IN", target_language_code=language
    )
    return reply.transliterated_text


def recording(upload: UploadFile):
    """A recording from the browser, as the name, sound and type that Sarvam needs."""
    audio = upload.file.read(MAX_AUDIO_BYTES + 1)
    if len(audio) > MAX_AUDIO_BYTES:
        raise HTTPException(413, "too_long")
    # Browsers send "audio/webm;codecs=opus". Saaras needs only the first part.
    content_type = (upload.content_type or "audio/webm").split(";")[0]
    kind = next((k for k in ("mp4", "wav") if k in content_type), "webm")
    return f"speech.{kind}", audio, content_type


def hear(sound, language):
    """Exactly what was said, slips included."""
    reply = transcribe(*sound, language)
    return in_own_script(reply.transcript.strip(), language)


def tidy(sound, language):
    """What the learner said, without "umm" and false starts, or None if Dictate can't give that."""
    daily.spend()
    try:
        reply = sarvam().dictate.transcribe(
            file=sound,
            language_code="or-IN" if language == "od-IN" else language,
            mode="transcribe",  # English words in the learner's script
            style={"preset": "clean"},
            request_options={"timeout_in_seconds": 15, "max_retries": 0},
        )
    except UNAVAILABLE as error:
        log.warning("Dictate failed: %s", error)
        return None
    # Dictate writes numbers as digits. Saaras writes them as words, which can be read aloud and checked.
    if reply.degraded or re.search(r"[\da-zA-Z]", reply.text):
        return None
    return reply.text


@app.post("/api/dictate")
def dictate(audio: UploadFile = File(), language: Language = Form("hi-IN")):
    """Turn what the learner said into the words of their lesson."""
    sound = recording(audio)
    text = tidy(sound, language)
    words = split_words(hear(sound, language) if text is None else text)
    if not words:
        raise HTTPException(422, "nothing_heard")
    if len(words) > MAX_WORDS:
        raise HTTPException(422, "too_long")
    return {"words": words}


@app.post("/api/check")
def check(
    audio: UploadFile = File(), words: str = Form(max_length=1000), language: Language = Form("hi-IN")
):
    """Compare what the learner read aloud with the words on screen."""
    try:
        expected = json.loads(words)
        valid = 0 < len(expected) <= MAX_WORDS and all(normalise(w) for w in expected)
    except (TypeError, ValueError, AttributeError):
        valid = False
    if not valid:
        raise HTTPException(422, "bad_words")
    heard = hear(recording(audio), language)
    if not normalise(heard):
        raise HTTPException(422, "nothing_heard")
    return {"heard": heard, "correct": check_reading(expected, heard)}


def even_timings(words, seconds):
    """Fallback: share the clip between words by their length."""
    total = sum(len(normalise(w)) + 1 for w in words)
    timings, at = [], 0.0
    for word in words:
        end = at + seconds * (len(normalise(word)) + 1) / total
        timings.append([round(at, 3), round(end, 3)])
        at = end
    return timings


def word_timings(words, wav, language):
    """Ask Saaras when each word is spoken, so the page can light it up."""
    with wave.open(io.BytesIO(wav)) as clip:
        fallback = even_timings(words, clip.getnframes() / clip.getframerate())
    if len(words) == 1:
        return fallback
    try:
        reply = transcribe("voice.wav", wav, "audio/wav", language, timestamp_granularity="word")
    except ApiError as error:
        log.warning("No word timings: %s", error.status_code)
        return fallback
    timed = reply.words or []
    if len(timed) != len(words) or any(w.start is None or w.end is None for w in timed):
        return fallback
    return [[w.start, w.end] for w in timed]


@lru_cache(maxsize=300)
def spoken(text, language, timed, learner):
    daily.spend()
    reply = sarvam().text_to_speech.convert(
        text=text,
        language_code=language,
        model=TTS_MODEL,
        speaker=LEARNER_SPEAKER if learner else TTS_SPEAKER,
        pace=1.0 if learner else 0.8,
    )
    timings = word_timings(split_words(text), base64.b64decode(reply.audios[0]), language) if timed else []
    return {"audio": reply.audios[0], "timings": timings}


class Speak(BaseModel):
    text: str = Field(min_length=1, max_length=300)
    language: Language = "hi-IN"
    timed: bool = False
    learner: bool = False


@app.post("/api/speak")
def speak(body: Speak):
    if not normalise(body.text):
        raise HTTPException(422, "bad_words")
    return spoken(body.text, body.language, body.timed, body.learner)


class Meaning(BaseModel):
    text: str = Field(min_length=1, max_length=300)


@lru_cache(maxsize=300)
def in_hindi(text):
    daily.spend()
    reply = sarvam().text.translate(
        input=text, source_language_code="mr-IN", target_language_code="hi-IN", model=TRANSLATE_MODEL
    )
    return reply.translated_text


@app.post("/api/meaning")
def meaning(body: Meaning):
    """What a Marathi sentence means, for Hindi speakers who are learning Marathi."""
    return {"text": in_hindi(body.text)}


class Next(BaseModel):
    words: list[str] = Field(min_length=1, max_length=MAX_WORDS)
    known: list[str] = Field(default=[], max_length=300)
    practice: list[str] = Field(default=[], max_length=3)  # words the learner has missed
    language: Language = "hi-IN"


PROMPT = """Write 4 different short {language} sentences for an adult who is learning to read.
Each must be something a person would really say, and must be grammatical.
Use only words from this list, exactly as they are written: {words}
Each sentence may add at most one very common word that is not in the list.
{practice}Use 3 to 7 words, in the {script} script. Each must say something different from this sentence, not a shorter version of it: {current}
Reply with one sentence per line and nothing else."""


def written(prompt, language):
    """Ask Sarvam 105B for sentences. Returns those in the right script, as lists of words."""
    daily.spend()
    reply = sarvam().chat.completions(
        model=CHAT_MODEL, messages=[{"role": "user", "content": prompt}], temperature=0.8, max_tokens=400
    )
    sentences = []
    for line in (reply.choices[0].message.content or "").splitlines():
        line = re.sub(r"^[\d\s.)*-]+", "", line)  # "1. " or "- "
        words = split_words(line)
        if 3 <= len(words) <= 8 and all(in_block(w, LANGUAGES[language][2]) for w in words):
            sentences.append(words)
    return sentences


def fit_to_teach(sentences, language):
    """Ask Sarvam Prism which sentences are good enough to show, best first."""
    if not sentences:
        return []
    name = LANGUAGES[language][0]
    questions = {
        f"s{i}": {
            "type": "noul",
            "instructions": f"Is sentence s{i} good {name} to teach an adult who is learning to read?",
            "criteria": {
                "true": f"Correct, natural {name} that makes sense and that people would say",
                "false": "Is unfinished, has a grammar mistake, makes no sense, or is rude or unsafe",
            },
        }
        for i in range(len(sentences))
    }
    daily.spend()
    try:
        reply = sarvam().decisions.create(
            model=JUDGE_MODEL,
            state={"language": name, "sentences": {f"s{i}": " ".join(s) for i, s in enumerate(sentences)}},
            questions=questions,
            request_options={"timeout_in_seconds": 8, "max_retries": 0},
        )
        chance = [reply.answers[f"s{i}"].noul for i in range(len(sentences))]
    except (*UNAVAILABLE, KeyError) as error:
        log.warning("Prism failed: %s", error)
        return sentences
    log.info("Prism scores: %s", chance)  # for choosing GOOD_ENOUGH
    ranked = sorted(zip(chance, sentences), key=lambda pair: -pair[0])
    return [sentence for sure, sentence in ranked if sure >= GOOD_ENOUGH]


def new_sentence(body: Next):
    """A fresh sentence the learner can read, with a missed word in it if possible."""
    known = list(dict.fromkeys(body.known + body.words + body.practice))
    if len(known) < 6:
        return None
    current = " ".join(body.words)
    missed = {normalise(w) for w in body.practice}

    def worth(words):
        """Has a missed word, then has a word that isn't in the sentence they just read."""
        letters = {normalise(w) for w in words}
        return bool(letters & missed), bool(letters - {normalise(w) for w in body.words})

    practice = f"Each sentence must use one of these words: {', '.join(body.practice)}\n" if missed else ""
    name, script, _ = LANGUAGES[body.language]
    prompt = PROMPT.format(language=name, script=script, words=", ".join(known), practice=practice, current=current)
    spare = None
    for _ in range(2):
        fitting = [
            words
            for words in written(prompt, body.language)
            # Not the same sentence, or just the start of it.
            if not normalise(current).startswith(normalise(" ".join(words))) and uses_known_words(" ".join(words), known)
        ]
        fitting = fit_to_teach(fitting, body.language)
        if fitting:
            best = max(fitting, key=worth)
            if not missed or worth(best)[0]:
                return best
            spare = spare or best
    return spare


@app.post("/api/next")
def next_reading(body: Next):
    """Something new to read, so the learner can't rely on memory."""
    try:
        words = new_sentence(body)
    except ApiError as error:
        log.warning("No new sentence: %s", error.status_code)
        words = None
    if words:
        return {"kind": "sentence", "words": words}
    shuffled = list(dict.fromkeys(body.words + body.practice))[:MAX_WORDS]
    for _ in range(10):
        random.shuffle(shuffled)
        if shuffled != body.words:
            break
    return {"kind": "shuffled", "words": shuffled}


def words_on_page(results, language):
    """The first few words in the learner's script, stopping at the end of a line."""
    chosen = []
    pages = [page for document in results.documents for page in document.pages or []]
    for page in pages:
        for block in sorted(page.blocks or [], key=lambda b: b.reading_order or 0):
            # Pictures come back as a written description, which isn't on the sign.
            if re.search("image|photo|chart|diagram", (block.layout_tag or "").lower()):
                continue
            text = re.sub(r"<br\s*/?>|</(?:tr|td|th|p)>", "\n", block.text or "")
            text = re.sub(r"<[^>]+>|!\[[^\]]*\]\([^)]*\)", " ", text)
            for line in re.split(r"[\n।]", text):
                # Numbers are left out: they can be said in several ways, so reading them can't be checked.
                words = [w for w in split_words(line) if in_block(w, LANGUAGES[language][2])]
                if chosen and len(chosen) + len(words) > PHOTO_WORDS:
                    return chosen
                chosen += words[:PHOTO_WORDS]
    return chosen


def read_sign(picture, language):
    """The words in a photo, read by Document AI."""
    daily.spend()
    documents = sarvam().doc_ai
    job = documents.parse(
        file=[("photo.jpg", picture, "image/jpeg")], language=language, content_type="mixed", output_format="json"
    )
    deadline = time.monotonic() + PHOTO_WAIT
    status = job.status
    while status not in ("completed", "partially_completed", "failed", "rejected"):
        if time.monotonic() > deadline:
            raise HTTPException(504, "photo_slow")
        time.sleep(1.5)
        status = documents.get_status(job_id=job.job_id).status
    if status in ("failed", "rejected"):
        log.warning("Document AI job %s", status)
        return []
    return words_on_page(documents.get_results(job_id=job.job_id), language)


LOOK = """What is the main everyday thing, animal or place in this photo?
Reply with its plain English name only, in 1 to 4 words, such as: gas stove
Reply NONE if nothing is clear, or if the photo mainly shows writing, a sign, a person, a medicine, an identity card or a private paper."""

ABOUT_IT = """Write 4 different short {language} sentences about this thing, for an adult who is learning to read: {thing}
Each must use the everyday {language} word for it, and say what it is, what it does or what it is for.
Don't say anything a photo of it might not show, such as who owns it or that it is broken.
Use 3 to 6 easy words, in the {script} script, with no numbers and no English letters.
Reply with one sentence per line and nothing else."""


def describe_photo(picture, language):
    """A sentence about the thing in a photo that has no words to read."""
    daily.spend()
    image = "data:image/jpeg;base64," + base64.b64encode(picture).decode()
    try:
        reply = sarvam().chat.completions_v2(
            model=SEEING_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [{"type": "text", "text": LOOK}, {"type": "image_url", "image_url": {"url": image}}],
                }
            ],
            temperature=0,
            max_tokens=20,
            request_options={"timeout_in_seconds": 20, "max_retries": 0},
        )
        thing = (reply.choices[0].message.content or "").strip(" .\n")
        if thing.upper() == "NONE" or not re.fullmatch("[A-Za-z' -]{2,40}", thing):
            return []
        name, script, _ = LANGUAGES[language]
        prompt = ABOUT_IT.format(language=name, script=script, thing=thing)
        sentences = fit_to_teach(written(prompt, language), language)
    except UNAVAILABLE as error:
        log.warning("Couldn't describe the photo: %s", error)
        return []
    return sentences[0] if sentences else []


@app.post("/api/photo")
def photo(image: UploadFile = File(), language: Language = Form("hi-IN")):
    """Learn the words on a sign, or a sentence about a thing that has no words on it."""
    picture = image.file.read(MAX_PHOTO_BYTES + 1)
    if len(picture) > MAX_PHOTO_BYTES or not picture.startswith(b"\xff\xd8"):  # JPEG
        raise HTTPException(422, "bad_photo")
    words = read_sign(picture, language)
    if words:
        return {"kind": "sign", "words": words}
    words = describe_photo(picture, language)
    if not words:
        raise HTTPException(422, "no_words")
    return {"kind": "thing", "words": words}


public = Path(__file__).parent / "public"
if public.is_dir() and not os.environ.get("VERCEL"):  # Vercel serves this folder itself
    app.mount("/", StaticFiles(directory=public, html=True))

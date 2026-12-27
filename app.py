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

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

from scoring import check_reading, normalise, split_words, uses_known_words

load_dotenv()
log = logging.getLogger("apne-shabd")

STT_MODEL = "saaras:v4"
CHAT_MODEL = "sarvam-105b-conversations"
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

Language = Literal["hi-IN", "mr-IN"]
LANGUAGE_NAMES = {"hi-IN": "Hindi", "mr-IN": "Marathi"}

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


def in_devanagari(text, language):
    """Saaras can write English words in English letters. Learners need one script."""
    if not re.search("[a-zA-Z]", text):
        return text
    daily.spend()
    reply = sarvam().text.transliterate(
        input=text, source_language_code="en-IN", target_language_code=language
    )
    return reply.transliterated_text


def hear(upload: UploadFile, language):
    audio = upload.file.read(MAX_AUDIO_BYTES + 1)
    if len(audio) > MAX_AUDIO_BYTES:
        raise HTTPException(413, "too_long")
    # Browsers send "audio/webm;codecs=opus". Saaras needs only the first part.
    content_type = (upload.content_type or "audio/webm").split(";")[0]
    kind = next((k for k in ("mp4", "wav") if k in content_type), "webm")
    name = f"speech.{kind}"
    reply = transcribe(name, audio, content_type, language)
    return in_devanagari(reply.transcript.strip(), language)


@app.post("/api/dictate")
def dictate(audio: UploadFile = File(), language: Language = Form("hi-IN")):
    """Turn what the learner said into the words of their lesson."""
    words = split_words(hear(audio, language))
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
    heard = hear(audio, language)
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
{practice}Use 3 to 7 words, in Devanagari. Each must say something different from this sentence, not a shorter version of it: {current}
Reply with one sentence per line and nothing else."""


def sentences_that_fit(text, known, current):
    """The sentences in a reply that this learner can read, as lists of words."""
    for line in text.splitlines():
        line = re.sub(r"^[\d\s.)*-]+", "", line)  # "1. " or "- "
        words = split_words(line)
        if (
            3 <= len(words) <= 8
            and not re.search("[a-zA-Z0-9]", line)
            and normalise(line) != normalise(current)
            and uses_known_words(line, known)
        ):
            yield words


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
    prompt = PROMPT.format(
        language=LANGUAGE_NAMES[body.language], words=", ".join(known), practice=practice, current=current
    )
    spare = None
    for _ in range(2):
        daily.spend()
        reply = sarvam().chat.completions(
            model=CHAT_MODEL, messages=[{"role": "user", "content": prompt}], temperature=0.8, max_tokens=300
        )
        fitting = list(sentences_that_fit(reply.choices[0].message.content or "", known, current))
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


def words_on_page(results):
    """The first few words in Devanagari, stopping at the end of a line."""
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
                words = [w for w in split_words(line) if re.fullmatch("[\u0900-\u0963\u0971-\u097f\u200c\u200d-]+", w)]
                if chosen and len(chosen) + len(words) > PHOTO_WORDS:
                    return chosen
                chosen += words[:PHOTO_WORDS]
    return chosen


@app.post("/api/photo")
def photo(image: UploadFile = File(), language: Language = Form("hi-IN")):
    """Read a photo of a sign with Document AI, so the learner can learn its words."""
    picture = image.file.read(MAX_PHOTO_BYTES + 1)
    if len(picture) > MAX_PHOTO_BYTES or not picture.startswith(b"\xff\xd8"):  # JPEG
        raise HTTPException(422, "bad_photo")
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
        raise HTTPException(422, "no_words")
    words = words_on_page(documents.get_results(job_id=job.job_id))
    if not words:
        raise HTTPException(422, "no_words")
    return {"words": words}


public = Path(__file__).parent / "public"
if public.is_dir() and not os.environ.get("VERCEL"):  # Vercel serves this folder itself
    app.mount("/", StaticFiles(directory=public, html=True))

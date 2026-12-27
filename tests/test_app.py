import pytest
from fastapi.testclient import TestClient

import app as server
from tests.fake_sarvam import LINE, FakeSarvam, words

web = TestClient(server.app)
CLIP = {"audio": ("speech", b"sound", "audio/webm;codecs=opus")}


@pytest.fixture
def use(monkeypatch):
    def start(**answers):
        fake = FakeSarvam(**answers)
        monkeypatch.setattr(server, "sarvam", lambda: fake)
        monkeypatch.setattr(server, "daily", server.DailyLimit(100))
        server.spoken.cache_clear()
        return fake

    return start


def test_dictate_returns_words(use):
    fake = use(heard=[LINE + "।"])
    assert web.post("/api/dictate", files=CLIP).json() == {"words": LINE.split()}
    assert fake.calls[0][1]["file"] == ("speech.webm", b"sound", "audio/webm")
    assert fake.calls[0][1]["mode"] == "verbatim"


def test_dictate_writes_english_words_in_devanagari(use):
    use(heard=["आज meeting थी"])
    assert web.post("/api/dictate", files=CLIP).json()["words"] == ["आज", "मीटिंग", "थी"]


@pytest.mark.parametrize("heard, problem", [("", "nothing_heard"), ("क " * 15, "too_long")])
def test_dictate_problems(use, heard, problem):
    use(heard=[heard])
    assert web.post("/api/dictate", files=CLIP).json() == {"detail": problem}


def test_check_marks_the_wrong_word(use):
    use(heard=["आज मैंने आलू के पकौड़े बनाए"])
    reply = web.post("/api/check", files=CLIP, data={"words": words()}).json()
    assert reply["correct"] == [True, True, True, True, False, True]


@pytest.mark.parametrize("bad", ["", "nope", "[]", "5", "[1]", '["।"]'])
def test_check_rejects_bad_words(use, bad):
    use(heard=[LINE])
    assert web.post("/api/check", files=CLIP, data={"words": bad}).status_code == 422


def test_speak_is_cached_and_timed(use):
    fake = use()
    body = {"text": LINE, "timed": True}
    first = web.post("/api/speak", json=body).json()
    assert len(first["timings"]) == 6
    assert web.post("/api/speak", json=body).json() == first
    assert [kind for kind, _ in fake.calls] == ["speak", "hear"]


def test_meaning_is_in_hindi_and_cached(use):
    fake = use()
    server.in_hindi.cache_clear()
    for _ in range(2):
        assert web.post("/api/meaning", json={"text": "मला चहा आवडतो"}).json() == {"text": "मुझे चाय पसंद है"}
    assert len(fake.calls) == 1
    assert fake.calls[0][1]["target_language_code"] == "hi-IN"


def test_sample_learner_has_another_voice_and_can_be_checked(use):
    fake = use(heard=[LINE])
    web.post("/api/speak", json={"text": LINE, "learner": True})
    assert fake.calls[0][1]["speaker"] != server.TTS_SPEAKER
    clip = {"audio": ("speech", b"sound", "audio/wav")}
    assert all(web.post("/api/check", files=clip, data={"words": words()}).json()["correct"])
    assert fake.calls[1][1]["file"][0] == "speech.wav"


def test_next_uses_a_checked_sentence(use):
    fake = use(sentences=["1. कल बाज़ार गए थे\n2. Mother cooked", "- माँ ने आलू के पराठे बनाए।"])
    reply = web.post("/api/next", json={"words": LINE.split(), "known": ["ने"]}).json()
    assert reply == {"kind": "sentence", "words": "माँ ने आलू के पराठे बनाए".split()}
    assert len(fake.calls) == 2


def test_next_brings_back_a_missed_word(use):
    fake = use(sentences=["आज आलू के पराठे बनाए\nआज मैंने चाय बनाए"])
    body = {"words": LINE.split(), "practice": ["चाय"]}
    assert web.post("/api/next", json=body).json()["words"] == "आज मैंने चाय बनाए".split()
    assert "चाय" in fake.calls[0][1]["messages"][0]["content"]


def test_next_prefers_a_sentence_without_the_missed_word_to_none(use):
    use(sentences=["आज आलू के पराठे बनाए"])
    reply = web.post("/api/next", json={"words": LINE.split(), "practice": ["चाय"]}).json()
    assert reply == {"kind": "sentence", "words": "आज आलू के पराठे बनाए".split()}


def test_next_shuffles_missed_words_in(use):
    use()
    reply = web.post("/api/next", json={"words": ["आज", "चाय"], "practice": ["पानी"]}).json()
    assert reply["kind"] == "shuffled" and sorted(reply["words"]) == sorted(["आज", "चाय", "पानी"])


def test_next_shuffles_when_no_sentence_passes(use):
    use(sentences=["कल बाज़ार गए थे"])
    reply = web.post("/api/next", json={"words": LINE.split()}).json()
    assert reply["kind"] == "shuffled"
    assert reply["words"] != LINE.split() and sorted(reply["words"]) == sorted(LINE.split())


def test_next_prefers_more_than_a_shorter_copy(use):
    use(sentences=["मैंने आज पराठे बनाए\nमैंने आज गरम पराठे बनाए"])
    reply = web.post("/api/next", json={"words": LINE.split()}).json()
    assert reply["words"] == "मैंने आज गरम पराठे बनाए".split()


def test_daily_limit(use, monkeypatch):
    use(heard=[LINE, LINE])
    monkeypatch.setattr(server, "daily", server.DailyLimit(1))
    assert web.post("/api/dictate", files=CLIP).status_code == 200
    assert web.post("/api/dictate", files=CLIP).status_code == 429


JPEG = {"image": ("photo.jpg", b"\xff\xd8photo", "image/jpeg")}


@pytest.mark.parametrize(
    "sign, expected",
    [
        ([("headline", "सावधान!"), ("paragraph", "आगे सड़क बंद है")], "सावधान आगे सड़क बंद है"),
        ([("photograph", "एक सड़क का चित्र"), ("section-title", "शौचालय TOILET")], "शौचालय"),
        ([("table", "<table><tr><td>आटा</td><td>40 रुपये</td></tr></table>")], "आटा रुपये"),
        ([("headline", "ग्राम पंचायत कार्यालय"), ("paragraph", "सुबह दस बजे से शाम पाँच बजे तक")], "ग्राम पंचायत कार्यालय"),
    ],
)
def test_photo_gives_the_words_on_a_sign(use, monkeypatch, sign, expected):
    monkeypatch.setattr(server.time, "sleep", lambda seconds: None)
    sarvam = use(sign=sign)
    reply = web.post("/api/photo", files=JPEG, data={"language": "hi-IN"})
    assert reply.json() == {"words": expected.split()}
    assert sarvam.calls[0][1]["language"] == "hi-IN"


@pytest.mark.parametrize(
    "answers, wait, problem",
    [
        ({"sign": [("headline", "TOILET 24")]}, 40, "no_words"),
        ({"job": "failed"}, 40, "no_words"),
        ({"job": "running"}, -1, "photo_slow"),
    ],
)
def test_photo_problems(use, monkeypatch, answers, wait, problem):
    monkeypatch.setattr(server.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(server, "PHOTO_WAIT", wait)
    use(**answers)
    assert web.post("/api/photo", files=JPEG).json()["detail"] == problem


def test_photo_must_be_a_jpeg(use):
    sarvam = use()
    assert web.post("/api/photo", files={"image": ("x.jpg", b"not a photo")}).status_code == 422
    assert not sarvam.calls

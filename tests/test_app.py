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


def test_next_uses_a_checked_sentence(use):
    fake = use(sentences=["कल बाज़ार गए थे", "माँ ने आलू के पराठे बनाए।"])
    reply = web.post("/api/next", json={"words": LINE.split(), "known": ["ने"]}).json()
    assert reply == {"kind": "sentence", "words": "माँ ने आलू के पराठे बनाए".split()}
    assert len(fake.calls) == 2


def test_next_shuffles_when_no_sentence_passes(use):
    use(sentences=["कल बाज़ार गए थे"])
    reply = web.post("/api/next", json={"words": LINE.split()}).json()
    assert reply["kind"] == "shuffled"
    assert reply["words"] != LINE.split() and sorted(reply["words"]) == sorted(LINE.split())


def test_daily_limit(use, monkeypatch):
    use(heard=[LINE, LINE])
    monkeypatch.setattr(server, "daily", server.DailyLimit(1))
    assert web.post("/api/dictate", files=CLIP).status_code == 200
    assert web.post("/api/dictate", files=CLIP).status_code == 429

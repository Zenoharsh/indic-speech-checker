"""A stand-in for Sarvam, so the app can be tested without a key or credits."""

import base64
import io
import json
import wave
from types import SimpleNamespace as Obj

LINE = "आज मैंने आलू के पराठे बनाए"


def silence(seconds):
    data = io.BytesIO()
    with wave.open(data, "wb") as clip:
        clip.setnchannels(1)
        clip.setsampwidth(2)
        clip.setframerate(8000)
        clip.writeframes(b"\0\0" * int(8000 * seconds))
    return base64.b64encode(data.getvalue()).decode()


class FakeSarvam:
    def __init__(self, heard=(), sentences=("माँ ने आलू के पराठे बनाए।",), sign=(), job="completed"):
        self.heard, self.sentences, self.calls = list(heard), list(sentences), []
        self.speech_to_text = Obj(transcribe=self.transcribe)
        self.text_to_speech = Obj(convert=self.convert)
        self.text = Obj(transliterate=self.transliterate, translate=self.translate)
        self.sign, self.job = sign, job
        self.doc_ai = Obj(parse=self.parse, get_status=self.get_status, get_results=self.get_results)
        self.chat = Obj(completions=self.completions)

    def transcribe(self, **request):
        self.calls.append(("hear", request))
        if request.get("timestamp_granularity"):
            return Obj(transcript="", words=None)
        return Obj(transcript=self.heard.pop(0), words=None)

    def convert(self, **request):
        self.calls.append(("speak", request))
        return Obj(audios=[silence(0.12 * len(request["text"].split()))])

    def transliterate(self, **request):
        self.calls.append(("script", request))
        return Obj(transliterated_text=request["input"].replace("meeting", "मीटिंग"))

    def translate(self, **request):
        self.calls.append(("translate", request))
        return Obj(translated_text="मुझे चाय पसंद है")

    def parse(self, **request):
        self.calls.append(("photo", request))
        return Obj(job_id="job-1", status="pending")

    def get_status(self, job_id):
        return Obj(status=self.job)

    def get_results(self, job_id):
        blocks = [Obj(layout_tag=tag, text=text, reading_order=i) for i, (tag, text) in enumerate(self.sign)]
        return Obj(documents=[Obj(pages=[Obj(blocks=blocks[::-1])])])

    def completions(self, **request):
        self.calls.append(("write", request))
        content = self.sentences.pop(0) if len(self.sentences) > 1 else self.sentences[0]
        return Obj(choices=[Obj(message=Obj(content=content))])


def words(text=LINE):
    return json.dumps(text.split())

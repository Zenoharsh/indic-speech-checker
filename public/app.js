"use strict";

const SPEECH = {
  "hi-IN": {
    say: "आज आपने क्या किया? एक छोटी बात बोलिए।",
    example: "यह वाक्य सुनिए।",
    listen: "यह आपकी बात है। सुनिए।",
    read: "अब आप पढ़िए।",
    retry: "यह शब्द फिर से सुनिए, और दोबारा पढ़िए।",
    well: "शाबाश!",
    sentence: "अब यह नया वाक्य पढ़िए।",
    shuffled: "अब यही शब्द अलग जगह पर हैं। पढ़िए।",
    done: "शाबाश! आपने खुद पढ़ा।",
    help: "कोई बात नहीं। साथ में सुनते हैं।",
    silent: "आवाज़ नहीं आई। फिर से बोलिए।",
    long: "थोड़ी छोटी बात बोलिए।",
    trouble: "अभी कुछ गड़बड़ है। थोड़ी देर में फिर कोशिश कीजिए।",
    mic: "माइक चालू कीजिए, फिर दोबारा दबाइए।",
    start: "शुरू कीजिए", speak: "बोलिए", stop: "हो गया", readNow: "पढ़िए", next: "आगे",
    again: "फिर से बोलें", own: "अपनी बात बोलें", hear: "फिर सुनें", learn: "उदाहरण सुनें", back: "वापस", print: "छापें", wait: "रुकिए",
  },
  "mr-IN": {
    say: "आज तुम्ही काय केलं? एक छोटी गोष्ट सांगा.",
    listen: "ही तुमची गोष्ट आहे. ऐका.",
    read: "आता तुम्ही वाचा.",
    retry: "हा शब्द पुन्हा ऐका, आणि परत वाचा.",
    well: "शाब्बास!",
    sentence: "आता हे नवीन वाक्य वाचा.",
    shuffled: "आता हेच शब्द वेगळ्या जागी आहेत. वाचा.",
    done: "शाब्बास! तुम्ही स्वतः वाचलं.",
    help: "काही हरकत नाही. सोबत ऐकूया.",
    silent: "आवाज आला नाही. पुन्हा बोला.",
    long: "थोडी छोटी गोष्ट सांगा.",
    trouble: "आत्ता काहीतरी अडचण आहे. थोड्या वेळाने पुन्हा प्रयत्न करा.",
    mic: "माइक चालू करा, मग पुन्हा दाबा.",
    start: "सुरू करा", speak: "बोला", stop: "झालं", readNow: "वाचा", next: "पुढे",
    again: "पुन्हा बोला", hear: "पुन्हा ऐका", learn: "मराठी सीखें", back: "मागे", print: "छापा", wait: "थांबा",
  },
};
// Sentences to repeat, for learners who don't know what to say or are new to Marathi.
const EXAMPLES = {
  "hi-IN": [
    "मुझे चाय पसंद है", "मेरा घर पास में है", "मुझे पानी दीजिए", "आज बहुत गर्मी है", "मुझे बाज़ार जाना है",
    "यह कितने रुपये का है", "बस कितने बजे आएगी", "मेरा नाम आशा है", "आज घर पर मेहमान आए हैं", "मुझे पढ़ना सीखना है",
  ],
  "mr-IN": [
    "मला चहा आवडतो", "माझं घर जवळ आहे", "मला पाणी द्या", "आज खूप गरम आहे", "मला बाजारात जायचं आहे",
    "हे किती रुपयांना आहे", "बस किती वाजता येते", "माझं नाव आशा आहे", "आज घरी पाहुणे आले आहेत", "मला मराठी शिकायचं आहे",
  ],
};
const LONGEST_RECORDING = 25000; // Saaras takes clips of up to 30 seconds
const TRIES = 2;

const $ = (id) => document.getElementById(id);
const player = new Audio();
const clips = new Map();

const saved = JSON.parse(localStorage.getItem("apne-shabd") || "{}");
const store = { language: saved.language || "hi-IN", book: saved.book || [], known: saved.known || {}, examples: saved.examples || {} };
const save = () => localStorage.setItem("apne-shabd", JSON.stringify(store));

// example: practising a given sentence, so there is no page for the book
// step: start, say, read (own sentence), new (unseen reading), done
let state = { step: "start", words: [], tries: 0 };
let promptKey = "say";
let recording = null;
let busy = false;
let turn = 0; // changes whenever speech should stop, so old speech can't continue

// Hindi speakers learning Marathi get their instructions in Hindi.
const guideLanguage = () => (state.example ? "hi-IN" : store.language);
const text = () => SPEECH[guideLanguage()];

async function post(path, body) {
  const json = !(body instanceof FormData);
  const reply = await fetch(path, {
    method: "POST",
    headers: json ? { "Content-Type": "application/json" } : {},
    body: json ? JSON.stringify(body) : body,
  });
  const data = await reply.json().catch(() => ({}));
  if (!reply.ok) throw new Error(typeof data.detail === "string" ? data.detail : "trouble");
  return data;
}

function hush() {
  turn += 1;
  player.pause();
  document.querySelectorAll(".speaking").forEach((w) => w.classList.remove("speaking"));
}

function clip(words, timed, language) {
  const key = [language, timed, words].join("|");
  if (!clips.has(key)) {
    const request = post("/api/speak", { text: words, language, timed });
    request.catch(() => clips.delete(key));
    clips.set(key, request);
  }
  return clips.get(key);
}

// Speak, lighting up each word element as it is said. Resolves false if interrupted.
async function speak(words, elements = [], language = store.language) {
  const mine = turn;
  const { audio, timings } = await clip(words, elements.length > 1, language);
  if (mine !== turn) return false;
  player.src = `data:audio/wav;base64,${audio}`;
  let playing = true;
  const light = () => {
    if (!playing || mine !== turn) return;
    const now = player.currentTime;
    elements.forEach((el, i) => {
      const [from, to] = timings[i] || [0, Infinity];
      el.classList.toggle("speaking", now >= from && now < to);
    });
    requestAnimationFrame(light);
  };
  await new Promise((resolve, reject) => {
    player.onended = player.onpause = resolve;
    player.onerror = () => reject(new Error("trouble"));
    player.play().then(() => elements.length && light(), reject);
  }).finally(() => (playing = false));
  elements.forEach((el) => el.classList.remove("speaking"));
  return mine === turn;
}

function setPrompt(key) {
  promptKey = key;
  $("prompt-text").textContent = text()[key];
}

const sayPrompt = (key) => speak(text()[key], [], guideLanguage());

async function guide(key) {
  setPrompt(key);
  return sayPrompt(key);
}

function setMain(icon, label) {
  $("main").dataset.icon = icon;
  $("main").setAttribute("aria-label", text()[label]);
  $("main-label").textContent = text()[label];
}

function showWords(correct = []) {
  $("meaning").hidden = !state.meaning;
  $("meaning").querySelector("span").textContent = state.meaning || "";
  $("words").replaceChildren(
    ...state.words.map((word, i) => {
      const el = document.createElement("button");
      el.type = "button";
      el.className = "word";
      if (correct.length) el.classList.add(correct[i] ? "right" : "missed");
      el.textContent = word;
      el.onclick = () => {
        if (busy || recording) return;
        hush();
        speak(word, [el]).catch(fail);
      };
      return el;
    }),
  );
}
const wordElements = () => [...document.querySelectorAll("#words .word")];

function showButtons() {
  const reading = state.step === "read" || state.step === "new";
  const canRestart = state.step === "read" || (state.step === "done" && state.example);
  $("again").hidden = !canRestart || busy || !!recording;
  $("listen").hidden = !reading || busy || !!recording;
  $("example").hidden = reading || state.example || busy || !!recording;
  const labels = { again: state.example ? "own" : "again", listen: "hear", "close-book": "back", print: "print" };
  for (const [id, key] of Object.entries(labels)) $(id).querySelector("span").textContent = text()[key];
  $("example").querySelector("span").textContent = SPEECH[store.language].learn;
  if (busy) setMain("wait", "wait");
  else if (recording) setMain("stop", "stop");
  else if (state.step === "start") setMain("start", "start");
  else if (state.step === "say") setMain("mic", "speak");
  else if (reading) setMain("mic", "readNow");
  else setMain("next", "next");
}

function setBusy(value) {
  busy = value;
  showButtons();
}

function fail(error) {
  setBusy(false);
  const key = { nothing_heard: "silent", too_long: "long", mic: "mic" }[error.message] || "trouble";
  if (key === "trouble") console.error(error);
  hush();
  setPrompt(key);
  if (key !== "trouble") sayPrompt(key).catch(console.error);
}

async function record() {
  hush();
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch {
    throw new Error("mic");
  }
  const type = ["audio/webm;codecs=opus", "audio/mp4"].find((t) => MediaRecorder.isTypeSupported(t));
  const recorder = new MediaRecorder(stream, type ? { mimeType: type } : {});
  const parts = [];
  recorder.ondataavailable = (event) => parts.push(event.data);

  const context = new AudioContext();
  const meter = context.createAnalyser();
  context.createMediaStreamSource(stream).connect(meter);
  const levels = new Uint8Array(meter.fftSize);
  const pulse = () => {
    if (recorder.state !== "recording") return;
    meter.getByteTimeDomainData(levels);
    const loudest = Math.max(...levels.map((v) => Math.abs(v - 128))) / 128;
    $("ring").style.transform = `scale(${1 + Math.min(loudest, 0.3)})`;
    requestAnimationFrame(pulse);
  };

  return new Promise((resolve) => {
    recorder.onstop = () => {
      clearTimeout(limit);
      stream.getTracks().forEach((track) => track.stop());
      context.close();
      $("ring").style.transform = "";
      recording = null;
      resolve(new Blob(parts, { type: recorder.mimeType }));
    };
    const limit = setTimeout(() => recorder.stop(), LONGEST_RECORDING);
    recording = recorder;
    recorder.start();
    showButtons();
    pulse();
  });
}

function upload(audio) {
  const form = new FormData();
  form.append("audio", audio, "speech");
  form.append("language", store.language);
  return form;
}

async function dictate() {
  const audio = await record();
  setBusy(true);
  const { words } = await post("/api/dictate", upload(audio));
  state = { step: "read", words, own: words, tries: 0 };
  showWords();
  setPrompt("listen");
  await clip(words.join(" "), words.length > 1, store.language);
  setBusy(false);
  await readTogether("listen", "read");
}

// The Hindi meaning of a Marathi example. The lesson still works without it.
async function findMeaning(words) {
  if (!state.example || store.language !== "mr-IN") return "";
  const reply = await post("/api/meaning", { text: words.join(" ") }).catch(console.error);
  return reply ? reply.text : "";
}

const sayMeaning = () => !state.meaning || speak(state.meaning, [], "hi-IN");

async function example() {
  hush();
  const sentences = EXAMPLES[store.language];
  const turnTo = store.examples[store.language] || 0;
  store.examples[store.language] = (turnTo + 1) % sentences.length;
  save();
  const words = sentences[turnTo].split(" ");
  state = { step: "read", words, own: words, tries: 0, example: true };
  showWords();
  setPrompt("example");
  setBusy(true);
  const [meaning] = await Promise.all([findMeaning(words), clip(words.join(" "), true, store.language)]);
  state.meaning = meaning;
  showWords();
  setBusy(false);
  await readTogether("example", "read");
}

async function readTogether(before, after) {
  if (!(await guide(before))) return;
  if (!(await speak(state.words.join(" "), wordElements()))) return;
  if (!(await sayMeaning())) return;
  await guide(after);
}

function remember(words) {
  const known = store.known[store.language] || [];
  store.known[store.language] = [...new Set([...known, ...words])].slice(-300);
  save();
}

async function check() {
  const audio = await record();
  setBusy(true);
  const form = upload(audio);
  form.append("words", JSON.stringify(state.words));
  const { correct } = await post("/api/check", form);
  showWords(correct);
  state.tries += 1;
  remember(state.words.filter((_, i) => correct[i]));

  if (correct.every(Boolean)) {
    if (state.step === "new") return finish();
    const next = newReading();
    if (await guide("well")) return next.then(guide);
    return next;
  }
  setBusy(false);
  if (state.tries < TRIES) {
    if (!(await guide("retry"))) return;
    for (const [i, el] of wordElements().entries()) {
      if (!correct[i] && !(await speak(state.words[i], [el]))) return;
    }
    return;
  }
  // Two tries is enough. Read it together and move on, so nobody gets stuck.
  if (!(await guide("help"))) return;
  if (!(await speak(state.words.join(" "), wordElements()))) return;
  if (state.step === "read") {
    setBusy(true);
    return guide(await newReading());
  }
  return finish(false);
}

// Shows words to read. They are not read aloud first: this one is the learner's to read.
async function newReading() {
  const known = store.known[store.language] || [];
  const { own, example } = state;
  const { kind, words } = await post("/api/next", { words: own, known, language: store.language });
  const meaning = kind === "sentence" ? await findMeaning(words) : "";
  state = { step: "new", words, own, example, meaning, tries: 0 };
  showWords();
  setBusy(false);
  return kind;
}

async function finish(alone = true) {
  if (!state.example) {
    store.book.push({ words: state.own, language: store.language, date: new Date().toISOString() });
    save();
  }
  state.step = "done";
  setBusy(false);
  showBookCount();
  if (alone) await guide("done");
}

function restart() {
  hush();
  state = { step: "say", words: [], tries: 0 };
  showWords();
  showButtons();
  return guide("say");
}

function showBookCount() {
  $("open-book").hidden = !store.book.length;
  $("book-count").textContent = store.book.length;
}

function showBook(open) {
  hush();
  $("lesson").hidden = open;
  $("book").hidden = !open;
  $("pages").replaceChildren(
    ...store.book.map(({ words, language }) => {
      const sheet = document.createElement("section");
      sheet.className = "page sheet";
      sheet.lang = language.slice(0, 2);
      const line = document.createElement("div");
      line.className = "words";
      line.append(
        ...words.map((word) => {
          const el = document.createElement("span");
          el.className = "word";
          el.textContent = word;
          return el;
        }),
      );
      sheet.append(line);
      return sheet;
    }),
  );
}

function setLanguage(language) {
  store.language = language;
  save();
  document.documentElement.lang = language.slice(0, 2);
  document.querySelectorAll("[data-language]").forEach((button) => {
    button.setAttribute("aria-pressed", button.dataset.language === language);
  });
  $("open-book").setAttribute("aria-label", "मेरी किताब");
  setPrompt(state.step === "start" ? "say" : promptKey);
  showButtons();
}

const run = (action) => () => action().catch(fail);

$("main").onclick = run(async () => {
  if (busy) return;
  if (recording) return recording.stop();
  if (state.step === "say") return dictate();
  if (state.step === "read" || state.step === "new") return check();
  return state.example ? example() : restart();
});
$("again").onclick = run(restart);
$("example").onclick = run(example);
$("meaning").onclick = run(async () => {
  if (busy || recording) return;
  hush();
  await sayMeaning();
});
$("listen").onclick = run(() => {
  hush();
  return speak(state.words.join(" "), wordElements());
});
$("prompt").onclick = run(async () => {
  if (busy || recording) return;
  hush();
  await sayPrompt(promptKey);
});
$("open-book").onclick = () => !busy && !recording && showBook(true);
$("close-book").onclick = () => showBook(false);
$("print").onclick = () => window.print();
document.querySelectorAll("[data-language]").forEach((button) => {
  button.onclick = () => {
    if (busy || recording || button.dataset.language === store.language) return;
    hush();
    state = { step: "start", words: [], tries: 0 };
    showWords();
    setLanguage(button.dataset.language);
  };
});

setLanguage(store.language);
showBookCount();

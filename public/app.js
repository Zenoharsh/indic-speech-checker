"use strict";

const SPEECH = {
  "hi-IN": {
    say: "आज आपने क्या किया? पीला बटन दबाकर बोलिए, जैसे मैंने चाय बनाई।",
    example: "यह वाक्य सुनिए।",
    looking: "फ़ोटो में लिखे शब्द ढूँढ रहे हैं। थोड़ा रुकिए।",
    photo: "फ़ोटो में ये शब्द हैं। सुनिए।",
    blank: "फ़ोटो में हिंदी के शब्द नहीं मिले। पास से फिर फ़ोटो लीजिए।",
    slow: "फ़ोटो पढ़ने में बहुत देर लग रही है। फिर कोशिश कीजिए।",
    camera: "फ़ोटो",
    listen: "यह आपकी बात है। सुनिए।",
    read: "अब आप पढ़िए। पीला बटन दबाइए।",
    retry: "यह शब्द फिर से सुनिए, और दोबारा पढ़िए।",
    well: "शाबाश!",
    sentence: "अब यह नया वाक्य पढ़िए।",
    shuffled: "अब यही शब्द अलग जगह पर हैं। पढ़िए।",
    done: "शाबाश! आपने खुद पढ़ा।",
    learned: (words) => `शाबाश! अब आपको ${words.join(" और ")} पढ़ना आता है।`,
    steps: ["बोलिए", "सुनिए", "पढ़िए", "नया"],
    stamp: "शाबाश",
    practiceTitle: "इन्हें फिर पढ़ना है", knownTitle: "आप ये शब्द पढ़ लेते हैं", pagesTitle: "आपकी किताब", sentencesTitle: "आपकी बातें", practise: "अभ्यास कीजिए",
    help: "कोई बात नहीं। साथ में सुनते हैं।",
    silent: "आवाज़ नहीं आई। फिर से बोलिए।",
    long: "थोड़ी छोटी बात बोलिए।",
    trouble: "अभी कुछ गड़बड़ है। थोड़ी देर में फिर कोशिश कीजिए।",
    mic: "माइक चालू कीजिए, फिर दोबारा दबाइए।",
    start: "शुरू कीजिए", speak: "बोलिए", stop: "हो गया", readNow: "पढ़िए", next: "आगे",
    again: "फिर से बोलें", own: "अपनी बात बोलें", hear: "फिर सुनें", home: "शुरुआत", back: "वापस", end: "बंद करें", print: "छापें", wait: "रुकिए",
  },
  "mr-IN": {
    say: "आज तुम्ही काय केलं? पिवळं बटण दाबून सांगा, जसं मी चहा केला.",
    looking: "फोटोमधले शब्द शोधत आहोत. थोडं थांबा.",
    photo: "फोटोमध्ये हे शब्द आहेत. ऐका.",
    blank: "फोटोमध्ये मराठी शब्द सापडले नाहीत. जवळून पुन्हा फोटो काढा.",
    slow: "फोटो वाचायला खूप वेळ लागतोय. पुन्हा प्रयत्न करा.",
    camera: "फोटो",
    listen: "ही तुमची गोष्ट आहे. ऐका.",
    read: "आता तुम्ही वाचा. पिवळं बटण दाबा.",
    retry: "हा शब्द पुन्हा ऐका, आणि परत वाचा.",
    well: "शाब्बास!",
    sentence: "आता हे नवीन वाक्य वाचा.",
    shuffled: "आता हेच शब्द वेगळ्या जागी आहेत. वाचा.",
    done: "शाब्बास! तुम्ही स्वतः वाचलं.",
    learned: (words) => `शाब्बास! आता तुम्हाला ${words.join(" आणि ")} वाचता येतं.`,
    steps: ["बोला", "ऐका", "वाचा", "नवीन"],
    stamp: "शाब्बास",
    practiceTitle: "हे पुन्हा वाचायचे आहेत", knownTitle: "तुम्हाला हे शब्द वाचता येतात", pagesTitle: "तुमचं पुस्तक", sentencesTitle: "तुमच्या गोष्टी", practise: "सराव करा",
    help: "काही हरकत नाही. सोबत ऐकूया.",
    silent: "आवाज आला नाही. पुन्हा बोला.",
    long: "थोडी छोटी गोष्ट सांगा.",
    trouble: "आत्ता काहीतरी अडचण आहे. थोड्या वेळाने पुन्हा प्रयत्न करा.",
    mic: "माइक चालू करा, मग पुन्हा दाबा.",
    start: "सुरू करा", speak: "बोला", stop: "झालं", readNow: "वाचा", next: "पुढे",
    again: "पुन्हा बोला", own: "तुमची गोष्ट सांगा", hear: "पुन्हा ऐका", home: "सुरुवात", back: "मागे", end: "बंद करा", print: "छापा", wait: "थांबा",
  },
};
// Pictures to tap, for learners who don't know what to say or are new to Marathi.
// Each has a drawing from pictures.svg, its word, and a sentence to practise.
const EXAMPLES = {
  "hi-IN": [
    ["tea", "चाय", "मुझे चाय पसंद है"], ["house", "घर", "मेरा घर पास में है"],
    ["water", "पानी", "मुझे पानी दीजिए"], ["market", "बाज़ार", "मुझे बाज़ार जाना है"],
    ["bus", "बस", "बस कितने बजे आएगी"], ["money", "रुपये", "यह कितने रुपये का है"],
    ["sun", "गर्मी", "आज बहुत गर्मी है"], ["name", "नाम", "मेरा नाम आशा है"],
    ["guests", "मेहमान", "आज घर पर मेहमान आए हैं"], ["reading", "पढ़ना", "मुझे पढ़ना सीखना है"],
  ],
  "mr-IN": [
    ["tea", "चहा", "मला चहा आवडतो"], ["house", "घर", "माझं घर जवळ आहे"],
    ["water", "पाणी", "मला पाणी द्या"], ["market", "बाजार", "मला बाजारात जायचं आहे"],
    ["bus", "बस", "बस किती वाजता येते"], ["money", "रुपये", "हे किती रुपयांना आहे"],
    ["sun", "गरम", "आज खूप गरम आहे"], ["name", "नाव", "माझं नाव आशा आहे"],
    ["guests", "पाहुणे", "आज घरी पाहुणे आले आहेत"], ["reading", "मराठी", "मला मराठी शिकायचं आहे"],
  ],
};
const PICTURES_SHOWN = 3; // the fourth place is for the camera
const PHOTO_SIZE = 1600; // pixels on the longest side
const LONGEST_RECORDING = 25000; // Saaras takes clips of up to 30 seconds
// Recording ends by itself after this much quiet, for learners who forget to press again.
// New readers stop to work out a word, so reading waits longer.
const QUIET_AFTER_TALKING = 3000;
const QUIET_AFTER_READING = 6000;
const TRIES = 2;
const TIMES_TO_LEARN = 2; // a missed word is learned once it is read right in this many new sentences

const $ = (id) => document.getElementById(id);
const player = new Audio();
const clips = new Map();

const saved = JSON.parse(localStorage.getItem("apne-shabd") || "{}");
const store = {
  language: saved.language || "hi-IN",
  book: saved.book || [],
  known: saved.known || {}, // language: words read correctly
  practice: saved.practice || {}, // language: { missed word: times read right since }
  examples: saved.examples || {}, // language: which example comes next
};
const knownWords = () => store.known[store.language] || [];
const practice = () => (store.practice[store.language] ??= {});
const save = () => localStorage.setItem("apne-shabd", JSON.stringify(store));

// example: practising a given sentence, so there is no page for the book
// own: the learner's sentence. learned: missed words they have now learned.
// step: start, say, read (own sentence), new (unseen reading), done, sample
let state = { step: "start", words: [], tries: 0 };
let promptText = "";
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
  document.body.classList.remove("talking");
  document.querySelectorAll(".speaking").forEach((w) => w.classList.remove("speaking"));
}

function clip(words, timed, language, learner = false) {
  const key = [language, timed, learner, words].join("|");
  if (!clips.has(key)) {
    const request = post("/api/speak", { text: words, language, timed, learner });
    request.catch(() => clips.delete(key));
    clips.set(key, request);
  }
  return clips.get(key);
}

// Speak, lighting up each word element as it is said. Resolves false if interrupted.
async function speak(words, elements = [], language = store.language) {
  const mine = turn;
  const sound = await clip(words, elements.length > 1, language);
  return mine === turn && play(sound, elements);
}

async function play({ audio, timings }, elements = []) {
  const mine = turn;
  player.src = `data:audio/wav;base64,${audio}`;
  let playing = true;
  let lit = -1;
  document.body.classList.add("talking");
  const light = () => {
    if (!playing || mine !== turn) return;
    const now = player.currentTime;
    elements.forEach((el, i) => {
      const [from, to] = timings[i] || [0, Infinity];
      const said = now >= from && now < to;
      el.classList.toggle("speaking", said);
      if (said && lit !== i) {
        lit = i;
        el.scrollIntoView({ block: "nearest" });
      }
    });
    requestAnimationFrame(light);
  };
  await new Promise((resolve, reject) => {
    player.onended = player.onpause = resolve;
    player.onerror = () => reject(new Error("trouble"));
    player.play().then(() => elements.length && light(), reject);
  }).finally(() => {
    playing = false;
    if (mine === turn) document.body.classList.remove("talking");
  });
  elements.forEach((el) => el.classList.remove("speaking"));
  return mine === turn;
}

function setPrompt(words) {
  promptText = words;
  $("prompt-text").textContent = words;
}

const sayPrompt = () => speak(promptText, [], guideLanguage());

// Fetch what the app will say next while the learner is busy, so it answers without a long silence.
function getReady(...keys) {
  keys.forEach((key) => clip(text()[key], false, guideLanguage()).catch(console.error));
}

async function guide(key) {
  setPrompt(text()[key]);
  return sayPrompt();
}

function setMain(icon, label) {
  $("main").dataset.icon = icon;
  $("main-label").textContent = text()[label];
}

function showMeaning() {
  $("meaning").hidden = !state.meaning;
  $("meaning").querySelector("span").textContent = state.meaning || "";
}

function cameraButton() {
  const el = document.createElement("button");
  el.type = "button";
  el.className = "picture camera";
  el.innerHTML = `<svg viewBox="0 0 64 64" aria-hidden="true"><use href="pictures.svg#camera"/></svg><span>${SPEECH[store.language].camera}</span>`;
  el.onclick = () => $("camera").click();
  return el;
}

function showPictures() {
  const all = EXAMPLES[store.language];
  const first = store.examples[store.language] || 0;
  $("pictures").replaceChildren(
    ...Array.from({ length: PICTURES_SHOWN }, (_, i) => {
      const place = (first + i) % all.length;
      const [drawing, word] = all[place];
      const el = document.createElement("button");
      el.type = "button";
      el.className = "picture";
      el.lang = store.language.slice(0, 2);
      el.innerHTML = `<svg viewBox="0 0 64 64" aria-hidden="true"><use href="pictures.svg#${drawing}"/></svg><span>${word}</span>`;
      el.onclick = run(() => example(place));
      return el;
    }),
    cameraButton(),
  );
}

function showWords(correct = []) {
  showMeaning();
  $("stamp").hidden = true;
  $("words").classList.toggle("few", state.words.length < 5);
  $("words").classList.toggle("many", state.words.length > 7);
  $("words").replaceChildren(
    ...state.words.map((word, i) => {
      const el = document.createElement("button");
      el.type = "button";
      el.className = "word";
      if (correct.length) el.classList.add(correct[i] ? "right" : "missed");
      else el.classList.add("fresh");
      el.style.setProperty("--place", i);
      el.classList.toggle("practice", !correct.length && state.step === "new" && word in practice());
      el.textContent = word;
      el.onclick = () => {
        if (busy || recording || state.step === "sample") return;
        hush();
        speak(word, [el]).catch(fail);
      };
      return el;
    }),
  );
}
const wordElements = () => [...document.querySelectorAll("#words .word")];

function showSteps() {
  const place = { start: -1, say: 0, read: state.listening ? 1 : 2, new: 3, done: 4, sample: state.place }[state.step];
  [...$("steps").children].forEach((step, i) => {
    step.className = i < place ? "past" : i === place ? "now" : "";
    step.setAttribute("aria-current", i === place ? "step" : "false");
    step.querySelector("span").textContent = text().steps[i];
  });
}

function showButtons() {
  showSteps();
  const home = state.step === "start";
  const choosing = (home || state.step === "say") && !busy && !recording;
  const reading = state.step === "read" || state.step === "new";
  const canRestart = state.step === "read" || (state.step === "done" && state.example);
  $("home").hidden = $("steps").hidden = home;
  $("name").hidden = $("languages").hidden = !home;
  $("home").disabled = busy;
  $("open-book").disabled = busy || !!recording;
  $("photo").hidden = !state.photo;
  if (state.photo) $("photo").src = state.photo;
  $("pictures").hidden = !choosing;
  $("page").hidden = choosing;
  $("visitors").hidden = !home || busy;
  $("extras").hidden = !reading && !canRestart;
  $("extras").classList.toggle("resting", busy || !!recording); // keeps its space, so nothing jumps
  $("again").hidden = !canRestart;
  $("listen").hidden = !reading;
  $("again").querySelector("span").textContent = text()[state.example || state.photo ? "own" : "again"];
  $("listen").querySelector("span").textContent = text().hear;
  $("home").setAttribute("aria-label", text().home);
  $("main").classList.toggle("recording", !!recording);
  if (busy) setMain("wait", "wait");
  else if (recording) setMain("stop", "stop");
  else if (state.step === "start") setMain("start", "start");
  else if (state.step === "sample") setMain("stop", "end");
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
  const key = { nothing_heard: "silent", too_long: "long", mic: "mic", no_words: "blank", photo_slow: "slow" }[error.message] || "trouble";
  if (key === "trouble") console.error(error);
  hush();
  setPrompt(text()[key]);
  if (key !== "trouble") sayPrompt().catch(console.error);
}

// Two short notes: rising when it starts listening, falling when it stops.
function chime(context, notes) {
  notes.forEach((pitch, i) => {
    const note = context.createOscillator();
    const volume = context.createGain();
    const at = context.currentTime + i * 0.09;
    note.frequency.value = pitch;
    volume.gain.setValueAtTime(0.12, at);
    volume.gain.exponentialRampToValueAtTime(0.001, at + 0.12);
    note.connect(volume).connect(context.destination);
    note.start(at);
    note.stop(at + 0.13);
  });
  navigator.vibrate?.(40);
  return new Promise((resolve) => setTimeout(resolve, 230));
}

async function record(quietLimit) {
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
  const levels = new Float32Array(meter.fftSize);
  let background = 1;
  let voiced = 0; // moments of voice heard so far
  let lastVoice = 0;
  const watch = () => {
    if (recorder.state !== "recording") return;
    meter.getFloatTimeDomainData(levels);
    const loudness = Math.hypot(...levels) / Math.sqrt(levels.length);
    background = Math.min(loudness, background + 0.0002);
    $("bars").style.setProperty("--level", Math.min(loudness * 6, 1));
    if (loudness > Math.max(0.015, background * 3)) {
      voiced += 1;
      lastVoice = performance.now();
    } else if (voiced > 10 && performance.now() - lastVoice > quietLimit) {
      return recorder.stop();
    }
    requestAnimationFrame(watch);
  };
  await context.resume();
  await chime(context, [520, 780]);

  return new Promise((resolve) => {
    recorder.onstop = () => {
      clearTimeout(limit);
      stream.getTracks().forEach((track) => track.stop());
      chime(context, [780, 520]).then(() => context.close());
      recording = null;
      if (!recorder.discard) resolve(new Blob(parts, { type: recorder.mimeType }));
    };
    const limit = setTimeout(() => recorder.stop(), LONGEST_RECORDING);
    recording = recorder;
    recorder.start();
    showButtons();
    $("page").scrollIntoView({ block: "start" }); // on small phones, make room for the words
    watch();
  });
}

function upload(audio) {
  const form = new FormData();
  form.append("audio", audio, "speech");
  form.append("language", store.language);
  return form;
}

async function dictate() {
  const audio = await record(QUIET_AFTER_TALKING);
  setBusy(true);
  const { words } = await post("/api/dictate", upload(audio));
  state = { step: "read", words, own: words, tries: 0, listening: true };
  clip(words.join(" "), words.length > 1, store.language).catch(console.error); // loads while the app introduces it
  showWords();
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

async function example(turnTo = store.examples[store.language] || 0) {
  hush();
  const sentences = EXAMPLES[store.language];
  store.examples[store.language] = (turnTo + 1) % sentences.length;
  save();
  showPictures();
  const words = sentences[turnTo][2].split(" ");
  state = { step: "read", words, own: words, tries: 0, example: true, listening: true };
  showWords();
  setPrompt(text().example);
  setBusy(true);
  const [meaning] = await Promise.all([findMeaning(words), clip(words.join(" "), true, store.language)]);
  state.meaning = meaning;
  showMeaning();
  setBusy(false);
  await readTogether("example", "read");
}

// Phone photos are too big to send. Drawing a smaller copy also leaves out where it was taken.
async function shrink(file) {
  const whole = await createImageBitmap(file);
  const scale = Math.min(1, PHOTO_SIZE / Math.max(whole.width, whole.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(whole.width * scale);
  canvas.height = Math.round(whole.height * scale);
  canvas.getContext("2d").drawImage(whole, 0, 0, canvas.width, canvas.height);
  return new Promise((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.85));
}

// Learn the words on a sign the learner has photographed.
async function readPhoto(file) {
  hush();
  state = { step: "say", words: [], tries: 0 };
  showWords();
  setBusy(true);
  guide("looking").catch(console.error); // reading a photo takes a while, so say so
  const image = await shrink(file);
  const form = new FormData();
  form.append("image", image, "photo.jpg");
  form.append("language", store.language);
  const { words } = await post("/api/photo", form);
  await clip(words.join(" "), words.length > 1, store.language);
  hush();
  state = { step: "read", words, own: words, tries: 0, listening: true, photo: URL.createObjectURL(image) };
  showWords();
  setBusy(false);
  await readTogether("photo", "read");
}

async function readTogether(before, after) {
  if (!(await guide(before))) return;
  if (!(await speak(state.words.join(" "), wordElements()))) return;
  if (!(await sayMeaning())) return;
  state.listening = false;
  showButtons();
  await guide(after);
}

// Keep the words they can read, and the ones to bring back until they are learned.
function remember(correct) {
  // Only a first try at a new sentence proves a word. Before that, they have just heard it.
  const proves = state.step === "new" && state.tries === 1;
  const missed = practice();
  state.words.forEach((word, i) => {
    if (!correct[i]) missed[word] = 0;
    else if (proves && word in missed && ++missed[word] >= TIMES_TO_LEARN) {
      delete missed[word];
      state.learned = [...(state.learned || []), word];
    }
  });
  const read = state.words.filter((_, i) => correct[i]);
  store.known[store.language] = [...new Set([...knownWords(), ...read])].slice(-300);
  save();
  showBookCount();
}

// The missed words that need the most practice.
const wordsToPractise = () =>
  Object.entries(practice()).sort((a, b) => a[1] - b[1]).slice(0, 3).map(([word]) => word);

async function check() {
  state.listening = false;
  const audio = await record(QUIET_AFTER_READING);
  setBusy(true);
  const form = upload(audio);
  form.append("words", JSON.stringify(state.words));
  const { correct } = await post("/api/check", form);
  showWords(correct);
  state.tries += 1;
  remember(correct);

  if (correct.every(Boolean)) {
    if (state.step === "new") return finish();
    const next = newReading();
    if (await guide("well")) return next.then((kind) => (kind ? guide(kind) : finish()));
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
    const kind = await newReading();
    return kind ? guide(kind) : finish(false);
  }
  return finish(false);
}

// Shows words to read. They are not read aloud first: this one is the learner's to read.
async function newReading() {
  const { own, example, photo } = state;
  const missed = wordsToPractise();
  const { kind, words } = await post("/api/next", {
    words: own || missed,
    known: knownWords(),
    practice: missed,
    language: store.language,
  });
  if (words.length < 2) return ""; // a one-word sign, and no new sentence to go with it
  const meaning = kind === "sentence" ? await findMeaning(words) : "";
  state = { step: "new", words, own, example, photo: kind === "shuffled" && photo, meaning, tries: 0 };
  showWords();
  setBusy(false);
  return kind;
}

// A reading made only from missed words, started from the book.
async function practise() {
  showBook(false);
  state = { step: "new", words: [], tries: 0 };
  showWords();
  setPrompt(text().sentence);
  setBusy(true);
  await guide(await newReading());
}

async function finish(alone = true) {
  if (state.own && !state.example) {
    store.book.push({ words: state.own, language: store.language, date: new Date().toISOString() });
    save();
  }
  state.step = "done";
  setBusy(false);
  showBookCount();
  if (!alone) return;
  $("stamp").textContent = text().stamp;
  $("stamp").hidden = false;
  setPrompt(state.learned ? text().learned(state.learned) : text().done);
  await sayPrompt();
}

const SAMPLE = {
  said: "आज मैंने आलू के पराठे बनाए",
  misread: "आज मैंने आलू के पकौड़े बनाए",
};

// A whole lesson with a computer voice as the learner. Its speech goes through the same checks as a person's.
async function sample() {
  hush();
  setLanguage("hi-IN");
  state = { step: "sample", words: [], tries: 0, place: 0 };
  showWords();
  showButtons();
  const mine = turn;
  const going = () => {
    if (mine !== turn) throw new Error("stopped");
  };
  const caption = (place, words) => {
    going();
    state.place = place;
    showSteps();
    $("prompt-text").textContent = words;
  };
  const learner = async (words) => {
    const sound = await clip(words, false, "hi-IN", true);
    going();
    await play(sound);
    going();
    return (await fetch(`data:audio/wav;base64,${sound.audio}`)).blob();
  };
  const read = async (words) => {
    const form = upload(await learner(words));
    form.append("words", JSON.stringify(state.words));
    const { correct } = await post("/api/check", form);
    going();
    showWords(correct);
    return correct;
  };
  try {
    caption(0, "A learner says a sentence about their day. A computer voice plays the learner here.");
    const { words } = await post("/api/dictate", upload(await learner(SAMPLE.said)));
    going();
    state.words = words;
    showWords();
    caption(1, "The app reads it back and lights up each word.");
    await speak(words.join(" "), wordElements());
    caption(2, "The learner reads it, but says पकौड़े instead of पराठे.");
    const correct = await read(SAMPLE.misread);
    caption(2, "The app marks what it didn't hear, and says it again.");
    for (const [i, el] of wordElements().entries()) if (!correct[i]) await speak(words[i], [el]);
    caption(2, "The learner tries again.");
    await read(SAMPLE.said);
    const missed = words.filter((_, i) => !correct[i]).slice(0, 3);
    caption(3, "Sarvam 105B writes a new sentence from words they know.");
    state.words = (await post("/api/next", { words, practice: missed, language: "hi-IN" })).words;
    going();
    showWords();
    const back = missed.filter((word) => state.words.includes(word));
    if (back.length) caption(3, `It brings back the word they missed, ${back.join(", ")}, until they can read it.`);
    await read(state.words.join(" "));
    caption(4, "Their own sentence goes into a book they can print. Now try it yourself.");
  } catch (error) {
    if (mine !== turn) return;
    state.step = "start";
    throw error;
  }
  state.step = "start";
  showButtons();
}

function goHome() {
  if (recording) {
    recording.discard = true;
    recording.stop();
    recording = null;
  }
  hush();
  state = { step: "start", words: [], tries: 0 };
  showWords();
  setLanguage(store.language);
}

function restart() {
  hush();
  state = { step: "say", words: [], tries: 0 };
  showWords();
  showButtons();
  const speech = guide("say");
  getReady("listen", "read", "well", "sentence");
  return speech;
}

function showBookCount() {
  $("open-book").hidden = !store.book.length && !knownWords().length;
  $("book-count").textContent = knownWords().length || "";
}

function showCards(id, title, words) {
  $(id).hidden = !words.length;
  $(id).querySelector("h2").textContent = title;
  $(id).querySelector(".cards").replaceChildren(
    ...words.map((word) => {
      const el = document.createElement("button");
      el.type = "button";
      el.className = "card";
      el.textContent = word;
      el.onclick = () => {
        hush();
        speak(word, [el]).catch(console.error);
      };
      return el;
    }),
  );
}

function showBook(open) {
  if (state.step === "sample") goHome();
  hush();
  $("lesson").hidden = open;
  $("book").hidden = !open;
  const words = SPEECH[store.language];
  const missed = practice();
  showCards("practice", words.practiceTitle, Object.keys(missed));
  showCards("known", words.knownTitle, knownWords().filter((word) => !(word in missed)));
  $("practise").querySelector("span").textContent = words.practise;
  $("practise-dock").hidden = !Object.keys(missed).length;
  $("book-title").textContent = words.pagesTitle;
  $("close-book").setAttribute("aria-label", words.back);
  $("print").setAttribute("aria-label", words.print);
  $("print").hidden = !store.book.length;
  $("sentences").hidden = !store.book.length;
  $("sentences").querySelector("h2").textContent = words.sentencesTitle;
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
  $("open-book").setAttribute("aria-label", SPEECH[language].pagesTitle);
  setPrompt(SPEECH[language].say);
  showPictures();
  showButtons();
  showBookCount();
}

const run = (action) => () => action().catch(fail);

$("main").onclick = run(async () => {
  if (busy) return;
  if (recording) return recording.stop();
  if (state.step === "sample") return goHome();
  if (state.step === "say") return dictate();
  if (state.step === "read" || state.step === "new") return check();
  return state.example ? example() : restart();
});
$("again").onclick = run(restart);
$("camera").onchange = run(async () => {
  const [file] = $("camera").files;
  $("camera").value = ""; // so the same photo can be chosen again
  if (file) await readPhoto(file);
});
$("home").onclick = goHome;
$("open-about").onclick = () => $("about").showModal();
$("meaning").onclick = run(async () => {
  if (busy || recording) return;
  hush();
  await sayMeaning();
});
$("listen").onclick = run(() => {
  hush();
  return speak(state.words.join(" "), wordElements());
});
$("sample").onclick = run(sample);
$("prompt").onclick = run(async () => {
  if (busy || recording || state.step === "sample") return;
  hush();
  await sayPrompt();
});
$("open-book").onclick = () => !busy && !recording && showBook(true);
$("close-book").onclick = () => showBook(false);
$("practise").onclick = run(practise);
$("print").onclick = () => window.print();
document.querySelectorAll("[data-language]").forEach((button) => {
  button.onclick = () => {
    if (busy || recording || button.dataset.language === store.language) return;
    hush();
    state = { step: "start", words: [], tries: 0 };
    setLanguage(button.dataset.language);
    showWords();
  };
});

setLanguage(store.language);
showWords();
getReady("say");

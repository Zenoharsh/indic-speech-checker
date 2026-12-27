"use strict";

// [what the page shows the learner, what the reader says if it is different]
const SENTENCES = [
  ["मैंने सुबह चाय बनाई"],
  ["आज मैंने आलू के पराठे बनाए", "आज मैंने आलू के पकौड़े बनाए"],
  ["मेरी बेटी स्कूल जाती है"],
  ["मैंने सुबह बस पकड़ी", "मैंने सुबह रेल पकड़ी"],
  ["बच्चों ने स्कूल में गाना गाया", "बच्चों ने स्कूल में खाना गाया"],
  ["हमने मिलकर घर साफ़ किया"],
  ["दुकान से दाल और चावल लाए", "दुकान से दाल और चाय लाए"],
  ["आज बाज़ार बंद था"],
  ["मुझे नौ बजे काम पर जाना है"],
  ["माँ ने मुझे फ़ोन किया", "माँ ने मुझे याद किया"],
  ["पिताजी ने अख़बार पढ़ा"],
  ["कल हमारे घर मेहमान आएंगे", "कल हमारे घर सामान आएंगे"],
  ["आज बहुत तेज़ बारिश हुई", "आज बहुत तेज़ आवाज़ हुई"],
  ["गाँव में नया अस्पताल बना"],
  ["मैंने बाज़ार से नमक लिया", "मैंने बाज़ार से कमल लिया"],
  ["मैंने बैंक से पैसे निकाले"],
  ["डॉक्टर ने दवा दी", "डॉक्टर ने दुआ दी"],
  ["दोपहर में बिजली चली गई"],
  ["हमने रात को पानी भरा", "हमने रात को थाली भरा"],
  ["आज सब्ज़ी बहुत महंगी थी"],
];

const $ = (id) => document.getElementById(id);

async function post(path, body) {
  const json = !(body instanceof FormData);
  const reply = await fetch(path, {
    method: "POST",
    headers: json ? { "Content-Type": "application/json" } : {},
    body: json ? JSON.stringify(body) : body,
  });
  const data = await reply.json().catch(() => ({}));
  if (!reply.ok) throw new Error(data.detail || reply.status);
  return data;
}

async function computerVoice(said) {
  const { audio } = await post("/api/speak", { text: said, learner: true });
  return (await fetch(`data:audio/wav;base64,${audio}`)).blob();
}

const nextClick = (button) => new Promise((resolve) => button.addEventListener("click", resolve, { once: true }));

async function personVoice(said, number) {
  $("turn").hidden = false;
  $("count").textContent = `${number} of ${SENTENCES.length}. Read exactly what is written:`;
  $("say").textContent = said;
  $("record").textContent = "Start recording";
  $("record").disabled = false;
  await nextClick($("record"));
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  const type = ["audio/webm;codecs=opus", "audio/mp4"].find((t) => MediaRecorder.isTypeSupported(t));
  const recorder = new MediaRecorder(stream, type ? { mimeType: type } : {});
  const parts = [];
  recorder.ondataavailable = (event) => parts.push(event.data);
  const stopped = new Promise((resolve) => (recorder.onstop = resolve));
  recorder.start();
  $("record").textContent = "Stop";
  await nextClick($("record"));
  $("record").disabled = true;
  recorder.stop();
  await stopped;
  stream.getTracks().forEach((track) => track.stop());
  return new Blob(parts, { type: recorder.mimeType });
}

async function checkOne([shown, said = shown], getVoice, number) {
  const expected = shown.split(" ");
  const spoken = said.split(" ");
  const form = new FormData();
  form.append("audio", await getVoice(said, number), "speech");
  form.append("words", JSON.stringify(expected));
  $("status").textContent = `Checking ${number} of ${SENTENCES.length}`;
  const { heard, correct } = await post("/api/check", form);
  return expected.map((word, i) => ({
    word, said: spoken[i], heard, changed: word !== spoken[i], marked: !correct[i],
  }));
}

function report(words, reader, skipped) {
  const changed = words.filter((w) => w.changed);
  const same = words.filter((w) => !w.changed);
  const missed = changed.filter((w) => !w.marked);
  const wrong = same.filter((w) => w.marked);
  return [
    `Reader: ${reader}`,
    `Mistakes caught: ${changed.length - missed.length} of ${changed.length}`,
    `Correct words wrongly marked: ${wrong.length} of ${same.length}`,
    ...missed.map((w) => `Missed: ${w.word} was read as ${w.said}. Saaras heard: ${w.heard}`),
    ...wrong.map((w) => `Wrongly marked: ${w.word}. Saaras heard: ${w.heard}`),
    ...skipped.map((s) => `Not checked: ${s}`),
  ].join("\n");
}

async function runTest(getVoice, reader) {
  $("setup").hidden = true;
  $("report").hidden = true;
  const words = [];
  const skipped = [];
  for (const [i, sentence] of SENTENCES.entries()) {
    try {
      words.push(...(await checkOne(sentence, getVoice, i + 1)));
    } catch (error) {
      skipped.push(`${sentence[0]} (${error.message})`);
    }
  }
  $("turn").hidden = true;
  $("setup").hidden = false;
  $("status").textContent = "Finished.";
  $("result").textContent = report(words, reader, skipped);
  $("report").hidden = false;
}

$("person").onclick = () => runTest(personVoice, "a person");
$("computer").onclick = () => runTest(computerVoice, "a computer voice");
$("copy").onclick = async () => {
  await navigator.clipboard.writeText($("result").textContent);
  $("copy").textContent = "Copied";
};

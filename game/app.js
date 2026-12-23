"use strict";

const STORAGE_KEY = "one-liner-progress";
const THEME_KEY = "one-liner-theme";
const RUN_LIMIT_MS = 5000;
const LOAD_LIMIT_MS = 60000;
const SYMBOLS = ["[", "]", "(", ")", "{", "}", "'", ":", "for", "in", "if", "else"];
const TOKENS = /('(?:\\.|[^'\\\n])*'?|"(?:\\.|[^"\\\n])*"?)|\b(for|in|if|else|and|or|not|True|False|None|lambda)\b|\b(\d+)\b|\b([A-Za-z_]\w*)(?=\()|([[\]{}()])/g;

const $ = (id) => document.getElementById(id);

let levels = [];
let challenges = [];
let state = emptyState();
let previews = null;
let worker = null;
let ready = false;
let running = null;
let timer = null;
let runCount = 0;

function emptyState() {
  return { current: null, streak: 0, best: 0, items: {} };
}

// Storage can throw (blocked cookies, private windows, full quota), so every access is guarded
function save() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    $("storage-note").hidden = false;
  }
}

function restore() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY));
    if (saved && typeof saved.items === "object" && saved.items) state = { ...emptyState(), ...saved };
  } catch {
    $("storage-note").hidden = false;
  }
}

function itemFor(id) {
  state.items[id] ||= { solved: false, revealed: false, hints: 0, points: 0, draft: "" };
  return state.items[id];
}

const current = () => challenges.find((c) => c.id === state.current);
const basePoints = (challenge) => levels.find((l) => l.number === challenge.level).points;
const hintCost = (challenge) => Math.ceil(basePoints(challenge) / 4);
const isDone = (challenge) => itemFor(challenge.id).solved || itemFor(challenge.id).revealed;
const score = () => challenges.reduce((total, c) => total + itemFor(c.id).points, 0);

function element(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

// ---- Python worker ----

function setEngine(text, failed = false) {
  $("engine").hidden = text === "";
  $("engine").classList.toggle("failed", failed);
  $("engine-text").textContent = text;
  $("retry").hidden = !failed;
}

function startWorker() {
  worker?.terminate();
  ready = false;
  running = null;
  clearTimeout(timer);
  setEngine(previews ? "Restarting Python" : "Loading Python (about 10 MB the first time)");
  worker = new Worker("worker.js", { type: "module" });
  worker.onmessage = onWorkerMessage;
  worker.onerror = () => fail("The Python worker could not start.");
  timer = setTimeout(() => fail("Python is taking too long to load."), LOAD_LIMIT_MS);
  updateButtons();
}

function fail(reason) {
  clearTimeout(timer);
  worker.terminate();
  ready = false;
  running = null;
  const advice = navigator.onLine ? "Check your connection and try again." : "You are offline. Reconnect and try again.";
  setEngine(`Python did not load. ${advice} (${reason})`, true);
  updateButtons();
}

function onWorkerMessage({ data }) {
  if (data.type === "progress") {
    setEngine(data.text);
  } else if (data.type === "failed") {
    fail(data.message);
  } else if (data.type === "ready") {
    clearTimeout(timer);
    ready = true;
    previews = data.previews;
    setEngine("");
    showPreview();
    updateButtons();
  } else if (data.type === "result" && data.run === running?.run) {
    clearTimeout(timer);
    const { id } = running;
    running = null;
    handleResult(id, data.result);
    if (data.crashed) startWorker();
    updateButtons();
  }
}

function run() {
  if (!ready || running) return;
  const challenge = current();
  runCount += 1;
  running = { run: runCount, id: challenge.id };
  showOutput("info", "Running…");
  updateButtons();
  worker.postMessage({ run: runCount, challenge: challenge.id, code: $("code").value });
  timer = setTimeout(() => {
    if (!isDone(challenge)) state.streak = 0;
    save();
    renderProgress();
    showOutput("", "Stopped: it took too long", [
      `Your code ran for more than ${RUN_LIMIT_MS / 1000} seconds. Look for an endless loop or a very large range.`,
    ]);
    startWorker();
  }, RUN_LIMIT_MS);
}

// ---- Rules ----

function handleResult(id, result) {
  const challenge = challenges.find((c) => c.id === id);
  const item = itemFor(id);
  const titles = {
    correct: "Correct",
    empty: "Nothing to run",
    syntax: "Syntax error",
    rule: "Not a comprehension",
    error: "Python raised an error",
    wrong: "Not the expected output",
  };
  const lines = [result.message];
  let title = titles[result.status];

  if (result.status === "correct" && !isDone(challenge)) {
    state.streak += 1;
    state.best = Math.max(state.best, state.streak);
    const bonus = Math.min(state.streak - 1, 5) * 2;
    item.solved = true;
    item.points = basePoints(challenge) - item.hints * hintCost(challenge) + bonus;
    title = `Correct: +${item.points} points`;
    if (bonus) lines.push(`Includes a streak bonus of ${bonus}.`);
  } else if (result.status === "wrong" || result.status === "error") {
    if (!isDone(challenge)) state.streak = 0;
  }
  if (result.inputs) lines.push(`Input:\n${result.inputs}`);
  if (result.expected) lines.push(`Expected:\n${result.expected}`);
  if (result.actual) lines.push(`${result.status === "correct" ? "Output" : "You got"}:\n${result.actual}`);
  save();
  renderProgress();
  if (id !== state.current) return;
  renderChallenge(false);
  showOutput(result.status === "correct" ? "correct" : "", title, lines);
  // On a phone the result is below the fold
  $("output").scrollIntoView({ block: "nearest" });
}

function takeHint() {
  const challenge = current();
  const item = itemFor(challenge.id);
  if (item.hints >= challenge.hints.length) return;
  item.hints += 1;
  save();
  renderChallenge(false);
}

function revealSolution() {
  const challenge = current();
  const item = itemFor(challenge.id);
  if (!isDone(challenge)) {
    item.revealed = true;
    state.streak = 0;
  }
  item.showSolution = true;
  save();
  renderProgress();
  renderChallenge(false);
}

// ---- Screen ----

function renderProgress() {
  $("score").textContent = score();
  $("streak").textContent = state.streak;
  $("map").replaceChildren(
    ...levels.map((level) => {
      const group = document.createElement("div");
      const list = document.createElement("ol");
      challenges.forEach((challenge, index) => {
        if (challenge.level !== level.number) return;
        const item = itemFor(challenge.id);
        const status = item.solved ? "solved" : item.revealed ? "revealed" : "";
        const button = element("button", String(index + 1), status);
        button.type = "button";
        button.dataset.id = challenge.id;
        const note = { solved: ", solved", revealed: ", solution shown", "": "" }[status];
        button.setAttribute("aria-label", `Challenge ${index + 1}: ${challenge.title}${note}`);
        if (challenge.id === state.current) button.setAttribute("aria-current", "step");
        button.addEventListener("click", () => open(challenge.id));
        const entry = document.createElement("li");
        entry.append(button);
        list.append(entry);
      });
      group.append(element("h3", `${level.number}. ${level.name}`), list);
      return group;
    }),
  );
}

function showPreview() {
  const challenge = current();
  $("inputs").textContent = Object.entries(challenge.cases[0])
    .map(([name, expression]) => `${name} = ${expression}`)
    .join("\n");
  $("expected").textContent = previews ? previews[challenge.id].expected : "Shown when Python has loaded.";
}

function renderChallenge(clearOutput = true) {
  const challenge = current();
  const item = itemFor(challenge.id);
  const level = levels.find((l) => l.number === challenge.level);
  const number = challenges.indexOf(challenge) + 1;
  $("level").textContent = `Challenge ${number} of ${challenges.length} · ${level.name}`;
  $("title").textContent = challenge.title;
  $("prompt").textContent = challenge.prompt;
  showPreview();
  $("hints").replaceChildren(...challenge.hints.slice(0, item.hints).map((hint) => element("li", `Hint: ${hint}`)));
  $("solution").hidden = !item.showSolution;
  $("solution-code").textContent = challenge.solution;
  if (clearOutput) showOutput("", "");
  $("worth").textContent = item.solved
    ? `solved · ${item.points} pts`
    : item.revealed
      ? "solution shown · 0 pts"
      : `worth ${basePoints(challenge) - item.hints * hintCost(challenge)} pts`;
  updateButtons();
}

function updateButtons() {
  const challenge = current();
  if (!challenge) return;
  const item = itemFor(challenge.id);
  const hintsLeft = challenge.hints.length - item.hints;
  $("run").disabled = !ready || running !== null;
  $("hint").disabled = hintsLeft === 0;
  $("hint").textContent = hintsLeft === 0 ? "No more hints" : isDone(challenge) ? "Hint" : `Hint (−${hintCost(challenge)} pts)`;
  $("solve").hidden = item.showSolution === true;
  $("next").hidden = !isDone(challenge);
  $("next").textContent = challenges.every(isDone) ? "See results →" : "Next →";
}

function showOutput(kind, title, lines = []) {
  const output = $("output");
  output.className = `output ${kind}`;
  output.replaceChildren(...(title ? [element("strong", title), ...lines.map((line) => element("p", line))] : []));
}

function highlight() {
  const code = $("code").value;
  const escape = (text) => text.replace(/&/g, "&amp;").replace(/</g, "&lt;");
  let html = "";
  let end = 0;
  for (const match of code.matchAll(TOKENS)) {
    const kind = "sknfb";
    const group = match.slice(1).findIndex((value) => value !== undefined);
    html += escape(code.slice(end, match.index)) + `<span class="${kind[group]}">${escape(match[0])}</span>`;
    end = match.index + match[0].length;
  }
  // The trailing space keeps the last empty line as tall as it is in the textarea
  $("highlight").innerHTML = html + escape(code.slice(end)) + " ";
}

function open(id, focus = true) {
  state.current = id;
  save();
  $("finish").hidden = true;
  $("play").hidden = false;
  $("map").hidden = false;
  $("code").value = itemFor(id).draft;
  highlight();
  renderProgress();
  renderChallenge();
  if (focus) $("title").focus();
}

function goNext() {
  if (challenges.every(isDone)) return showFinish();
  const start = challenges.indexOf(current());
  const ahead = [...challenges.slice(start + 1), ...challenges.slice(0, start + 1)];
  open(ahead.find((c) => !isDone(c)).id);
}

function showFinish() {
  $("play").hidden = true;
  $("map").hidden = true;
  $("finish").hidden = false;
  $("final-score").textContent = score();
  $("final-solved").textContent = `${challenges.filter((c) => itemFor(c.id).solved).length}/${challenges.length}`;
  $("final-shown").textContent = challenges.filter((c) => itemFor(c.id).revealed).length;
  $("final-best").textContent = state.best;
  $("finish-title").focus();
}

function resetAll() {
  state = emptyState();
  open(challenges[0].id);
}

function insert(symbol) {
  const code = $("code");
  const text = /^[a-z]+$/.test(symbol) ? ` ${symbol} ` : symbol;
  code.setRangeText(text, code.selectionStart, code.selectionEnd, "end");
  code.dispatchEvent(new Event("input"));
  code.focus();
}

function currentTheme() {
  return document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
}

function labelTheme() {
  $("theme").textContent = currentTheme() === "dark" ? "Light" : "Dark";
  $("theme").setAttribute("aria-label", `Switch to the ${$("theme").textContent.toLowerCase()} theme`);
}

function bind() {
  $("run").addEventListener("click", run);
  $("hint").addEventListener("click", takeHint);
  $("solve").addEventListener("click", revealSolution);
  $("next").addEventListener("click", goNext);
  $("retry").addEventListener("click", startWorker);
  $("review").addEventListener("click", () => open(challenges[0].id));
  $("again").addEventListener("click", resetAll);
  $("reset").addEventListener("click", () => $("confirm").showModal());
  $("confirm").addEventListener("close", () => {
    if ($("confirm").returnValue === "reset") resetAll();
    $("confirm").returnValue = "";
  });
  $("code").addEventListener("input", () => {
    itemFor(state.current).draft = $("code").value;
    highlight();
    save();
  });
  $("code").addEventListener("keydown", (event) => {
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
      event.preventDefault();
      run();
    }
  });
  for (const symbol of SYMBOLS) {
    const button = element("button", symbol);
    button.type = "button";
    button.addEventListener("click", () => insert(symbol));
    $("symbols").append(button);
  }
  $("theme").addEventListener("click", () => {
    const theme = currentTheme() === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = theme;
    try {
      localStorage.setItem(THEME_KEY, theme);
    } catch {
      $("storage-note").hidden = false;
    }
    labelTheme();
  });
  labelTheme();
}

async function main() {
  const response = await fetch("challenges.json");
  ({ levels, challenges } = await response.json());
  restore();
  bind();
  if (!challenges.some((c) => c.id === state.current)) state.current = challenges[0].id;
  open(state.current, false);
  startWorker();
}

main().catch(() => {
  setEngine("The challenges did not load. Serve this folder over HTTP and try again.", true);
  $("retry").onclick = () => location.reload();
});

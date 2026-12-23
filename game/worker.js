// Runs Python away from the page, so that an endless loop can be stopped by ending this worker.
const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";

let checker;

async function start() {
  const { loadPyodide } = await import(PYODIDE_URL + "pyodide.mjs");
  const pyodide = await loadPyodide({ indexURL: PYODIDE_URL });
  self.postMessage({ type: "progress", text: "Loading the challenges" });
  for (const name of ["checker.py", "challenges.json"]) {
    const response = await fetch(name);
    if (!response.ok) throw new Error(`${name}: HTTP ${response.status}`);
    pyodide.FS.writeFile(name, await response.text());
  }
  pyodide.runPython("import sys; sys.path.insert(0, '.')");
  checker = pyodide.pyimport("checker");
  self.postMessage({ type: "ready", previews: JSON.parse(checker.previews_json()) });
}

self.onmessage = ({ data }) => {
  let result;
  let crashed = false;
  try {
    result = JSON.parse(checker.check_json(data.challenge, data.code));
  } catch (error) {
    // The checker catches Python exceptions, so this is the interpreter itself failing
    crashed = true;
    result = { status: "error", message: String(error.message || error).slice(-600) };
  }
  self.postMessage({ type: "result", run: data.run, result, crashed });
};

start().catch((error) => self.postMessage({ type: "failed", message: String(error.message || error) }));

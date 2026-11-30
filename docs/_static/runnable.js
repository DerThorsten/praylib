// Run buttons for the praylib snippets of the docs (code blocks with the class
// praylib-run): pyjs runs them in this page, on a canvas below the snippet.
//
// pyjs, praylib and numpy come from the examples page these docs are part of
// (<docs root>/../: its config.json lists them); loaded on the first run, once
// per page. raylib has one window: running a snippet stops the one running.

const ROOT = new URL(document.documentElement.dataset.content_root ?? "./", location.href);
const PAGE = new URL("../", ROOT);

// python: run a snippet on a canvas (a running one is stopped first)
const SETUP = `
import warnings
import pyjs
import praylib
import praylib.raylib

def _praylib_docs_run(code, canvas_id):
    if praylib.is_window_ready():
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            pyjs.cancel_main_loop()
        praylib.close_window()
    praylib.raylib._clear_audio_callbacks()
    if praylib.is_audio_device_ready():
        praylib.close_audio_device()
    pyjs.set_canvas(pyjs.js.document.getElementById(canvas_id))
    exec(compile(code, "<snippet>", "exec"), {"__name__": "__main__"})
`;

let pyjsPromise = null;
let currentStatus = null; // the status line of the running snippet

function setStatus(text, isError = false) {
  if (!currentStatus) return;
  currentStatus.textContent = text;
  currentStatus.classList.toggle("error", isError);
  currentStatus.hidden = !text;
}

/** the pyjs runtime of this page, with praylib (created on the first run) */
function getPyjs() {
  pyjsPromise ??= (async () => {
    const configUrl = new URL("config.json", PAGE);
    const response = await fetch(configUrl, { cache: "no-cache" });
    if (!response.ok || !response.headers.get("content-type")?.includes("json")) {
      throw new Error(
        `no praylib page at ${PAGE.href} (${configUrl.href}: ${response.status}).\n` +
        "The Run buttons need the docs inside the examples page: `pixi run web-dev`, " +
        "then open http://localhost:8000/docs/"
      );
    }
    const config = await response.json();
    const absolute = (url) => new URL(url, PAGE).href;
    const { initializePyjsRuntime } = await import(absolute(config.pyjs));
    const options = {
      urls: config.urls.map(absolute),
      // praylib itself when the page has a local build (an archive into site-packages),
      // not the examples' code
      archives: config.archives
        .filter(({ path }) => path.startsWith("/lib/"))
        .map(({ url, path }) => ({ url: absolute(url), path, cache: true })),
      onProgress: ({ item, phase }) => setStatus(`${phase} ${item.split("/").pop()}…`),
    };
    if (config.packages.length) options.packages = config.packages;
    const pyjs = await initializePyjsRuntime(options);
    await pyjs.runPythonAsync(SETUP);
    // an error in a frame (praylib.set_main_loop_callback stops the loop)
    globalThis.praylibError = (text) => setStatus(text, true);
    return pyjs;
  })();
  return pyjsPromise;
}

async function run(code, canvas, status, button) {
  currentStatus = status;
  button.disabled = true;
  canvas.hidden = false;
  setStatus(pyjsPromise ? "" : "loading python and praylib…");
  try {
    const pyjs = await getPyjs();
    setStatus("");
    await pyjs.runPythonAsync(`_praylib_docs_run(${JSON.stringify(code)}, ${JSON.stringify(canvas.id)})`);
    canvas.focus({ preventScroll: true }); // keys go to the snippet
    console.info("praylib snippet running:", canvas.id);
  } catch (e) {
    setStatus(String(e?.message ?? e), true);
  } finally {
    button.disabled = false;
  }
}

/** make a code box editable in place (plain text, Tab = 4 spaces) */
function makeEditable(pre, onRun, onEdit) {
  pre.contentEditable = "plaintext-only";
  if (pre.contentEditable !== "plaintext-only") return; // (read-only without plaintext-only)
  pre.spellcheck = false;
  pre.classList.add("praylib-editable");
  pre.addEventListener("input", onEdit);
  pre.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
      e.preventDefault();
      onRun();
    } else if (e.key === "Tab") {
      e.preventDefault();
      document.execCommand("insertText", false, "    ");
    } else if (e.key === "Enter") {
      e.preventDefault();
      document.execCommand("insertText", false, "\n");
    }
  });
}

// disable_cursor(): raylib asks for the pointer lock on every input event; only an
// event on the snippet's canvas may grant it (not a click on a link or a Run button)
let inputTarget = null;
for (const type of ["mousedown", "pointerdown", "touchstart", "keydown"]) {
  window.addEventListener(type, (e) => { inputTarget = e.target; }, true);
}
const requestPointerLock = HTMLCanvasElement.prototype.requestPointerLock;
HTMLCanvasElement.prototype.requestPointerLock = function (...args) {
  if (inputTarget !== this) return Promise.resolve();
  return requestPointerLock.apply(this, args);
};

// browsers grant the pointer lock only after a click: not an error
window.addEventListener("unhandledrejection", (e) => {
  if (/pointer ?lock/i.test(String(e.reason?.message ?? e.reason))) e.preventDefault();
});

document.querySelectorAll("div.praylib-run").forEach((block, i) => {
  const pre = block.querySelector("pre");
  const original = pre.innerHTML; // with the highlighting, for reset

  const bar = document.createElement("div");
  bar.className = "praylib-run-bar";
  const button = document.createElement("button");
  button.textContent = "▶ Run";
  button.title = "run this snippet here, in your browser (Ctrl+Enter)";
  const reset = document.createElement("button");
  reset.textContent = "Reset";
  reset.title = "restore the original code";
  reset.hidden = true;
  bar.append(button, reset);

  const canvas = document.createElement("canvas");
  canvas.id = `praylib-snippet-${i}`;
  canvas.className = "praylib-run-canvas";
  canvas.tabIndex = 0;
  canvas.hidden = true;
  canvas.addEventListener("contextmenu", (e) => e.preventDefault());
  const status = document.createElement("pre");
  status.className = "praylib-run-status";
  status.hidden = true;

  const runIt = () => run(pre.innerText, canvas, status, button);
  button.addEventListener("click", runIt);
  reset.addEventListener("click", () => {
    pre.innerHTML = original;
    reset.hidden = true;
  });
  makeEditable(pre, runIt, () => { reset.hidden = false; });
  block.after(bar, status, canvas);
});

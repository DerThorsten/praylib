// The code pane: edit the running example (/app/<entry>.py) with Monaco and run it
// again without reloading the page.
//
// * Run (button, Ctrl/Cmd+Enter or Ctrl/Cmd+S): writes the file, stops the running
//   example (closes its window) and starts it again (_praylib_run, main.js)
// * python errors (of the start or of a frame: praylib.set_main_loop_callback calls
//   globalThis.praylibError) show below the editor
// * edits that were run are kept for the next visit (localStorage); Revert drops them

const MONACO = "https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.52.2";
const EDITS_KEY = "praylib-code-edits"; // {path: {original, text}}

const $ = (id) => document.getElementById(id);

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const s = document.createElement("script");
    s.src = src;
    s.onload = resolve;
    s.onerror = () => reject(new Error(`cannot load ${src}`));
    document.head.appendChild(s);
  });
}

let monacoLoading = null;

/** monaco from cdnjs (several MB, loaded once), or null: then a textarea */
function loadMonaco() {
  monacoLoading ??= (async () => {
    try {
      await loadScript(`${MONACO}/min/vs/loader.min.js`);
      // the worker comes from another origin: start it via a data url
      window.MonacoEnvironment = {
        getWorkerUrl: () =>
          "data:text/javascript;charset=utf-8," +
          encodeURIComponent(
            `self.MonacoEnvironment = { baseUrl: "${MONACO}/min/" };` +
              `importScripts("${MONACO}/min/vs/base/worker/workerMain.js");`
          ),
      };
      window.require.config({ paths: { vs: `${MONACO}/min/vs` } });
      return await new Promise((resolve, reject) => {
        setTimeout(() => reject(new Error("loading monaco timed out")), 60_000);
        window.require(["vs/editor/editor.main"], () => resolve(window.monaco), reject);
      });
    } catch (e) {
      console.warn("monaco not available, using a textarea", e);
      return null;
    }
  })();
  return monacoLoading;
}

function monacoEditor(monaco, parent, onRun) {
  // Monokai (as the page and the docs)
  monaco.editor.defineTheme("praylib", {
    base: "vs-dark", inherit: true,
    rules: [
      { token: "", foreground: "F8F8F2", background: "272822" },
      { token: "comment", foreground: "75715E" },
      { token: "string", foreground: "E6DB74" },
      { token: "number", foreground: "AE81FF" },
      { token: "keyword", foreground: "F92672" },
      { token: "operator", foreground: "F92672" },
      { token: "type", foreground: "66D9EF", fontStyle: "italic" },
      { token: "identifier", foreground: "F8F8F2" },
      { token: "delimiter", foreground: "F8F8F2" },
      { token: "tag", foreground: "F92672" },
      { token: "attribute.name", foreground: "A6E22E" },
    ],
    colors: {
      "editor.background": "#272822",
      "editor.foreground": "#F8F8F2",
      "editor.lineHighlightBackground": "#3E3D32",
      "editor.selectionBackground": "#49483E",
      "editorCursor.foreground": "#F8F8F0",
      "editorLineNumber.foreground": "#75715E",
      "editorLineNumber.activeForeground": "#F8F8F2",
      "editorIndentGuide.background1": "#3B3A32",
      "editorWhitespace.foreground": "#3B3A32",
      "editorWidget.background": "#1E1F1C",
      "editorSuggestWidget.background": "#1E1F1C",
      "editorSuggestWidget.selectedBackground": "#49483E",
      "scrollbarSlider.background": "#49483E88",
    },
  });
  const editor = monaco.editor.create(parent, {
    language: "python", theme: "praylib", automaticLayout: true,
    minimap: { enabled: false }, fontSize: 13, scrollBeyondLastLine: false, tabSize: 4,
  });
  editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter, onRun);
  editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS, onRun);
  return {
    get: () => editor.getValue(),
    set: (text) => editor.setValue(text),
    focus: () => editor.focus(),
    onChange: (fn) => editor.onDidChangeModelContent(fn),
  };
}

function textareaEditor(parent, onRun) {
  const ta = document.createElement("textarea");
  ta.className = "code-fallback";
  ta.spellcheck = false;
  parent.appendChild(ta);
  ta.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && (e.key === "Enter" || e.key === "s")) { e.preventDefault(); onRun(); }
    if (e.key === "Tab") { e.preventDefault(); ta.setRangeText("    ", ta.selectionStart, ta.selectionEnd, "end"); }
  });
  return {
    get: () => ta.value,
    set: (text) => { ta.value = text; },
    focus: () => ta.focus(),
    onChange: (fn) => ta.addEventListener("input", fn),
  };
}

const SIZE_KEY = "praylib-code-size"; // {width, height} the user dragged (px)

/** the handle on the code pane's edge: drag to resize it (its width when beside the
 * canvas, its height when below it: narrow screens); the size is remembered */
function setupResizer(pane) {
  const handle = $("code-resizer");
  const stacked = () => getComputedStyle(pane.parentElement).flexDirection === "column";
  let size = {};
  try { size = JSON.parse(localStorage.getItem(SIZE_KEY)) || {}; } catch (e) { /* defaults */ }
  const apply = () => {
    if (size.width) pane.style.setProperty("--code-width", `${size.width}px`);
    if (size.height) pane.style.setProperty("--code-height", `${size.height}px`);
  };
  apply();

  let dragging = null; // the pointer id
  handle.addEventListener("pointerdown", (e) => {
    dragging = e.pointerId;
    try { handle.setPointerCapture(e.pointerId); } catch (err) { /* not needed */ }
    handle.classList.add("dragging");
    e.preventDefault();
  });
  // (moves from window: pointer capture of touches differs between browsers)
  window.addEventListener("pointermove", (e) => {
    if (e.pointerId !== dragging) return;
    const rect = pane.getBoundingClientRect();
    if (stacked()) {
      size.height = Math.max(160, Math.min(rect.bottom - e.clientY, window.innerHeight * 0.9));
    } else {
      size.width = Math.max(240, Math.min(rect.right - e.clientX, window.innerWidth - 160));
    }
    apply();
    e.preventDefault();
  }, { passive: false });
  const done = (e) => {
    if (e.pointerId !== dragging) return;
    dragging = null;
    handle.classList.remove("dragging");
    try { localStorage.setItem(SIZE_KEY, JSON.stringify(size)); } catch (err) { /* not kept */ }
  };
  window.addEventListener("pointerup", done);
  window.addEventListener("pointercancel", done);
}

function loadEdits() {
  try { return JSON.parse(localStorage.getItem(EDITS_KEY)) || {}; } catch (e) { return {}; }
}

function saveEdits(edits) {
  try { localStorage.setItem(EDITS_KEY, JSON.stringify(edits)); } catch (e) { /* not kept */ }
}

/** the code pane; call after python started. load(path) before each example starts */
export function setupEditor(pyjs) {
  const fs = pyjs.FS;
  let path, entry, original, saved; // the file shown, its original, the text in the file system
  let editor = null;
  const originals = {}; // path: the original text (before kept edits were written)

  /** show the file `path` (an edit run on an earlier visit, on this very original:
   * into the file system first) */
  function load(newPath) {
    path = newPath;
    entry = path.split("/").pop();
    originals[path] ??= fs.readFile(path, { encoding: "utf8" });
    original = originals[path];
    saved = fs.readFile(path, { encoding: "utf8" });
    const edit = loadEdits()[path];
    if (edit && edit.original === original && saved === original) {
      fs.writeFile(path, edit.text);
      saved = edit.text;
    }
    if (editor) editor.set(saved);
    showError(null);
    updateLabel();
  }

  function keepEdit(text) {
    const edits = loadEdits();
    if (text === original) delete edits[path];
    else edits[path] = { original, text };
    saveEdits(edits);
  }

  function showError(text) {
    $("code-error").textContent = text || "";
    $("code-error").hidden = !text;
    if (text && $("code").hidden) open();
  }

  function updateLabel() {
    if (!path) return;
    const text = editor ? editor.get() : saved;
    $("code-file").textContent = entry + (text !== original ? " ●" : "");
  }

  async function run() {
    if (!editor) return;
    const text = editor.get();
    fs.writeFile(path, text);
    saved = text;
    keepEdit(text);
    showError(null);
    try {
      await pyjs.runPythonAsync(`_praylib_run(${JSON.stringify(entry)})`);
      await pyjs.saveBytecode();
    } catch (e) {
      showError(String(e?.message ?? e));
    }
    updateLabel();
    $("canvas").focus({ preventScroll: true }); // keys go to the example again
  }

  function revert() {
    if (editor) editor.set(original);
    updateLabel();
  }

  async function open() {
    $("code").hidden = false;
    $("code-toggle").classList.add("active");
    if (!editor) {
      $("code-file").textContent = "loading the editor…";
      const monaco = await loadMonaco();
      if (!editor) {
        editor = monaco ? monacoEditor(monaco, $("code-editor"), run) : textareaEditor($("code-editor"), run);
        editor.set(saved);
        editor.onChange(updateLabel);
        $("code-run").disabled = false;
        $("code-revert").disabled = false;
      }
    }
    updateLabel();
    editor.focus();
  }

  function close() {
    $("code").hidden = true;
    $("code-toggle").classList.remove("active");
  }

  setupResizer($("code"));
  $("code-toggle").addEventListener("click", () => ($("code").hidden ? open() : close()));
  $("code-close").addEventListener("click", close);
  $("code-run").addEventListener("click", run);
  $("code-revert").addEventListener("click", revert);
  globalThis.praylibError = (text) => showError(text); // errors in a frame (praylib.main_loop)

  return {
    load,
    showError,
    // fetch monaco in the background: the first open is instant
    preload: () => (window.requestIdleCallback ?? ((fn) => setTimeout(fn, 1000)))(() => loadMonaco()),
  };
}

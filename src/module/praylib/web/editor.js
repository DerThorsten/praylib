// The code pane (the editor option): edit the running program's files (/app) with
// Monaco and run it again without reloading the page.
//
// * a file tree on the left, when there is more than the entry file
// * Run (button, Ctrl/Cmd+Enter or Ctrl/Cmd+S): writes the edited files, stops the
//   running program (closes its window) and starts it again (_praylib_run, main.js)
// * python errors (main.js' showError) show below the editor
// * every edit is saved in the browser as it is typed (localStorage) and is there
//   again on the next visit; Revert: the original of the file shown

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
  const languages = { py: "python", json: "json", md: "markdown" };
  return {
    get: () => editor.getValue(),
    set: (text, path) => {
      monaco.editor.setModelLanguage(editor.getModel(), languages[path.split(".").pop()] ?? "plaintext");
      editor.setValue(text);
    },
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
    set: (text) => { ta.value = text; ta.dispatchEvent(new Event("input")); },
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

const ROOT = "/app";
const TEXT = /\.(py|txt|md|json|toml|cfg|ini|csv|fs|vs|glsl|frag|vert)$/i;

/** the text files below `dir`, without the paths in `skip` */
function textFiles(fs, dir, skip) {
  const files = [];
  for (const name of fs.readdir(dir).sort()) {
    if (name.startsWith(".") || name === "__pycache__") continue;
    const path = `${dir}/${name}`;
    if (fs.isDir(fs.stat(path).mode)) files.push(...textFiles(fs, path, skip));
    else if (TEXT.test(name) && !skip.has(path)) files.push(path);
  }
  return files;
}

/** the file tree: a folder (details) per directory; show(path) on a click */
function buildTree(nav, paths, show) {
  nav.replaceChildren();
  const folders = new Map([["", nav]]);
  const folder = (dir) => {
    if (!folders.has(dir)) {
      const details = document.createElement("details");
      const summary = document.createElement("summary");
      summary.textContent = dir.split("/").pop();
      details.open = true;
      details.append(summary);
      folder(dir.split("/").slice(0, -1).join("/")).append(details);
      folders.set(dir, details);
    }
    return folders.get(dir);
  };
  for (const path of paths) {
    const parts = path.slice(ROOT.length + 1).split("/");
    const a = document.createElement("a");
    a.textContent = parts.pop();
    a.dataset.path = path;
    a.addEventListener("click", () => show(path));
    folder(parts.join("/")).append(a);
  }
  nav.hidden = paths.length < 2;
}

/** the code pane; call after python started. load(path) before each entry starts.
 * entries: the page's entries (of them only the running one is in the file tree) */
export function setupEditor(pyjs, entries) {
  const fs = pyjs.FS;
  const read = (p) => fs.readFile(p, { encoding: "utf8" });
  let entry, path; // the entry running, the file shown
  let editor = null;
  const originals = {}; // path: the original text (before kept edits were written)
  let texts = {}; // path: its text now (of the files seen); the shown one: in the editor

  const textOf = (p) => (p === path && editor ? editor.get() : texts[p]);
  const edited = (p) => p in texts && textOf(p) !== originals[p];

  /** the entry `newEntry` starts: its files in the tree, edits run on an earlier
   * visit (on these very originals) into the file system */
  function load(newEntry) {
    entry = newEntry;
    path = null;
    texts = {};
    const others = new Set(entries.map((e) => `${ROOT}/${e}`).filter((p) => p !== entry));
    const files = textFiles(fs, ROOT, others);
    for (const [p, edit] of Object.entries(loadEdits())) {
      if (!files.includes(p)) continue;
      originals[p] ??= read(p);
      if (edit.original === originals[p] && read(p) === originals[p]) fs.writeFile(p, edit.text);
      texts[p] = read(p);
    }
    buildTree($("code-files"), files, show);
    showError(null);
    show(entry);
  }

  /** the file `newPath` in the editor (the text of the last one is kept) */
  function show(newPath) {
    if (editor && path) texts[path] = editor.get();
    path = newPath;
    originals[path] ??= read(path);
    texts[path] ??= read(path);
    if (editor) editor.set(texts[path], path);
    update();
  }

  /** the label and the tree: the file shown, "●" for edited files */
  function update() {
    if (!path) return;
    $("code-file").textContent = path.slice(ROOT.length + 1) + (edited(path) ? " ●" : "");
    for (const a of $("code-files").querySelectorAll("a")) {
      a.classList.toggle("current", a.dataset.path === path);
      a.classList.toggle("edited", edited(a.dataset.path));
    }
  }

  /** the edits into the browser's storage: there again on the next visit */
  function keep() {
    const edits = loadEdits();
    for (const p of Object.keys(texts)) {
      if (edited(p)) edits[p] = { original: originals[p], text: textOf(p) };
      else delete edits[p];
    }
    saveEdits(edits);
  }

  function showError(text) {
    $("code-error").textContent = text || "";
    $("code-error").hidden = !text;
    if (text && $("code").hidden) open();
  }

  /** all edited files into the file system (kept for the next visit), the entry again */
  async function run() {
    if (!editor) return;
    texts[path] = editor.get();
    for (const [p, text] of Object.entries(texts)) fs.writeFile(p, text);
    keep();
    showError(null);
    try {
      await pyjs.runPythonAsync(`_praylib_run(${JSON.stringify(entry.slice(ROOT.length + 1))})`);
      await pyjs.saveBytecode();
    } catch (e) {
      showError(String(e?.message ?? e));
    }
    update();
    $("canvas").focus({ preventScroll: true }); // keys go to the program again
  }

  function revert() {
    if (editor) editor.set(originals[path], path);
    update();
  }

  async function open() {
    $("code").hidden = false;
    $("code-toggle").classList.add("active");
    if (!editor) {
      $("code-file").textContent = "loading the editor…";
      const monaco = await loadMonaco();
      if (!editor) {
        editor = monaco ? monacoEditor(monaco, $("code-editor"), run) : textareaEditor($("code-editor"), run);
        editor.set(texts[path], path);
        editor.onChange(() => { update(); keep(); });
        $("code-run").disabled = false;
        $("code-revert").disabled = false;
      }
    }
    update();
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

  return {
    load,
    showError,
    // fetch monaco in the background: the first open is instant
    preload: () => (window.requestIdleCallback ?? ((fn) => setTimeout(fn, 1000)))(() => loadMonaco()),
  };
}

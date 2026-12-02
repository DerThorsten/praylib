// Starts a praylib program with pyjs. config.json is written by praylib.deploy:
// what to load, and config.page: what the page looks like (deploy.py's OPTIONS).
// ?main=<file>.py selects the entry (one of config.entries).
//
// The page tells what happens with events on window (for a js file of your own):
//   praylib:progress  detail: {item, phase, done, total, fraction (0..1), text}
//   praylib:ready     the program runs
//   praylib:error     detail: {text}: loading failed, or a python error
// The loading bar below is a listener of these, as any other.
//
// With the gallery (config.page.gallery): a tree of the entries on the left (category
// = the name's first word, a sub-folder for a next word shared by several: core >
// input > keys). Switching entries (gallery, ◀ ↻ ▶, Alt+P / Alt+R / Alt+N, back /
// forward) happens in the running page: only the archives the entry still needs
// are fetched.

const $ = (id) => document.getElementById(id);
const CATEGORY_ORDER = ["praylib", "core", "shapes", "textures", "text", "models", "shaders", "audio"];
const TITLE = document.title;
const emit = (name, detail = {}) => window.dispatchEvent(new CustomEvent(`praylib:${name}`, { detail }));

function status(text, isError = false) {
  $("status").textContent = text;
  $("status").classList.toggle("error", isError);
}

/** the loading screen: the splash image, a bar, the current step; gone when the
 * program runs. A failed load shows its error there. */
function setupLoading(page) {
  const box = $("loading");
  if (page.splash) {
    $("splash").src = page.splash;
    $("splash").hidden = false;
  }
  box.hidden = false;
  window.addEventListener("praylib:progress", (e) => {
    $("loading-bar").style.width = `${Math.round(100 * e.detail.fraction)}%`;
    $("loading-step").textContent = e.detail.text;
  });
  window.addEventListener("praylib:ready", () => { box.hidden = true; });
  window.addEventListener("praylib:error", (e) => {
    box.classList.add("error");
    $("loading-step").textContent = e.detail.text;
  });
}

/** pyjs' progress -> praylib:progress events. fraction: the bytes downloaded of
 * `size` (about what a first visit downloads); it never goes back */
function progressReporter(size) {
  const downloaded = new Map(); // item: bytes
  let fraction = 0;
  return ({ item, phase, done, total }) => {
    if (phase === "download") downloaded.set(item, done);
    let bytes = 0;
    for (const n of downloaded.values()) bytes += n;
    // (python starting: all is there, also on a visit with everything cached)
    const now = phase === "start" || phase === "link" ? 0.95 : Math.min(0.9, size ? bytes / size : 0);
    fraction = Math.max(fraction, now);
    emit("progress", { item, phase, done, total, fraction, text: `${phase} ${item.split("/").pop()}…` });
  };
}

/** the canvas in the stage. fixed: its own size (css); fit: scaled to the stage,
 * its aspect kept; resize: resize(width, height) makes its resolution the stage's.
 * The element itself is sized: raylib maps the mouse / touches by its css size. */
function setupCanvas(mode, resize) {
  document.body.classList.add(`canvas-${mode}`);
  if (mode === "fixed") return;
  const stage = $("stage");
  const canvas = $("canvas");
  const layout = () => {
    const style = getComputedStyle(stage);
    const width = Math.floor(stage.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight));
    const height = Math.floor(stage.clientHeight - parseFloat(style.paddingTop) - parseFloat(style.paddingBottom));
    if (width <= 0 || height <= 0 || !canvas.width || !canvas.height) return;
    if (mode === "resize") resize(width, height);
    const scale = mode === "resize" ? 1 : Math.min(width / canvas.width, height / canvas.height);
    canvas.style.width = `${mode === "resize" ? width : Math.floor(canvas.width * scale)}px`;
    canvas.style.height = `${mode === "resize" ? height : Math.floor(canvas.height * scale)}px`;
  };
  new ResizeObserver(layout).observe(stage);
  // (the program sets the canvas' resolution: init_window, set_window_size)
  new MutationObserver(layout).observe(canvas, { attributes: true, attributeFilter: ["width", "height"] });
}

/** fullscreen: the stage (so the canvas is sized there as in the page).
 * globalThis.praylibFullscreen is what praylib.toggle_fullscreen() calls. */
function setupFullscreen(button) {
  const stage = $("stage");
  const request = stage.requestFullscreen ?? stage.webkitRequestFullscreen;
  const active = () => (document.fullscreenElement ?? document.webkitFullscreenElement) === stage;
  const toggle = () => {
    if (active()) (document.exitFullscreen ?? document.webkitExitFullscreen).call(document);
    // (browsers want a click or key press shortly before)
    else Promise.resolve(request?.call(stage)).catch((e) => console.info("fullscreen not granted:", e?.message ?? e));
    $("canvas").focus({ preventScroll: true });
  };
  globalThis.praylibFullscreen = { toggle, active };
  if (button && request) {
    $("fullscreen").hidden = false;
    $("fullscreen").addEventListener("click", toggle);
  }
}

/** the gallery: a tree of the entries; select(entry) on a click */
function buildGallery(entries, select) {
  const nav = $("gallery");
  const categories = new Map();
  for (const entry of entries) {
    const words = entry.replace(/\.py$/, "").split("_");
    const category = words.length > 1 ? words.shift() : "examples";
    if (!categories.has(category)) categories.set(category, []);
    categories.get(category).push({ entry, words });
  }
  const rank = (c) => (CATEGORY_ORDER.includes(c) ? CATEGORY_ORDER.indexOf(c) : CATEGORY_ORDER.length);

  const link = (entry, label) => {
    const a = document.createElement("a");
    a.href = `?main=${encodeURIComponent(entry)}`;
    a.textContent = label;
    a.title = entry;
    a.dataset.entry = entry;
    a.addEventListener("click", (e) => {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return; // (a new tab)
      e.preventDefault();
      select(entry);
    });
    return a;
  };
  const folder = (name, parent) => {
    const details = document.createElement("details");
    const summary = document.createElement("summary");
    summary.textContent = name;
    details.append(summary);
    parent.append(details);
    return details;
  };

  for (const category of [...categories.keys()].sort((a, b) => rank(a) - rank(b) || a.localeCompare(b))) {
    const items = categories.get(category);
    const node = folder(category, nav);
    node.classList.add("category");
    // a sub-folder for a first word shared by 2+ entries (that have more words)
    const counts = {};
    for (const { words } of items) if (words.length > 1) counts[words[0]] = (counts[words[0]] ?? 0) + 1;
    const children = new Map(); // name: an entry, or a list of them (a sub-folder)
    for (const item of items) {
      if (counts[item.words[0]] > 1 && item.words.length > 1) {
        const key = `${item.words[0]}/`;
        if (!children.has(key)) children.set(key, []);
        children.get(key).push(item);
      } else {
        children.set(item.words.join(" "), item);
      }
    }
    for (const [name, child] of [...children].sort(([a], [b]) => a.localeCompare(b))) {
      if (Array.isArray(child)) {
        const sub = folder(name.slice(0, -1), node);
        for (const { entry, words } of child) sub.append(link(entry, words.slice(1).join(" ")));
      } else {
        node.append(link(child.entry, name));
      }
    }
  }
  nav.hidden = false;

  // narrow screens: the gallery is an overlay, opened by the Examples button
  const toggle = $("gallery-toggle");
  toggle.hidden = false;
  toggle.addEventListener("click", () => {
    const open = document.body.classList.toggle("gallery-open");
    toggle.classList.toggle("active", open);
    if (open) nav.querySelector("a.current")?.scrollIntoView({ block: "center" });
  });
}

/** the current entry in the gallery: highlighted, its folders open, in view */
function markCurrent(entry) {
  const nav = $("gallery");
  for (const a of nav.querySelectorAll("a")) a.classList.toggle("current", a.dataset.entry === entry);
  const current = nav.querySelector("a.current");
  for (let node = current?.parentElement; node && node !== nav; node = node.parentElement) {
    if (node.tagName === "DETAILS") node.open = true;
  }
  current?.scrollIntoView({ block: "nearest" });
}

/** python: the code dir is unpacked at /app (working dir, on sys.path);
 * _praylib_run(entry) (re)starts an entry: a running one is stopped first (its
 * window, its audio), the modules of /app are imported again (edited in the page);
 * _praylib_resize: the window as large as the stage (canvas: resize) */
const SETUP = `
import os, runpy, sys, warnings
import pyjs
import praylib
import praylib.raylib
sys.path.insert(0, "/app")
os.chdir("/app")
pyjs.set_canvas(pyjs.js.document.getElementById("canvas"))

def _praylib_run(entry):
    if praylib.is_window_ready():
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            pyjs.cancel_main_loop()
        praylib.close_window()
    praylib.raylib._clear_audio_callbacks()
    if praylib.is_audio_device_ready():
        praylib.close_audio_device()
    os.chdir("/app")
    sys.argv = [entry]
    for name, module in list(sys.modules.items()):
        # (a package without __init__.py has no file, only a path)
        places = [getattr(module, "__file__", None) or "", *getattr(module, "__path__", [])]
        if any(place.startswith("/app/") for place in places):
            del sys.modules[name]
    runpy.run_path(entry, run_name="__main__")

def _praylib_resize(width, height):
    size = praylib.get_screen_width(), praylib.get_screen_height()
    if praylib.is_window_ready() and size != (width, height):
        praylib.set_window_size(width, height)
`;

async function main() {
  const config = await (await fetch("config.json", { cache: "no-cache" })).json();
  const page = config.page;
  const absolute = (url) => new URL(url, location.href).href;
  const entryOf = () => {
    const requested = new URLSearchParams(location.search).get("main");
    return config.entries.includes(requested) ? requested : config.main;
  };
  // resources/<p>/ archives for every prefix p of an entry's name at a "_"
  // (models_loading.py: resources/models/, resources/models_loading/)
  const archivesOf = (entry) => {
    const parts = entry.replace(/\.py$/, "").split("_");
    return parts.map((_, i) => config.prefix_archives?.[parts.slice(0, i + 1).join("_")]).filter(Boolean);
  };
  const toArchive = ({ url, path }) => ({ url: absolute(url), path, cache: true });
  const gallery = page.gallery && config.entries.length > 1;
  const titleOf = (entry) => (gallery ? `${entry.replace(/\.py$/, "")} - ${TITLE}` : TITLE);

  let pyjs = null;
  let editor = null;
  let current = null;
  const unpacked = new Set(); // archive urls in the file system
  let queue = Promise.resolve(); // starts, one after the other

  // the page, as the options say
  $("code-toggle").hidden = !page.editor;
  document.querySelector("header").hidden = !(gallery || page.editor);
  if (page.loading) setupLoading(page);
  setupCanvas(page.canvas, (width, height) => pyjs?.runPython(`_praylib_resize(${width}, ${height})`));
  setupFullscreen(page.fullscreen);

  /** a python error (of the start, or of a frame: praylib.set_main_loop_callback
   * calls globalThis.praylibError): in the code pane, without the editor over the canvas */
  function showError(text) {
    if (editor) editor.showError(text);
    status(editor ? "a python error, see the code pane" : text, true);
    emit("error", { text });
  }
  globalThis.praylibError = showError;

  /** (re)start `entry` in the running page; push: a new history entry */
  function start(entry, push = true) {
    document.body.classList.remove("gallery-open");
    $("gallery-toggle").classList.remove("active");
    if (document.pointerLockElement) document.exitPointerLock(); // (the mouse of the last one)
    if (push && entry !== current) history.pushState(null, "", `?main=${encodeURIComponent(entry)}`);
    current = entry;
    markCurrent(entry);
    document.title = titleOf(entry);
    queue = queue.then(async () => {
      if (!pyjs || entry !== current) return; // (a later one was selected meanwhile)
      for (const archive of archivesOf(entry).filter((a) => !unpacked.has(a.url))) {
        status(`loading ${archive.url}…`);
        await pyjs.unpackArchive(toArchive(archive));
        unpacked.add(archive.url);
      }
      editor?.load(`/app/${entry}`);
      status("");
      let error = null;
      try {
        await pyjs.runPythonAsync(`_praylib_run(${JSON.stringify(entry)})`);
      } catch (e) {
        error = String(e?.message ?? e);
        console.error(e);
      }
      emit("ready"); // (the loading screen goes, also for the error)
      if (error) showError(error);
      console.info("praylib running:", entry);
      $("canvas").focus({ preventScroll: true }); // keys go to the program
    });
    return queue;
  }

  /** the entry `step` places after the current one, in gallery order */
  function neighbour(step) {
    const order = [...$("gallery").querySelectorAll("a")].map((a) => a.dataset.entry);
    const list = order.length ? order : config.entries;
    return list[(list.indexOf(current) + step + list.length) % list.length];
  }

  if (gallery) buildGallery(config.entries, (entry) => start(entry));
  const first = entryOf();
  current = first;
  markCurrent(first);
  document.title = titleOf(first);

  const onProgress = progressReporter(page.size);
  emit("progress", { item: "python", phase: "download", done: 0, total: 0, fraction: 0, text: "loading python…" });
  const { initializePyjsRuntime } = await import(absolute(config.pyjs));
  const own = archivesOf(first);
  const options = {
    urls: config.urls.map(absolute),
    archives: [...config.archives, ...own].map(toArchive),
    onProgress,
  };
  if (config.packages.length) options.packages = config.packages;
  pyjs = await initializePyjsRuntime(options);
  globalThis.pyjs = pyjs; // for the browser console
  for (const archive of own) unpacked.add(archive.url);

  if (page.editor) {
    const { setupEditor } = await import("./editor.js");
    editor = setupEditor(pyjs, config.entries);
  }
  await pyjs.runPythonAsync(SETUP);
  await start(first, false);
  await pyjs.saveBytecode(); // faster start on the next visit
  editor?.preload();

  window.addEventListener("popstate", () => start(entryOf(), false));
  if (!gallery) return;
  // previous / restart / next: buttons, Alt+P / Alt+R / Alt+N
  $("nav").hidden = false;
  $("prev").addEventListener("click", () => start(neighbour(-1)));
  $("next").addEventListener("click", () => start(neighbour(1)));
  $("restart").addEventListener("click", () => start(current));
  window.addEventListener("keydown", (e) => {
    const action = e.altKey && !e.ctrlKey && !e.metaKey && { KeyP: -1, KeyN: 1, KeyR: 0 }[e.code];
    if (action === undefined || action === false) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    start(action ? neighbour(action) : current);
  }, true);
}

// disable_cursor(): raylib asks for the pointer lock on every input event until it has
// it. Only an event on the canvas itself may grant it: a click on the gallery (the
// next example) must not lock the mouse
let inputTarget = null;
for (const type of ["mousedown", "pointerdown", "touchstart", "keydown"]) {
  window.addEventListener(type, (e) => { inputTarget = e.target; }, true);
}
const requestPointerLock = HTMLCanvasElement.prototype.requestPointerLock;
HTMLCanvasElement.prototype.requestPointerLock = function (...args) {
  if (inputTarget !== this) return Promise.resolve();
  return requestPointerLock.apply(this, args);
};

// browsers grant the pointer lock only after a user gesture (raylib asks again on the
// next input event) and reject the request otherwise: not an error
window.addEventListener("unhandledrejection", (e) => {
  if (/pointer ?lock/i.test(String(e.reason?.message ?? e.reason))) {
    e.preventDefault();
    console.info("pointer lock not granted (needs a click):", e.reason?.message ?? e.reason);
  }
});

main().catch((e) => {
  console.error(e);
  status(`error: ${e?.message ?? e}`, true);
  emit("error", { text: `error: ${e?.message ?? e}` });
});

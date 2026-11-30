// Starts a praylib program with pyjs. config.json is written by praylib.deploy.
// ?main=<file>.py selects the entry (one of config.entries). The gallery on the left
// is a tree of the entries (category = the name's first word, a sub-folder for a
// next word shared by several: core > input > keys). Switching entries (gallery,
// ◀ ↻ ▶, Alt+P / Alt+R / Alt+N, back / forward) happens in the running page: only
// the archives the entry still needs are fetched.

import { setupEditor } from "./editor.js";

const $ = (id) => document.getElementById(id);
const CATEGORY_ORDER = ["praylib", "core", "shapes", "textures", "text", "models", "shaders", "audio"];
const TITLE = document.title;

function status(text, isError = false) {
  $("status").textContent = text;
  $("status").classList.toggle("error", isError);
}

/** the gallery: a tree of the entries (only with more than one entry); select(entry)
 * on a click */
function buildGallery(entries, select) {
  const nav = $("gallery");
  if (entries.length < 2) return;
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
 * window, its audio) */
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
    sys.modules.pop(entry.removesuffix(".py"), None)
    runpy.run_path(entry, run_name="__main__")
`;

async function main() {
  const config = await (await fetch("config.json", { cache: "no-cache" })).json();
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

  let pyjs = null;
  let editor = null;
  let current = null;
  const unpacked = new Set(); // archive urls in the file system
  let queue = Promise.resolve(); // starts, one after the other

  /** (re)start `entry` in the running page; push: a new history entry */
  function start(entry, push = true) {
    document.body.classList.remove("gallery-open");
    $("gallery-toggle").classList.remove("active");
    if (document.pointerLockElement) document.exitPointerLock(); // (the mouse of the last one)
    if (push && entry !== current) history.pushState(null, "", `?main=${encodeURIComponent(entry)}`);
    current = entry;
    markCurrent(entry);
    document.title = `${entry.replace(/\.py$/, "")} - ${TITLE}`;
    queue = queue.then(async () => {
      if (!pyjs || entry !== current) return; // (a later one was selected meanwhile)
      for (const archive of archivesOf(entry).filter((a) => !unpacked.has(a.url))) {
        status(`loading ${archive.url}…`);
        await pyjs.unpackArchive(toArchive(archive));
        unpacked.add(archive.url);
      }
      editor.load(`/app/${entry}`);
      status(`starting ${entry}…`);
      try {
        await pyjs.runPythonAsync(`_praylib_run(${JSON.stringify(entry)})`);
        status("");
      } catch (e) {
        editor.showError(String(e?.message ?? e));
        status("the example raised an error, see the code pane", true);
        console.error(e);
      }
      console.info("praylib running:", entry);
      $("canvas").focus({ preventScroll: true }); // keys go to the example
    });
    return queue;
  }

  /** the entry `step` places after the current one, in gallery order */
  function neighbour(step) {
    const order = [...$("gallery").querySelectorAll("a")].map((a) => a.dataset.entry);
    const list = order.length ? order : config.entries;
    return list[(list.indexOf(current) + step + list.length) % list.length];
  }

  buildGallery(config.entries, (entry) => start(entry));
  const first = entryOf();
  current = first;
  markCurrent(first);
  document.title = `${first.replace(/\.py$/, "")} - ${TITLE}`;

  status("loading python…");
  const { initializePyjsRuntime } = await import(absolute(config.pyjs));
  const own = archivesOf(first);
  const options = {
    urls: config.urls.map(absolute),
    archives: [...config.archives, ...own].map(toArchive),
    onProgress: ({ item, phase }) => status(`${phase} ${item.split("/").pop()}…`),
  };
  if (config.packages.length) options.packages = config.packages;
  pyjs = await initializePyjsRuntime(options);
  globalThis.pyjs = pyjs; // for the browser console
  for (const archive of own) unpacked.add(archive.url);

  editor = setupEditor(pyjs);
  await pyjs.runPythonAsync(SETUP);
  await start(first, false);
  await pyjs.saveBytecode(); // faster start on the next visit
  editor.preload();

  // previous / restart / next: buttons, Alt+P / Alt+R / Alt+N, back / forward
  if (config.entries.length > 1) $("nav").hidden = false;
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
  window.addEventListener("popstate", () => start(entryOf(), false));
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
});

// Starts a praylib program with pyjs. config.json is written by praylib.deploy.
// ?main=<file>.py selects the entry (one of config.entries); the gallery on the left
// lists the entries by category (the name's prefix: core_..., shapes_...).

import { setupEditor } from "./editor.js";

const statusEl = document.getElementById("status");
const CATEGORY_ORDER = ["praylib", "core", "shapes", "textures", "text", "models", "shaders", "audio"];

function status(text, isError = false) {
  statusEl.textContent = text;
  statusEl.classList.toggle("error", isError);
}

/** the gallery: the entries grouped by category (only with more than one entry) */
function showGallery(entries, current) {
  if (entries.length < 2) return;
  const groups = new Map();
  for (const entry of entries) {
    const name = entry.replace(/\.py$/, "");
    const cut = name.indexOf("_");
    const category = cut > 0 ? name.slice(0, cut) : "examples";
    if (!groups.has(category)) groups.set(category, []);
    groups.get(category).push({ entry, label: (cut > 0 ? name.slice(cut + 1) : name).replaceAll("_", " ") });
  }
  const rank = (c) => (CATEGORY_ORDER.includes(c) ? CATEGORY_ORDER.indexOf(c) : CATEGORY_ORDER.length);
  const nav = document.getElementById("gallery");
  for (const category of [...groups.keys()].sort((a, b) => rank(a) - rank(b) || a.localeCompare(b))) {
    const heading = document.createElement("h2");
    heading.textContent = category;
    nav.append(heading);
    for (const { entry, label } of groups.get(category)) {
      const link = document.createElement("a");
      link.href = `?main=${encodeURIComponent(entry)}`;
      link.textContent = label;
      link.title = entry;
      link.classList.toggle("current", entry === current);
      nav.append(link);
    }
  }
  nav.hidden = false;
  nav.querySelector("a.current")?.scrollIntoView({ block: "center" });

  // narrow screens: the gallery is an overlay, opened by the Examples button
  const toggle = document.getElementById("gallery-toggle");
  toggle.hidden = false;
  toggle.addEventListener("click", () => {
    const open = document.body.classList.toggle("gallery-open");
    toggle.classList.toggle("active", open);
    if (open) nav.querySelector("a.current")?.scrollIntoView({ block: "center" });
  });
}

/** python: the code dir is unpacked at /app (working dir, on sys.path);
 * _praylib_run(entry) (re)starts an entry: a running one is stopped first */
const SETUP = `
import os, runpy, sys, warnings
import pyjs
import praylib
sys.path.insert(0, "/app")
os.chdir("/app")
pyjs.set_canvas(pyjs.js.document.getElementById("canvas"))

def _praylib_run(entry):
    if praylib.is_window_ready():
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            pyjs.cancel_main_loop()
        praylib.close_window()
    sys.argv = [entry]
    sys.modules.pop(entry.removesuffix(".py"), None)
    runpy.run_path(entry, run_name="__main__")
`;

async function main() {
  const config = await (await fetch("config.json", { cache: "no-cache" })).json();
  const absolute = (url) => new URL(url, location.href).href;
  const requested = new URLSearchParams(location.search).get("main");
  const entry = config.entries.includes(requested) ? requested : config.main;
  showGallery(config.entries, entry);
  document.title = `${entry.replace(/\.py$/, "")} - ${document.title}`;

  status("loading python…");
  const { initializePyjsRuntime } = await import(absolute(config.pyjs));
  // the code, and only this entry's resources: resources/<p>/ for every prefix p of
  // its name at a "_" (models_loading.py: resources/models/, resources/models_loading/)
  const parts = entry.replace(/\.py$/, "").split("_");
  const own = parts.map((_, i) => config.prefix_archives?.[parts.slice(0, i + 1).join("_")]).filter(Boolean);
  const archives = [...config.archives, ...own];
  const options = {
    urls: config.urls.map(absolute),
    archives: archives.map(({ url, path }) => ({ url: absolute(url), path, cache: true })),
    onProgress: ({ item, phase }) => status(`${phase} ${item.split("/").pop()}…`),
  };
  if (config.packages.length) options.packages = config.packages;
  const pyjs = await initializePyjsRuntime(options);
  globalThis.pyjs = pyjs; // for the browser console

  const editor = setupEditor(pyjs, `/app/${entry}`); // (writes edits kept from earlier visits)
  status(`starting ${entry}…`);
  await pyjs.runPythonAsync(SETUP);
  try {
    await pyjs.runPythonAsync(`_praylib_run(${JSON.stringify(entry)})`);
    status("");
  } catch (e) {
    editor.showError(String(e?.message ?? e));
    status("the example raised an error, see the code pane", true);
    console.error(e);
  }
  console.info("praylib running:", entry);
  await pyjs.saveBytecode(); // faster start on the next visit
  editor.preload();
}

// disable_cursor(): browsers grant the pointer lock only after a user gesture (raylib
// asks again on the next input event) and reject the request otherwise: not an error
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

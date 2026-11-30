// Starts a praylib program with pyjs. config.json is written by praylib.deploy.
// ?main=<file>.py selects the entry (one of config.entries).

const statusEl = document.getElementById("status");

function status(text, isError = false) {
  statusEl.textContent = text;
  statusEl.classList.toggle("error", isError);
}

/** links to the other entries (only with more than one) */
function showEntries(entries, current) {
  if (entries.length < 2) return;
  const nav = document.getElementById("entries");
  for (const entry of entries) {
    const link = document.createElement("a");
    link.href = `?main=${encodeURIComponent(entry)}`;
    link.textContent = entry.replace(/\.py$/, "");
    link.classList.toggle("current", entry === current);
    nav.append(link);
  }
  nav.hidden = false;
}

/** the code dir is unpacked at /app: the working dir and on sys.path */
function startScript(entry) {
  return `
import os, runpy, sys
import pyjs
sys.path.insert(0, "/app")
os.chdir("/app")
sys.argv = [${JSON.stringify(entry)}]
pyjs.set_canvas(pyjs.js.document.getElementById("canvas"))
runpy.run_path(${JSON.stringify(entry)}, run_name="__main__")
`;
}

async function main() {
  const config = await (await fetch("config.json", { cache: "no-cache" })).json();
  const absolute = (url) => new URL(url, location.href).href;
  const requested = new URLSearchParams(location.search).get("main");
  const entry = config.entries.includes(requested) ? requested : config.main;
  showEntries(config.entries, entry);

  status("loading python…");
  const { initializePyjsRuntime } = await import(absolute(config.pyjs));
  const options = {
    urls: config.urls.map(absolute),
    archives: config.archives.map(({ url, path }) => ({ url: absolute(url), path, cache: true })),
    onProgress: ({ item, phase }) => status(`${phase} ${item.split("/").pop()}…`),
  };
  if (config.packages.length) options.packages = config.packages;
  const pyjs = await initializePyjsRuntime(options);
  globalThis.pyjs = pyjs; // for the browser console

  status(`starting ${entry}…`);
  await pyjs.runPythonAsync(startScript(entry));
  status("");
  console.info("praylib running:", entry);
  await pyjs.saveBytecode(); // faster start on the next visit
}

main().catch((e) => {
  console.error(e);
  status(`error: ${e?.message ?? e}`, true);
});

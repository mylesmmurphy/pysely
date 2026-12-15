let runtime;
const revision = new URL(self.location).searchParams.get("v") || "dev";
const assetUrl = path => {
  const url = new URL(path, self.location);
  url.searchParams.set("v", revision);
  return url;
};

async function initialize() {
  const { loadPyodide } = await import("https://cdn.jsdelivr.net/pyodide/v314.0.6/full/pyodide.mjs");
  const python = await loadPyodide({ indexURL: "https://cdn.jsdelivr.net/pyodide/v314.0.6/full/" });
  await python.loadPackage("micropip");
  const response = await fetch(assetUrl("../wheels/current.json"));
  if (!response.ok) throw new Error("Could not load wheel metadata");
  const { wheel: filename } = await response.json();
  const wheel = assetUrl("../wheels/" + filename).href;
  await python.runPythonAsync(`import micropip\nawait micropip.install(${JSON.stringify(wheel)}, deps=False)`);
  const bridge = await fetch(assetUrl("playground.py"));
  if (!bridge.ok) throw new Error("Could not load playground support");
  await python.runPythonAsync(await bridge.text());
  return python;
}
self.onmessage = async ({ data }) => {
  try {
    runtime ??= initialize().catch(error => { runtime = undefined; throw error; });
    const python = await runtime;
    if (data.execute) await python.loadPackagesFromImports("import sqlite3");
    const evaluate = python.globals.get("evaluate_playground");
    try {
      self.postMessage({ id: data.id, ...JSON.parse(evaluate(data.tables, data.query, data.dialect, !!data.execute)) });
    } finally { evaluate.destroy(); }
  } catch (error) {
    self.postMessage({ id: data.id, error: String(error) });
  }
};

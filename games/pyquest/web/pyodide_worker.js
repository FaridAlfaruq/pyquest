/* Web Worker executing pure-Python PyQuest engine and validator inside Pyodide. */

importScripts("https://cdn.jsdelivr.net/pyodide/v0.29.3/full/pyodide.js");

let pyodide = null;
let numpyLoaded = false;
const ASSET_VERSION = "23";

const PY_FILES = [
  "games/shared/__init__.py",
  "games/shared/sandbox.py",
  "games/shared/progression.py",
  "games/pyquest/src/__init__.py",
  "games/pyquest/src/quests.py",
  "games/pyquest/src/validator.py",
  "games/pyquest/src/hard_quests.py",
  "games/pyquest/src/hard_validator.py",
  "games/pyquest/src/level2_quests.py",
  "games/pyquest/src/level2_validator.py",
  "games/pyquest/src/pyquest_ui.py",
  "games/pyquest/src/level3_quests.py",
  "games/pyquest/src/level3_validator.py",
  "games/pyquest/src/cv2_sim.py",
  "games/pyquest/src/mediapipe_sim.py",
  "games/pyquest/src/ai_vision.py",
  "games/pyquest/src/ai1_quests.py",
  "games/pyquest/src/ai1_validator.py",
  "games/pyquest/src/ai2_quests.py",
  "games/pyquest/src/ai2_validator.py",
  "games/pyquest/src/engine.py",
];

function ensureDir(fs, dirPath) {
  const parts = dirPath.split("/").filter(Boolean);
  let cur = "";
  for (const part of parts) {
    cur += "/" + part;
    try {
      fs.mkdir(cur);
    } catch (_err) {
      // Directory already exists.
    }
  }
}

async function ensureNumpy(level) {
  if ((level === 4 || level === 5) && !numpyLoaded) {
    self.postMessage({ type: "status", message: "Loading NumPy AI Engine..." });
    await pyodide.loadPackage("numpy");
    numpyLoaded = true;
  }
}

async function initEngine(baseUrl, savedProgress, level, mode) {
  pyodide = await loadPyodide({
    indexURL: "https://cdn.jsdelivr.net/pyodide/v0.29.3/full/",
  });

  ensureDir(pyodide.FS, "/pyquest/games/shared");
  ensureDir(pyodide.FS, "/pyquest/games/pyquest/src");
  pyodide.FS.writeFile("/pyquest/games/__init__.py", "");
  pyodide.FS.writeFile("/pyquest/games/pyquest/__init__.py", "");

  for (const relPath of PY_FILES) {
    const resp = await fetch(`${baseUrl}py/${relPath}?v=${ASSET_VERSION}`, {
      cache: "no-store",
    });
    if (!resp.ok) {
      throw new Error(`Failed to load ${relPath} (HTTP ${resp.status})`);
    }
    const text = await resp.text();
    pyodide.FS.writeFile(`/pyquest/${relPath}`, text);
  }

  const initialLevel = [1, 2, 3, 4, 5].includes(level) ? level : 1;
  await ensureNumpy(initialLevel);

  const savedJson = savedProgress ? JSON.stringify(savedProgress) : "null";
  const initialMode = mode === "hard" ? "hard" : "normal";
  const bootstrapCode = `
import json, sys
if "/pyquest" not in sys.path:
    sys.path.insert(0, "/pyquest")
from games.pyquest.src.engine import PyQuestEngine
_engine = PyQuestEngine(level=${initialLevel}, mode=${JSON.stringify(initialMode)})
_saved = json.loads(${JSON.stringify(savedJson)})
if _saved is not None:
    _engine.load_progress(_saved)
_start_id = _engine.progress.current_quest_id
json.dumps({
    "level": _engine.level,
    "mode": _engine.mode,
    "quests": _engine.list_quests(),
    "currentQuest": _engine.get_quest(_start_id),
})
`;
  const payload = JSON.parse(pyodide.runPython(bootstrapCode));
  self.postMessage({ type: "ready", ...payload });
}

self.onmessage = async (event) => {
  const msg = event.data || {};
  try {
    if (msg.type === "init") {
      await initEngine(msg.baseUrl, msg.savedProgress || null, msg.level || 1, msg.mode || "normal");
      return;
    }
    if (!pyodide) {
      throw new Error("Python runtime is not ready.");
    }
    if (msg.type === "set_mode") {
      const nextLevel = [1, 2, 3, 4, 5].includes(msg.level) ? msg.level : 1;
      await ensureNumpy(nextLevel);
      const savedJson = msg.savedProgress ? JSON.stringify(msg.savedProgress) : "null";
      const nextMode = msg.mode === "hard" ? "hard" : "normal";
      const code = `
import json
_saved = json.loads(${JSON.stringify(savedJson)})
_engine.set_level_mode(${nextLevel}, ${JSON.stringify(nextMode)}, _saved)
_start_id = _engine.progress.current_quest_id
json.dumps({
    "level": _engine.level,
    "mode": _engine.mode,
    "quests": _engine.list_quests(),
    "currentQuest": _engine.get_quest(_start_id),
})
`;
      const data = JSON.parse(pyodide.runPython(code));
      self.postMessage({ type: "mode_changed", ...data });
      return;
    }
    if (msg.type === "get_quest") {
      const code = `
import json
json.dumps({
    "quest": _engine.get_quest(${JSON.stringify(msg.questId)}),
    "quests": _engine.list_quests(),
})
`;
      const data = JSON.parse(pyodide.runPython(code));
      self.postMessage({ type: "quest", ...data });
      return;
    }
    if (msg.type === "submit") {
      const code = `
import json
_res = _engine.submit(${JSON.stringify(msg.questId)}, ${JSON.stringify(msg.code)})
_res["quests"] = _engine.list_quests()
json.dumps(_res)
`;
      const data = JSON.parse(pyodide.runPython(code));
      self.postMessage({ type: "result", ...data });
      return;
    }
    if (msg.type === "reset_progress") {
      const code = `
import json
_engine.reset_progress()
json.dumps({
    "level": _engine.level,
    "mode": _engine.mode,
    "quests": _engine.list_quests(),
    "currentQuest": _engine.get_quest(_engine.default_quest_id()),
})
`;
      const data = JSON.parse(pyodide.runPython(code));
      self.postMessage({ type: "reset_done", ...data });
    }
  } catch (err) {
    self.postMessage({
      type: "error",
      message: err && err.message ? err.message : String(err),
    });
  }
};

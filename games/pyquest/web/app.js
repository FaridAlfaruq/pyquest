/* Main UI controller: 16:9 Natural Village, High-DPI HUD, 2-Column Coding + Live Task Stage Popup, Pyodide sync. */

import { PyQuestRenderer } from "./renderer.js?v=23";
import { TaskStageVisualizer } from "./task_stage.js?v=23";
import { LEVEL_THEMES, NPC_META, VIEW_H, VIEW_W, getZoneScene, setActiveLevel, setClearedZones } from "./world_map.js?v=23";
import { drawSprite } from "./sprites.js?v=23";
import { sfx } from "./sfx.js?v=23";
import { LiveCamController } from "./live_cam.js?v=23";

const STORAGE_KEYS = {
  "1:normal": "pyquest_level1_progress_v1",
  "1:hard": "pyquest_hard_progress_v1",
  "2:normal": "pyquest_level2_normal_progress_v1",
  "2:hard": "pyquest_level2_hard_progress_v1",
  "3:normal": "pyquest_level3_normal_progress_v1",
  "3:hard": "pyquest_level3_hard_progress_v1",
  "4:normal": "pyquest_ai1_normal_progress_v1",
  "4:hard": "pyquest_ai1_hard_progress_v1",
  "5:normal": "pyquest_ai2_normal_progress_v1",
  "5:hard": "pyquest_ai2_hard_progress_v1",
};
const LEVEL_KEY = "pyquest_level_v1";
const MODE_KEY = "pyquest_mode_v1";
const THEME_KEY = "pyquest_theme_v1";
const AUTONEXT_KEY = "pyquest_autonext_v1";
const TIME_MODE_KEY = "pyquest_time_mode_v1";
const HINT_SECONDS = 5;

const PYTHON_KEYWORDS = new Set([
  "and", "as", "assert", "break", "class", "continue", "def", "del", "elif",
  "else", "except", "False", "finally", "for", "from", "global", "if", "import",
  "in", "is", "lambda", "None", "nonlocal", "not", "or", "pass", "raise",
  "return", "True", "try", "while", "with", "yield",
]);

const PYTHON_BUILTINS = new Set([
  "print", "len", "sum", "range", "int", "str", "float", "bool",
  "list", "tuple", "set", "dict", "min", "max", "abs", "round",
  "enumerate", "sorted", "type", "zip", "super", "isinstance", "object",
]);

const els = {
  questModal: document.getElementById("quest-modal"),
  btnCloseDrawer: document.getElementById("btn-close-drawer"),
  npcPortrait: document.getElementById("npc-portrait"),
  npcBadgeIcon: document.getElementById("npc-badge-icon"),
  npcSpeakerLabel: document.getElementById("npc-speaker-label"),
  npcQuestTabs: document.getElementById("npc-quest-tabs"),
  npcPrompt: document.getElementById("npc-prompt"),
  npcDialogue: document.getElementById("npc-dialogue"),
  npcDialoguePortrait: document.getElementById("npc-dialogue-portrait"),
  npcDialogueName: document.getElementById("npc-dialogue-name"),
  npcDialogueText: document.getElementById("npc-dialogue-text"),
  npcDialogueNext: document.getElementById("npc-dialogue-next"),
  npcReaction: document.getElementById("npc-reaction"),
  hudZonePill: document.getElementById("hud-zone-pill"),
  hudCoinsPill: document.getElementById("hud-coins-pill"),
  hudCoinsVal: document.getElementById("hud-coins-val"),
  hudCarryingPill: document.getElementById("hud-carrying-pill"),
  hudCarryingVal: document.getElementById("hud-carrying-val"),
  hudBatteryVal: document.getElementById("hud-battery-val"),
  hudXpVal: document.getElementById("hud-xp-val"),
  portalLayer: document.getElementById("portal-layer"),
  stageSpeech: document.getElementById("stage-speech"),
  stageSpeechLines: document.getElementById("stage-speech-lines"),
  touchDpad: document.getElementById("touch-dpad"),
  btnMobileTalk: document.getElementById("btn-mobile-talk"),
  btnMobileExpr: document.getElementById("btn-mobile-expr"),
  timeBtns: [...document.querySelectorAll(".time-btn")],
  zoneTpBtns: [...document.querySelectorAll(".zone-tp-btn")],
  toggleSfx: document.getElementById("toggle-sfx"),
  brandSub: document.getElementById("brand-sub"),
  btnLevel1: document.getElementById("btn-level-1"),
  btnLevel2: document.getElementById("btn-level-2"),
  btnLevel3: document.getElementById("btn-level-3"),
  btnLevel4: document.getElementById("btn-level-4"),
  btnLevel5: document.getElementById("btn-level-5"),
  camBar: document.getElementById("cam-bar"),
  btnLiveCam: document.getElementById("btn-live-cam"),
  camStatus: document.getElementById("cam-status"),
  btnQuestMap: document.getElementById("btn-quest-map"),
  mapXpSummary: document.getElementById("map-xp-summary"),
  btnSettings: document.getElementById("btn-settings"),
  settingsDialog: document.getElementById("settings-dialog"),
  btnCloseSettings: document.getElementById("btn-close-settings"),
  btnModeNormal: document.getElementById("btn-mode-normal"),
  btnModeHard: document.getElementById("btn-mode-hard"),
  toggleAutoNext: document.getElementById("toggle-auto-next"),
  btnTheme: document.getElementById("btn-theme"),
  btnResetProgress: document.getElementById("btn-reset-progress"),
  questMapTitle: document.getElementById("quest-map-title"),
  questXpBadge: document.getElementById("quest-xp-badge"),
  questStatusBadge: document.getElementById("quest-status-badge"),
  questTitle: document.getElementById("quest-title"),
  questInstruction: document.getElementById("quest-instruction"),
  expectedBox: document.getElementById("expected-box"),
  questExpectedOutput: document.getElementById("quest-expected-output"),
  btnHint: document.getElementById("btn-hint"),
  hintBox: document.getElementById("hint-box"),
  hintTimer: document.getElementById("hint-timer"),
  hintText: document.getElementById("hint-text"),
  btnResetCode: document.getElementById("btn-reset-code"),
  btnRun: document.getElementById("btn-run"),
  lineNumbers: document.getElementById("line-numbers"),
  codeHighlight: document.getElementById("code-highlight"),
  editor: document.getElementById("code-editor"),
  consoleOutput: document.getElementById("console-output"),
  taskCanvas: document.getElementById("task-canvas"),
  taskStageLabels: document.getElementById("task-stage-labels"),
  taskStatusBar: document.getElementById("task-status-bar"),
  taskClearBar: document.getElementById("task-clear-bar"),
  btnExploreWorld: document.getElementById("btn-explore-world"),
  btnNextQuest: document.getElementById("btn-next-quest"),
  canvas: document.getElementById("game-canvas"),
  bootOverlay: document.getElementById("boot-overlay"),
  bootStatus: document.getElementById("boot-status"),
  questMapDialog: document.getElementById("quest-map-dialog"),
  btnCloseMap: document.getElementById("btn-close-map"),
  questMapGrid: document.getElementById("quest-map-grid"),
  resetDialog: document.getElementById("reset-dialog"),
};

let allQuests = [];
let currentQuest = null;
let currentLevel = 1;
let currentMode = "normal";
let workerReady = false;
let switchingFrom = null; // { level, mode } while a level/mode switch is in flight
let pendingNextQuestId = null;
let autoNextTimer = null;
let thinkingTimer = null;
let hintTimerId = null;
let currentErrorLine = null;
let activeNpc = null;
let dialogue = null; // open NPC dialogue: { lines, idx, onDone } (roadmap F1.4)
let pendingFinale = null; // level closing cutscene, shown when the coding drawer closes (roadmap F2.2)
let lastPortalZone = null;
let totalXp = 0;
const keysPressed = new Set();

const taskStage = new TaskStageVisualizer(els.taskCanvas, els.taskStageLabels, els.taskStatusBar);

function isModalOpen() {
  return !els.questModal.classList.contains("hidden");
}

function renderPortalPills(zone, portals) {
  if (lastPortalZone === zone && els.portalLayer.childElementCount === portals.length) return;
  lastPortalZone = zone;
  els.portalLayer.innerHTML = "";
  for (const p of portals) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "portal-pill";
    const cx = Math.max(36, Math.min(VIEW_W - 36, p.x + p.w / 2));
    const cy = Math.max(16, Math.min(VIEW_H - 16, p.y + p.h / 2));
    btn.style.left = `${(cx / VIEW_W) * 100}%`;
    btn.style.top = `${(cy / VIEW_H) * 100}%`;
    const arrow = p.arrow === "up" ? "▲" : p.arrow === "down" ? "▼" : p.arrow === "left" ? "◀" : "▶";
    btn.textContent = `${arrow} ${p.label}`;
    btn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      renderer.switchZone(p.toZone, p.destX, p.destY, true);
    });
    els.portalLayer.appendChild(btn);
  }
}

function syncStageOverlay(snapshot) {
  activeNpc = snapshot.nearestNpc || null;

  if (snapshot.zoneName) {
    els.hudZonePill.textContent = snapshot.zoneName;
  }
  if (typeof snapshot.coins === "number") {
    els.hudCoinsVal.textContent = String(snapshot.coins);
    els.hudCoinsPill.classList.remove("hidden");
  } else {
    els.hudCoinsPill.classList.add("hidden");
  }
  if (snapshot.carryingItem) {
    els.hudCarryingVal.textContent = String(snapshot.carryingItem).replaceAll("_", " ");
    els.hudCarryingPill.classList.remove("hidden");
  } else {
    els.hudCarryingPill.classList.add("hidden");
  }

  els.hudBatteryVal.textContent = `${Math.round(snapshot.battery)}%`;
  els.hudXpVal.textContent = `${snapshot.xp || 0} XP`;

  renderPortalPills(snapshot.zone, snapshot.portals || []);

  if (activeNpc && !isModalOpen() && !dialogue) {
    els.npcPrompt.textContent = `[E] Talk to ${activeNpc.name}`;
    els.npcPrompt.classList.remove("hidden");
  } else {
    els.npcPrompt.classList.add("hidden");
  }

  if (snapshot.speechLines && snapshot.speechLines.length > 0 && !isModalOpen()) {
    els.stageSpeechLines.textContent = snapshot.speechLines.join("\n");
    els.stageSpeech.style.left = `${snapshot.cobePctX}%`;
    els.stageSpeech.style.top = `${snapshot.cobePctY}%`;
    els.stageSpeech.classList.remove("hidden");
  } else {
    els.stageSpeech.classList.add("hidden");
  }
}

const renderer = new PyQuestRenderer(els.canvas, syncStageOverlay);
const worker = new Worker("./pyodide_worker.js?v=23");
const liveCam = new LiveCamController(els.taskCanvas, (isLive, statusText) => {
  if (els.btnLiveCam) {
    els.btnLiveCam.textContent = isLive ? "Live Cam: On" : "Live Cam: Off";
    els.btnLiveCam.classList.toggle("is-live", isLive);
    els.btnLiveCam.setAttribute("aria-pressed", String(isLive));
  }
  if (els.camStatus) {
    els.camStatus.textContent = statusText || (isLive ? "Live" : "Simulator");
  }
  taskStage.setCamPaused(isLive);
});

function syncLiveCamBar() {
  const camMode = taskStage.getCameraMode();
  if (!els.camBar) return;
  if (!camMode) {
    liveCam.stop();
    els.camBar.classList.add("hidden");
    return;
  }
  els.camBar.classList.remove("hidden");
  liveCam.setMode(camMode);
}

function setCodingDrawerOpen(open) {
  els.questModal.classList.toggle("hidden", !open);
  renderer.setModalOpen(open);
  if (open) {
    keysPressed.clear();
    renderer.setMovementInput(0, 0);
    if (currentQuest) taskStage.setQuest(currentQuest);
    syncLiveCamBar();
    sfx.playTalk();
  } else {
    liveCam.stop();
    taskStage.stop();
    if (pendingFinale) {
      const finale = pendingFinale;
      pendingFinale = null;
      showDialogue(finale.npc, finale.lines, null, "Hooray!");
    }
  }
}

function renderNpcPortrait(npcId, canvas = els.npcPortrait) {
  if (!canvas) return;
  const pctx = canvas.getContext("2d");
  if (!pctx) return;
  pctx.imageSmoothingEnabled = false;
  pctx.fillStyle = "#1c1615";
  pctx.fillRect(0, 0, 24, 24);
  pctx.fillStyle = "#2b211f";
  pctx.fillRect(2, 2, 20, 20);
  drawSprite(pctx, npcId || "npc_cat_scarf", 0, 12, 24);
}

function renderNpcQuestTabs(npcId) {
  const npcMeta = NPC_META[npcId];
  els.npcBadgeIcon.textContent = npcMeta ? npcMeta.badge : "NPC";
  els.npcSpeakerLabel.textContent = npcMeta ? npcMeta.name : "NPC";
  renderNpcPortrait(npcId);
  const owned = allQuests.filter((q) => q.npc_id === npcId);

  els.npcQuestTabs.innerHTML = "";
  owned.forEach((q, idx) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "npc-quest-tab";
    if (currentQuest && q.id === currentQuest.id) btn.classList.add("is-active");
    if (q.completed) btn.classList.add("is-done");
    btn.textContent = q.completed ? `Task ${idx + 1} ✓` : `Task ${idx + 1}`;
    btn.title = q.title;
    btn.addEventListener("click", () => {
      if (workerReady && (!currentQuest || q.id !== currentQuest.id)) {
        worker.postMessage({ type: "get_quest", questId: q.id });
      }
    });
    els.npcQuestTabs.appendChild(btn);
  });
}

/* NPC dialogue box (roadmap F1.4). Lines come from the quest (dialogue_intro), else NPC_META greet;
   residents without quests use the level theme's chatter. */
const seenIntros = new Set(); // intro shown once per quest (or once per guest greeting) each session

function showDialogue(npc, lines, onDone = null, endLabel = "Bye!") {
  dialogue = { lines, idx: 0, onDone, endLabel };
  keysPressed.clear();
  renderer.setMovementInput(0, 0);
  els.npcDialogueName.textContent = npc.name;
  renderNpcPortrait(npc.id, els.npcDialoguePortrait);
  renderDialogueLine();
  els.npcDialogue.classList.remove("hidden");
  els.npcPrompt.classList.add("hidden");
  els.npcDialogueNext.focus();
  sfx.playTalk();
}

function renderDialogueLine() {
  const last = dialogue.idx >= dialogue.lines.length - 1;
  els.npcDialogueText.textContent = dialogue.lines[dialogue.idx];
  els.npcDialogueNext.textContent = !last ? "Next" : dialogue.onDone ? "Let's code!" : dialogue.endLabel;
}

function closeDialogue() {
  dialogue = null;
  els.npcDialogue.classList.add("hidden");
}

function advanceDialogue() {
  if (!dialogue) return;
  dialogue.idx += 1;
  if (dialogue.idx < dialogue.lines.length) {
    renderDialogueLine();
    return;
  }
  const done = dialogue.onDone;
  closeDialogue();
  if (done) done();
}

function openNpcDrawer(npc) {
  if (!npc) return;
  const owned = allQuests.filter((q) => q.npc_id === npc.id);
  const target = owned.find((q) => !q.completed) || owned[0] || null;
  if (!target) {
    const chatter = (getZoneScene(renderer.currentZone).chatter || {})[npc.id];
    if (chatter) showDialogue(npc, chatter);
    return;
  }
  if (target.locked_by_zone) {
    const z = target.locked_by_zone;
    showDialogue(npc, [`Hi Cobe! My quests open after Zone ${z}.`, `Finish all Zone ${z} quests first, then come back!`]);
    return;
  }
  const questIntro = target.dialogue_intro || [];
  const intro = questIntro.length ? questIntro : (NPC_META[npc.id] && NPC_META[npc.id].greet) || [];
  const seenKey = questIntro.length ? `quest:${currentLevel}:${currentMode}:${target.id}` : `npc:${currentLevel}:${npc.id}`;
  if (intro.length && !seenIntros.has(seenKey)) {
    seenIntros.add(seenKey);
    seenIntros.add(`npc:${currentLevel}:${npc.id}`); // a story intro replaces the NPC's generic greeting
    showDialogue(npc, intro, () => openQuestDrawer(npc, target));
    return;
  }
  openQuestDrawer(npc, target);
}

function openQuestDrawer(npc, target) {
  if ((!currentQuest || target.id !== currentQuest.id) && workerReady) {
    worker.postMessage({ type: "get_quest", questId: target.id, openDrawer: true });
  } else {
    renderNpcQuestTabs(npc.id);
    setCodingDrawerOpen(true);
  }
}

renderer.onArriveNpc = (npc) => {
  openNpcDrawer(npc);
};

function hideHint() {
  if (hintTimerId) {
    clearInterval(hintTimerId);
    hintTimerId = null;
  }
  els.hintBox.classList.add("hidden");
  els.hintText.textContent = "";
  els.hintTimer.textContent = `${HINT_SECONDS}s`;
  els.btnHint.disabled = false;
  els.btnHint.textContent = "Hint";
}

function revealHintTimed() {
  if (!currentQuest || hintTimerId) return;
  let remaining = HINT_SECONDS;
  els.hintText.textContent = currentQuest.hint || "";
  els.hintTimer.textContent = `${remaining}s`;
  els.hintBox.classList.remove("hidden");
  els.btnHint.disabled = true;
  els.btnHint.textContent = `Hint (${remaining}s)`;

  hintTimerId = setInterval(() => {
    remaining -= 1;
    if (remaining <= 0) {
      hideHint();
    } else {
      els.hintTimer.textContent = `${remaining}s`;
      els.btnHint.textContent = `Hint (${remaining}s)`;
    }
  }, 1000);
}

for (const evtName of ["copy", "cut", "contextmenu", "dragstart", "selectstart"]) {
  els.hintBox.addEventListener(evtName, (ev) => ev.preventDefault());
}

function escapeHtml(text) {
  return text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
}

function highlightPythonLine(line) {
  if (!line) return "\u200b";
  let out = "";
  let i = 0;
  while (i < line.length) {
    const ch = line[i];
    if (ch === "#") {
      out += `<span class="tok-com">${escapeHtml(line.slice(i))}</span>`;
      break;
    }
    if ((ch === "f" || ch === "F" || ch === "r" || ch === "R") && (line[i + 1] === '"' || line[i + 1] === "'")) {
      const quote = line[i + 1];
      let j = i + 2;
      while (j < line.length) {
        if (line[j] === "\\" && j + 1 < line.length) { j += 2; continue; }
        if (line[j] === quote) { j += 1; break; }
        j += 1;
      }
      out += `<span class="tok-str">${escapeHtml(line.slice(i, j))}</span>`;
      i = j;
      continue;
    }
    if (ch === '"' || ch === "'") {
      const quote = ch;
      let j = i + 1;
      while (j < line.length) {
        if (line[j] === "\\" && j + 1 < line.length) { j += 2; continue; }
        if (line[j] === quote) { j += 1; break; }
        j += 1;
      }
      out += `<span class="tok-str">${escapeHtml(line.slice(i, j))}</span>`;
      i = j;
      continue;
    }
    if (/[0-9]/.test(ch)) {
      let j = i + 1;
      while (j < line.length && /[0-9._]/.test(line[j])) j += 1;
      out += `<span class="tok-num">${escapeHtml(line.slice(i, j))}</span>`;
      i = j;
      continue;
    }
    if (/[A-Za-z_]/.test(ch)) {
      let j = i + 1;
      while (j < line.length && /[A-Za-z0-9_]/.test(line[j])) j += 1;
      const word = line.slice(i, j);
      if (PYTHON_KEYWORDS.has(word)) out += `<span class="tok-kw">${escapeHtml(word)}</span>`;
      else if (PYTHON_BUILTINS.has(word)) out += `<span class="tok-bi">${escapeHtml(word)}</span>`;
      else out += escapeHtml(word);
      i = j;
      continue;
    }
    if ("+-*/%=<>![](){}:,.".includes(ch)) {
      out += `<span class="tok-op">${escapeHtml(ch)}</span>`;
      i += 1;
      continue;
    }
    out += escapeHtml(ch);
    i += 1;
  }
  return out;
}

function syncEditorScroll() {
  els.lineNumbers.scrollTop = els.editor.scrollTop;
  els.codeHighlight.scrollTop = els.editor.scrollTop;
  els.codeHighlight.scrollLeft = els.editor.scrollLeft;
}

function renderEditorOverlay(errorLine = currentErrorLine) {
  currentErrorLine = errorLine;
  const lines = els.editor.value.split("\n");
  const numHtml = [];
  const codeHtml = [];
  for (let idx = 0; idx < lines.length; idx += 1) {
    const lineNo = idx + 1;
    const isErr = currentErrorLine === lineNo;
    numHtml.push(`<span class="line-num${isErr ? " is-error" : ""}">${lineNo}</span>`);
    codeHtml.push(`<span class="code-line${isErr ? " is-error" : ""}">${highlightPythonLine(lines[idx])}</span>`);
  }
  els.lineNumbers.innerHTML = numHtml.join("");
  els.codeHighlight.innerHTML = codeHtml.join("");
  syncEditorScroll();
}

function loadSavedLevel() {
  try {
    const raw = Number(localStorage.getItem(LEVEL_KEY));
    return [1, 2, 3, 4, 5].includes(raw) ? raw : 1;
  } catch (_err) {
    return 1;
  }
}

function saveLevel(level) {
  try { localStorage.setItem(LEVEL_KEY, String(level)); } catch (_err) {}
}

function loadSavedMode() {
  try { return localStorage.getItem(MODE_KEY) === "hard" ? "hard" : "normal"; } catch (_err) { return "normal"; }
}

function saveMode(mode) {
  try { localStorage.setItem(MODE_KEY, mode); } catch (_err) {}
}

function storageKey(level = currentLevel, mode = currentMode) {
  return STORAGE_KEYS[`${level}:${mode}`] || STORAGE_KEYS["1:normal"];
}

function levelLabel(lvl) {
  if (lvl === 4) return "AI 1";
  if (lvl === 5) return "AI 2";
  return `Level ${lvl}`;
}

function applyModeUi(level, mode) {
  currentLevel = [1, 2, 3, 4, 5].includes(level) ? level : 1;
  currentMode = mode === "hard" ? "hard" : "normal";
  setActiveLevel(currentLevel);
  for (const btn of els.zoneTpBtns) {
    btn.dataset.baseLabel ??= btn.textContent;
    btn.textContent = LEVEL_THEMES[currentLevel] ? getZoneScene(Number(btn.dataset.zone)).name : btn.dataset.baseLabel;
  }
  const isHard = currentMode === "hard";
  const lbl = levelLabel(currentLevel);
  document.title = `PyQuest - ${lbl}`;
  els.brandSub.textContent = isHard ? "Hard" : "Normal";
  els.questMapTitle.textContent = `${lbl} (${isHard ? "Hard" : "Normal"})`;
  for (const [lvl, btn] of [[1, els.btnLevel1], [2, els.btnLevel2], [3, els.btnLevel3], [4, els.btnLevel4], [5, els.btnLevel5]]) {
    if (!btn) continue;
    const active = currentLevel === lvl;
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-pressed", String(active));
  }
  els.btnModeNormal.classList.toggle("is-active", !isHard);
  els.btnModeNormal.setAttribute("aria-pressed", String(!isHard));
  els.btnModeHard.classList.toggle("is-active", isHard);
  els.btnModeHard.setAttribute("aria-pressed", String(isHard));
}

function loadSavedProgress(level = currentLevel, mode = currentMode) {
  try {
    const raw = localStorage.getItem(storageKey(level, mode));
    return raw ? JSON.parse(raw) : null;
  } catch (_err) {
    return null;
  }
}

function saveProgress(progress, level = currentLevel, mode = currentMode) {
  try { localStorage.setItem(storageKey(level, mode), JSON.stringify(progress)); } catch (_err) {}
}

function applyTheme(theme) {
  const normalized = theme === "light" ? "light" : "forest";
  document.documentElement.dataset.theme = normalized;
  els.btnTheme.textContent = normalized === "light" ? "Forest" : "Light Mode";
  els.btnTheme.setAttribute("aria-pressed", String(normalized === "light"));
  try { localStorage.setItem(THEME_KEY, normalized); } catch (_err) {}
}

function applyTimeMode(timeMode) {
  const normalized = ["pagi", "senja", "malam", "auto"].includes(timeMode) ? timeMode : "pagi";
  renderer.setTimeMode(normalized);
  for (const btn of els.timeBtns) {
    const active = btn.dataset.time === normalized;
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-pressed", String(active));
  }
  try { localStorage.setItem(TIME_MODE_KEY, normalized); } catch (_err) {}
}

function initPreferences() {
  let savedTheme = "forest";
  let savedAutoNext = false;
  let savedTime = "pagi";
  try {
    savedTheme = localStorage.getItem(THEME_KEY) === "light" ? "light" : "forest";
    savedAutoNext = localStorage.getItem(AUTONEXT_KEY) === "true";
    savedTime = localStorage.getItem(TIME_MODE_KEY) || "pagi";
  } catch (_err) {}
  applyTheme(savedTheme);
  applyTimeMode(savedTime);
  applyModeUi(loadSavedLevel(), loadSavedMode());
  els.toggleAutoNext.checked = savedAutoNext;
  els.toggleSfx.checked = !sfx.isMuted();
}

function setConsole(kind, text) {
  els.consoleOutput.className = `console-output${kind ? ` is-${kind}` : ""}`;
  els.consoleOutput.textContent = text;
}

function cancelAutoNext() {
  if (autoNextTimer) {
    clearInterval(autoNextTimer);
    autoNextTimer = null;
  }
}

function renderQuestMap(quests, activeId) {
  allQuests = quests;
  renderer.setQuestList(quests);
  const byZone = new Map([[1, []], [2, []], [3, []], [4, []]]);
  for (const q of quests) {
    if (!byZone.has(q.zone)) byZone.set(q.zone, []);
    byZone.get(q.zone).push(q);
  }
  els.btnQuestMap.textContent = "Quests";
  els.mapXpSummary.textContent = `${totalXp} XP`;

  setClearedZones([...byZone].filter(([, items]) => items.length && items.every((q) => q.completed)).map(([z]) => z));

  els.questMapGrid.innerHTML = "";
  for (const [zone, items] of byZone.entries()) {
    const group = document.createElement("section");
    group.className = "zone-group";
    const heading = document.createElement("h2");
    heading.textContent = getZoneScene(zone).name;
    group.appendChild(heading);

    for (const q of items) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "quest-item-btn";
      if (q.id === activeId) btn.classList.add("active");
      if (q.completed) btn.classList.add("done");
      const locked = !q.completed && q.locked_by_zone;
      if (locked) {
        btn.classList.add("locked");
        btn.disabled = true;
        btn.title = `Finish all Zone ${q.locked_by_zone} quests first`;
      }
      const titleSpan = document.createElement("span");
      titleSpan.textContent = q.title;
      const badgeSpan = document.createElement("span");
      badgeSpan.textContent = q.completed ? "Done" : locked ? `Zone ${q.locked_by_zone} first` : `+${q.xp_reward}`;
      btn.append(titleSpan, badgeSpan);
      btn.addEventListener("click", () => {
        els.questMapDialog.close();
        if (workerReady) {
          worker.postMessage({ type: "get_quest", questId: q.id, teleport: true, openDrawer: true });
        }
      });
      group.appendChild(btn);
    }
    els.questMapGrid.appendChild(group);
  }
}

async function applyQuestView(quest, { teleport = false, openDrawer = false } = {}) {
  currentQuest = quest;
  pendingNextQuestId = null;
  cancelAutoNext();
  hideHint();
  els.taskClearBar.classList.add("hidden");

  els.questXpBadge.textContent = `+${quest.xp_reward} XP`;
  els.questStatusBadge.textContent = quest.completed ? "Done" : "Open";
  els.questStatusBadge.className = quest.completed ? "status-tag done" : "status-tag";
  els.questTitle.textContent = quest.title;
  els.questInstruction.textContent = quest.instruction;

  const expectedOut = (quest.expected_output || "").trim();
  if (expectedOut) {
    els.questExpectedOutput.textContent = expectedOut;
    els.expectedBox.classList.remove("hidden");
  } else {
    els.questExpectedOutput.textContent = "";
    els.expectedBox.classList.add("hidden");
  }

  els.editor.value = quest.starter_code || "";
  renderEditorOverlay(null);
  totalXp = quest.progress ? quest.progress.xp : 0;
  setConsole("", "Python output will appear here.");
  renderNpcQuestTabs(quest.npc_id);
  await renderer.setQuest(quest, { teleport });
  if (isModalOpen()) {
    taskStage.setQuest(quest);
    syncLiveCamBar();
  }
  if (openDrawer) setCodingDrawerOpen(true);
}

function runStudentCode() {
  if (!workerReady || !currentQuest) return;
  liveCam.stop();
  cancelAutoNext();
  hideHint();
  renderEditorOverlay(null);
  els.taskClearBar.classList.add("hidden");
  if (thinkingTimer) clearTimeout(thinkingTimer);
  renderer.setThinking(false);
  els.btnRun.disabled = true;
  setConsole("", "Running...");
  taskStage.setRunning();
  worker.postMessage({
    type: "submit",
    questId: currentQuest.id,
    code: els.editor.value,
  });
}

function updateMoveFromKeys() {
  let dx = 0;
  let dy = 0;
  if (keysPressed.has("ArrowLeft") || keysPressed.has("KeyA")) dx -= 1;
  if (keysPressed.has("ArrowRight") || keysPressed.has("KeyD")) dx += 1;
  if (keysPressed.has("ArrowUp") || keysPressed.has("KeyW")) dy -= 1;
  if (keysPressed.has("ArrowDown") || keysPressed.has("KeyS")) dy += 1;
  renderer.setMovementInput(dx, dy);
}

window.addEventListener("keydown", (ev) => {
  if (dialogue) {
    if (ev.code === "KeyE" || ev.code === "Space" || ev.code === "Enter") {
      ev.preventDefault(); // also stops the focused Next button from clicking a second time
      advanceDialogue();
    } else if (ev.key === "Escape") {
      closeDialogue();
    }
    return;
  }
  if (ev.key === "Escape" && isModalOpen()) {
    setCodingDrawerOpen(false);
    return;
  }
  const activeTag = document.activeElement && document.activeElement.tagName;
  if (activeTag === "TEXTAREA" || activeTag === "INPUT" || els.settingsDialog.open || els.questMapDialog.open) {
    return;
  }
  if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "KeyW", "KeyA", "KeyS", "KeyD"].includes(ev.code)) {
    ev.preventDefault();
    keysPressed.add(ev.code);
    updateMoveFromKeys();
  } else if (["Digit1", "Digit2", "Digit3", "Digit4"].includes(ev.code)) {
    renderer.setExpression(Number(ev.code.replace("Digit", "")) - 1);
  } else if ((ev.code === "KeyE" || ev.code === "Space" || ev.code === "Enter") && activeNpc && !isModalOpen()) {
    ev.preventDefault();
    openNpcDrawer(activeNpc);
  } else if (ev.code === "Space" && !isModalOpen() && currentQuest) {
    ev.preventDefault();
    renderNpcQuestTabs(currentQuest.npc_id);
    setCodingDrawerOpen(true);
  }
});

window.addEventListener("keyup", (ev) => {
  if (keysPressed.delete(ev.code)) updateMoveFromKeys();
});

window.addEventListener("blur", () => {
  keysPressed.clear();
  renderer.setMovementInput(0, 0);
});

const DIR_VEC = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
for (const btn of els.touchDpad.querySelectorAll(".dpad-btn")) {
  const vec = DIR_VEC[btn.dataset.dir] || [0, 0];
  btn.addEventListener("pointerdown", (ev) => {
    ev.preventDefault();
    renderer.setMovementInput(vec[0], vec[1]);
  });
  for (const upEvt of ["pointerup", "pointercancel", "pointerleave"]) {
    btn.addEventListener(upEvt, () => renderer.setMovementInput(0, 0));
  }
}

els.canvas.addEventListener("click", (ev) => {
  if (isModalOpen()) return;
  if (dialogue) {
    advanceDialogue();
    return;
  }
  const pt = renderer.screenToWorld(ev.clientX, ev.clientY);
  const npc = renderer.findNpcAtWorld(pt.x, pt.y);
  if (npc) {
    const dist = Math.hypot(renderer.state.cobeX - npc.x, renderer.state.cobeY - npc.y);
    if (dist <= 34) openNpcDrawer(npc);
    else renderer.walkToPoint(npc.x, npc.y + 20, npc);
  } else {
    renderer.walkToPoint(pt.x, pt.y, null);
  }
});

els.npcDialogueNext.addEventListener("click", advanceDialogue);

els.npcPrompt.addEventListener("click", () => {
  if (activeNpc) openNpcDrawer(activeNpc);
});

if (els.btnMobileTalk) {
  els.btnMobileTalk.addEventListener("click", () => {
    if (dialogue) advanceDialogue();
    else if (isModalOpen()) setCodingDrawerOpen(false);
    else if (activeNpc) openNpcDrawer(activeNpc);
    else if (currentQuest) {
      renderNpcQuestTabs(currentQuest.npc_id);
      setCodingDrawerOpen(true);
    }
  });
}

if (els.btnMobileExpr) {
  els.btnMobileExpr.addEventListener("click", () => {
    renderer.setExpression((renderer.state.expr + 1) % 4);
  });
}

for (const btn of els.timeBtns) btn.addEventListener("click", () => applyTimeMode(btn.dataset.time));

for (const btn of els.zoneTpBtns) {
  btn.addEventListener("click", () => {
    const z = Number(btn.dataset.zone);
    els.questMapDialog.close();
    renderer.teleportToZone(z);
  });
}

els.toggleSfx.addEventListener("change", () => sfx.setMuted(!els.toggleSfx.checked));
els.btnCloseDrawer.addEventListener("click", () => setCodingDrawerOpen(false));

els.editor.addEventListener("input", () => {
  renderEditorOverlay(null);
  if (workerReady) {
    renderer.setThinking(true);
    if (thinkingTimer) clearTimeout(thinkingTimer);
    thinkingTimer = setTimeout(() => renderer.setThinking(false), 1800);
  }
});
els.editor.addEventListener("scroll", syncEditorScroll);

els.editor.addEventListener("keydown", (ev) => {
  if (ev.key === "Tab") {
    ev.preventDefault();
    const start = els.editor.selectionStart;
    const end = els.editor.selectionEnd;
    if (ev.shiftKey) {
      const val = els.editor.value;
      const lineStart = val.lastIndexOf("\n", start - 1) + 1;
      const spaces = val.slice(lineStart, lineStart + 4).match(/^ {1,4}/)?.[0].length || 0;
      if (spaces > 0) {
        els.editor.setRangeText("", lineStart, lineStart + spaces, "preserve");
        els.editor.setSelectionRange(Math.max(lineStart, start - spaces), Math.max(lineStart, end - spaces));
        renderEditorOverlay(null);
      }
    } else {
      els.editor.setRangeText("    ", start, end, "end");
      renderEditorOverlay(null);
    }
  } else if ((ev.ctrlKey || ev.metaKey) && (ev.key === "Enter")) {
    ev.preventDefault();
    runStudentCode();
  }
});

els.btnHint.addEventListener("click", revealHintTimed);
els.btnRun.addEventListener("click", runStudentCode);

els.btnResetCode.addEventListener("click", async () => {
  if (!currentQuest) return;
  els.editor.value = currentQuest.starter_code || "";
  renderEditorOverlay(null);
  setConsole("", "Code reset to starter template.");
  taskStage.setQuest(currentQuest);
});

els.btnExploreWorld.addEventListener("click", () => {
  cancelAutoNext();
  setCodingDrawerOpen(false);
});

els.btnNextQuest.addEventListener("click", () => {
  cancelAutoNext();
  if (!workerReady) return;
  const fallbackId = (allQuests[0] && allQuests[0].id) || "q01";
  const target = pendingNextQuestId || fallbackId;
  worker.postMessage({ type: "get_quest", questId: target, teleport: true, openDrawer: true });
});

function switchLevelMode(nextLevel, nextMode) {
  const lvl = [1, 2, 3, 4, 5].includes(nextLevel) ? nextLevel : 1;
  const md = nextMode === "hard" ? "hard" : "normal";
  if ((lvl === currentLevel && md === currentMode) || !workerReady) {
    if (els.settingsDialog.open) els.settingsDialog.close();
    return;
  }
  liveCam.stop();
  switchingFrom = { level: currentLevel, mode: currentMode };
  closeDialogue();
  pendingFinale = null;
  setClearedZones([]); // the new level's quest list will set its own cleared zones
  // Block quest clicks and Run until the worker confirms the new level, so old-level results never save under the new level's key.
  workerReady = false;
  els.btnRun.disabled = true;
  els.questMapGrid.textContent = "Loading quests...";
  applyModeUi(lvl, md);
  saveLevel(lvl);
  saveMode(md);
  if (els.settingsDialog.open) els.settingsDialog.close();
  worker.postMessage({
    type: "set_mode",
    level: lvl,
    mode: md,
    savedProgress: loadSavedProgress(lvl, md),
  });
}

els.btnLevel1.addEventListener("click", () => switchLevelMode(1, currentMode));
els.btnLevel2.addEventListener("click", () => switchLevelMode(2, currentMode));
els.btnLevel3.addEventListener("click", () => switchLevelMode(3, currentMode));
if (els.btnLevel4) els.btnLevel4.addEventListener("click", () => switchLevelMode(4, currentMode));
if (els.btnLevel5) els.btnLevel5.addEventListener("click", () => switchLevelMode(5, currentMode));
if (els.btnLiveCam) {
  els.btnLiveCam.addEventListener("click", () => {
    liveCam.toggle(taskStage.getCameraMode());
  });
}
els.btnModeNormal.addEventListener("click", () => switchLevelMode(currentLevel, "normal"));
els.btnModeHard.addEventListener("click", () => switchLevelMode(currentLevel, "hard"));

els.btnSettings.addEventListener("click", () => {
  if (typeof els.settingsDialog.showModal === "function") els.settingsDialog.showModal();
});
els.btnCloseSettings.addEventListener("click", () => els.settingsDialog.close());
els.toggleAutoNext.addEventListener("change", () => {
  try { localStorage.setItem(AUTONEXT_KEY, String(els.toggleAutoNext.checked)); } catch (_err) {}
});
els.btnTheme.addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "light" ? "forest" : "light";
  applyTheme(next);
});
els.btnQuestMap.addEventListener("click", () => {
  if (typeof els.questMapDialog.showModal === "function") els.questMapDialog.showModal();
});
els.btnCloseMap.addEventListener("click", () => els.questMapDialog.close());

els.btnResetProgress.addEventListener("click", () => {
  if (!workerReady) return;
  els.settingsDialog.close();
  els.resetDialog.returnValue = "";
  if (typeof els.resetDialog.showModal === "function") els.resetDialog.showModal();
});

els.resetDialog.addEventListener("close", () => {
  const choice = els.resetDialog.returnValue;
  els.resetDialog.returnValue = "";
  if (choice === "confirm" && workerReady) {
    localStorage.removeItem(storageKey(currentLevel, currentMode));
    worker.postMessage({ type: "reset_progress" });
  }
});

let pendingQuestNav = { teleport: false, openDrawer: false };
const origPost = worker.postMessage.bind(worker);
worker.postMessage = (payload) => {
  if (payload && payload.type === "get_quest") {
    pendingQuestNav = { teleport: Boolean(payload.teleport), openDrawer: Boolean(payload.openDrawer) };
  }
  origPost(payload);
};

worker.onmessage = async (event) => {
  const msg = event.data || {};
  if (msg.type === "status") {
    els.bootOverlay.classList.remove("hidden");
    els.bootStatus.textContent = msg.message || "Loading...";
    return;
  }
  if (msg.type === "ready" || msg.type === "reset_done" || msg.type === "mode_changed") {
    workerReady = true;
    switchingFrom = null;
    els.bootOverlay.classList.add("hidden");
    els.btnRun.disabled = false;
    if (msg.level || msg.mode) applyModeUi(msg.level || currentLevel, msg.mode || currentMode);
    totalXp = msg.currentQuest && msg.currentQuest.progress ? msg.currentQuest.progress.xp : 0;
    renderQuestMap(msg.quests, msg.currentQuest.id);
    await applyQuestView(msg.currentQuest, { teleport: true, openDrawer: false });
    if (msg.type === "reset_done") {
      saveProgress(msg.currentQuest.progress, currentLevel, currentMode);
      setCodingDrawerOpen(false);
    }
    return;
  }

  if (msg.type === "quest") {
    if (switchingFrom) return; // stale reply from the previous level
    renderQuestMap(msg.quests, msg.quest.id);
    const nav = pendingQuestNav;
    pendingQuestNav = { teleport: false, openDrawer: false };
    await applyQuestView(msg.quest, nav);
    return;
  }

  if (msg.type === "result") {
    if (switchingFrom) {
      // Run was sent before the switch: keep the earned progress, but under the level it belongs to.
      saveProgress(msg.progress, switchingFrom.level, switchingFrom.mode);
      return;
    }
    els.btnRun.disabled = false;
    totalXp = msg.total_xp;
    renderer.setXp(msg.total_xp);
    renderQuestMap(msg.quests, msg.quest_id);
    saveProgress(msg.progress);

    const outStr = (msg.stdout || "").trim();
    if (msg.passed) {
      renderEditorOverlay(null);
      setConsole("success", outStr || msg.feedback);
      els.questStatusBadge.textContent = "Done";
      els.questStatusBadge.className = "status-tag done";
      const meta = NPC_META[currentQuest.npc_id];
      const reaction = currentQuest.dialogue_done || (meta && meta.thanks) || "";
      els.npcReaction.textContent = reaction && meta ? `${meta.name}: "${reaction}"` : "";
      els.npcReaction.classList.toggle("hidden", !els.npcReaction.textContent);
      const finaleLines = currentQuest.dialogue_finale || [];
      if (msg.first_clear && finaleLines.length && meta) pendingFinale = { npc: meta, lines: finaleLines };
      pendingNextQuestId = msg.next_quest_id || null;
      els.btnNextQuest.textContent = pendingNextQuestId ? "Next Quest" : "Replay from Start";

      // Play live task animation on right-hand stage AND update village world_state
      renderer.setWorldState(msg.world_state);
      await taskStage.playResult(msg);
      els.taskClearBar.classList.remove("hidden");

      if (els.toggleAutoNext.checked && pendingNextQuestId) {
        autoNextTimer = setTimeout(() => {
          if (workerReady && pendingNextQuestId) {
            worker.postMessage({ type: "get_quest", questId: pendingNextQuestId, teleport: true, openDrawer: true });
          }
        }, 2000);
      }
    } else {
      renderEditorOverlay(msg.error_line || null);
      const lineHint = msg.error_line ? `Line ${msg.error_line}: ` : "";
      setConsole("error", `${lineHint}${msg.feedback}${outStr ? `\nStdout:\n${outStr}` : ""}`);
      await taskStage.playResult(msg);
    }
    return;
  }

  if (msg.type === "error") {
    if (switchingFrom) {
      // Level switch failed before the engine changed level: restore the old level so UI and saves match the engine.
      applyModeUi(switchingFrom.level, switchingFrom.mode);
      saveLevel(switchingFrom.level);
      saveMode(switchingFrom.mode);
      renderQuestMap(allQuests, currentQuest && currentQuest.id);
      switchingFrom = null;
      workerReady = true;
    }
    els.btnRun.disabled = false;
    els.bootStatus.textContent = `Python error: ${msg.message}`;
    setConsole("error", msg.message);
  }
};

async function boot() {
  initPreferences();
  try {
    await renderer.loadManifest();
    const baseUrl = new URL("./", window.location.href).href;
    worker.postMessage({
      type: "init",
      baseUrl,
      level: currentLevel,
      mode: currentMode,
      savedProgress: loadSavedProgress(currentLevel, currentMode),
    });
  } catch (err) {
    els.bootStatus.textContent = `Load error: ${err.message}`;
  }
}

boot();

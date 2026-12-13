/* 480x270 3-Pass Depth Cozy Pixel Village Renderer with Gate Physics, 4-Dir Chibi Walk, and High-DPI HUD State Sync. */

import {
  VIEW_H,
  VIEW_W,
  WORLD_NPCS,
  checkZonePortal,
  findNearestNpcInZone,
  getResolvedZoneNpcs,
  getZoneScene,
  isPointBlockedInZone,
  isPointOnPathInZone,
} from "./world_map.js?v=12";
import {
  PAL,
  buildZoneTerrain,
  drawCodeCobe,
  drawCodeNpc,
  drawPixelItem,
  drawQuestMarker,
  drawZoneAnimal,
  drawZoneGroundAnim,
  drawZoneOverhead,
  getZoneYEntities,
  hash2,
  px,
} from "./pixel_art.js?v=12";
import { sfx } from "./sfx.js?v=12";
import { drawSprite } from "./sprites.js?v=12";

function processUploadedSheet(img) {
  const off = document.createElement("canvas");
  off.width = img.width;
  off.height = img.height;
  const octx = off.getContext("2d");
  octx.drawImage(img, 0, 0);
  try {
    const imgData = octx.getImageData(0, 0, off.width, off.height);
    const d = imgData.data;
    for (let i = 0; i < d.length; i += 4) {
      if (d[i] > 242 && d[i + 1] > 242 && d[i + 2] > 242) {
        d[i + 3] = 0;
      }
    }
    octx.putImageData(imgData, 0, 0);
  } catch (_err) {
    // Ignore cross-origin canvas read errors.
  }
  return off;
}

function drawSheetFrame(c, sheet, cols, rows, col, row, dx, dy, dw, dh, flipX = false) {
  const fw = sheet.width / cols;
  const fh = sheet.height / rows;
  c.save();
  if (flipX) {
    c.translate(Math.round(dx + dw), Math.round(dy));
    c.scale(-1, 1);
    c.drawImage(sheet, col * fw, row * fh, fw, fh, 0, 0, dw, dh);
  } else {
    c.drawImage(sheet, col * fw, row * fh, fw, fh, Math.round(dx), Math.round(dy), dw, dh);
  }
  c.restore();
}

export class PyQuestRenderer {
  constructor(canvas, onStateChange) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
    this.ctx.imageSmoothingEnabled = false;
    this.onStateChange = onStateChange;
    this.onArriveNpc = null;

    this.assets = new Map();
    this.images = new Map();
    this.customSprites = {};
    this.quest = null;
    this.allQuests = [];
    this.characterStyle = "code"; // 'code' | 'cobe_asset' | 'all_assets'
    this.timeMode = "pagi"; // 'pagi' | 'senja' | 'malam' | 'auto'
    this.currentDusk = 0;
    this.currentNight = 0;
    this.modalOpen = false;

    this.currentZone = 1;
    this.zoneFade = 0;
    this.gateOpenAnim = 0;
    this._portalCooldownUntil = 0;
    this._stepSoundTick = 0;

    this._animCancelToken = 0;
    this._isPlayingSequence = false;
    this._rafId = null;
    this._lastTs = 0;
    this.reducedMotion =
      typeof window !== "undefined" &&
      window.matchMedia &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    this.input = { dx: 0, dy: 0 };
    this.walkTarget = null;
    this._pendingNpcOpen = null;

    // Offscreen 480x270 terrain buffers for each of the 4 dioramas
    this.terrainByZone = {};
    this.grassByZone = {};
    for (const z of [1, 2, 3, 4]) {
      const off = document.createElement("canvas");
      off.width = VIEW_W;
      off.height = VIEW_H;
      const octx = off.getContext("2d");
      octx.imageSmoothingEnabled = false;
      buildZoneTerrain(z, octx);
      this.terrainByZone[z] = off;

      const tufts = [];
      for (let gx = 16; gx < VIEW_W - 16; gx += 18) {
        for (let gy = 48; gy < VIEW_H - 12; gy += 18) {
          if (!isPointOnPathInZone(z, gx, gy) && !isPointBlockedInZone(z, gx, gy, { gate_open: true }) && hash2(gx + z * 19, gy) > 0.6) {
            tufts.push({ x: gx, y: gy, bend: 0 });
          }
        }
      }
      this.grassByZone[z] = tufts;
    }

    this.fireflies = Array.from({ length: 24 }, (_, i) => ({
      x: (i * 53 + 23) % VIEW_W,
      y: (i * 61 + 19) % VIEW_H,
      phase: i * 1.25,
    }));

    this.ambientButterflies = [
      { x: 64, y: 224, phase: 0.4, color: "#facc15" },
      { x: 356, y: 214, phase: 1.9, color: "#f472b6" },
      { x: 268, y: 204, phase: 3.1, color: "#38bdf8" },
    ];

    this.state = {
      cobeX: 190,
      cobeY: 178,
      facing: "right",
      dir: "down",
      cobeSheet: "cobe_sheet",
      cobeRow: 0,
      cobeCol: 0,
      walkFrame: 0,
      expr: 0,
      npcCols: new Map(),
      speechLines: [],
      shakeOffset: 0,
      thinking: false,
      coins: null,
      battery: 50,
      xp: 0,
      litStones: 0,
      popItem: null,
      dustPuffs: [],
      particles: [],
      shockwaves: [],
      flyingItems: [],
      lightningArcs: [],
      worldState: {},
      oopOverlay: null,
      nearestNpc: null,
    };
  }

  async loadManifest() {
    try {
      const resp = await fetch("./assets/processed/manifest.json?v=12", {
        cache: "no-store",
      });
      if (!resp.ok) return;
      const data = await resp.json();
      for (const item of data.assets || []) {
        const rel = item.processed_path.replace(/^games\/pyquest\//, "./");
        this.assets.set(item.id, { ...item, url: rel });
      }
    } catch (_err) {
      // Pure-code mode works without manifest.
    }
  }

  getAssetUrl(assetId) {
    const entry = this.assets.get(assetId);
    return entry ? entry.url : null;
  }

  async _loadImage(assetId) {
    if (!assetId) return null;
    if (this.images.has(assetId)) return this.images.get(assetId);
    const url = this.getAssetUrl(assetId);
    if (!url) return null;
    const img = await new Promise((resolve) => {
      const el = new Image();
      el.onload = () => resolve(el);
      el.onerror = () => resolve(null);
      el.src = url;
    });
    if (img) this.images.set(assetId, img);
    return img;
  }

  async preloadCharacterAssets() {
    const ids = ["cobe_sheet", "cobe_expressions_sheet", ...WORLD_NPCS.map((n) => n.id)];
    await Promise.all([...new Set(ids)].map((id) => this._loadImage(id)));
  }

  loadCustomSprites(fileList) {
    Array.from(fileList || []).forEach((f) => {
      const name = f.name.toLowerCase();
      const reader = new FileReader();
      reader.onload = (ev) => {
        const img = new Image();
        img.onload = () => {
          const processed = processUploadedSheet(img);
          if (name.includes("expression")) this.customSprites.cobe_expressions_sheet = processed;
          else if (name.includes("cobe")) this.customSprites.cobe_sheet = processed;
          else if (name.includes("bunny")) this.customSprites.npc_bunny_ribbon = processed;
          else if (name.includes("cat")) this.customSprites.npc_cat_scarf = processed;
          else if (name.includes("panda")) this.customSprites.npc_panda_chef = processed;
          else if (name.includes("raccoon")) this.customSprites.npc_raccoon_clerk = processed;
          else if (name.includes("fox")) this.customSprites.npc_fox_cap = processed;
        };
        img.src = ev.target.result;
      };
      reader.readAsDataURL(f);
    });
  }

  setCharacterStyle(style) {
    this.characterStyle = ["code", "cobe_asset", "all_assets"].includes(style) ? style : "code";
    if (this.characterStyle !== "code") {
      this.preloadCharacterAssets();
    }
  }

  setTimeMode(mode) {
    this.timeMode = ["pagi", "senja", "malam", "auto"].includes(mode) ? mode : "pagi";
  }

  setExpression(exprIdx) {
    this.state.expr = Math.max(0, Math.min(3, Number(exprIdx) || 0));
  }

  setModalOpen(open) {
    this.modalOpen = Boolean(open);
    this._emitState();
  }

  setQuestList(quests) {
    this.allQuests = Array.isArray(quests) ? quests : [];
    this._emitState();
  }

  setXp(xp) {
    if (typeof xp === "number") {
      this.state.xp = xp;
      this._emitState();
    }
  }

  setWorldState(worldState) {
    const ws = worldState && typeof worldState === "object" ? { ...worldState } : {};
    this.state.worldState = ws;
    this.state.coins = typeof ws.coins === "number" ? ws.coins : null;
    this.state.battery = typeof ws.battery === "number" ? ws.battery : 50;
    if (!ws.gate_open) this.gateOpenAnim = 0;
    this._emitState();
  }

  switchZone(zone, destX = null, destY = null, withSound = false) {
    const nextZone = [1, 2, 3, 4].includes(zone) ? zone : 1;
    const scene = getZoneScene(nextZone);
    this.currentZone = nextZone;
    this.state.cobeX = typeof destX === "number" ? destX : scene.spawn.x;
    this.state.cobeY = typeof destY === "number" ? destY : scene.spawn.y;
    this.walkTarget = null;
    this._pendingNpcOpen = null;
    this.zoneFade = this.reducedMotion ? 0 : 1;
    this._portalCooldownUntil = performance.now() + 450;
    if (withSound) sfx.playWarp();
    this._emitState();
  }

  teleportToZone(zone) {
    this.switchZone(zone, null, null, true);
  }

  async setQuest(quest, { teleport = false } = {}) {
    this._animCancelToken += 1;
    this._isPlayingSequence = false;
    this.quest = quest;
    this.state.speechLines = [];
    this.state.popItem = null;
    this.state.oopOverlay = null;
    this.state.thinking = false;
    this.state.shakeOffset = 0;
    this.state.litStones = 0;

    if (quest && quest.progress && typeof quest.progress.xp === "number") {
      this.state.xp = quest.progress.xp;
    }
    if (quest && quest.world_state) {
      this.setWorldState(quest.world_state);
    }

    if (teleport && quest) {
      const targetZone = quest.zone || 1;
      const npcs = getResolvedZoneNpcs(targetZone, quest.npc_id);
      const npc = npcs.find((n) => n.id === quest.npc_id) || npcs[0];
      if (npc) {
        this.switchZone(targetZone, npc.x, npc.y + 22, false);
      } else {
        this.switchZone(targetZone, null, null, false);
      }
    }

    if (this.characterStyle !== "code") {
      await this.preloadCharacterAssets();
    }
    this._emitState();
    this._startLoop();
  }

  setMovementInput(dx, dy) {
    this.input.dx = dx;
    this.input.dy = dy;
    if (dx !== 0 || dy !== 0) {
      this.walkTarget = null;
      this._pendingNpcOpen = null;
    }
  }

  walkToPoint(wx, wy, targetNpc = null) {
    this.walkTarget = { x: wx, y: wy };
    this._pendingNpcOpen = targetNpc;
  }

  screenToWorld(clientX, clientY) {
    const rect = this.canvas.getBoundingClientRect();
    const sx = ((clientX - rect.left) / Math.max(1, rect.width)) * VIEW_W;
    const sy = ((clientY - rect.top) / Math.max(1, rect.height)) * VIEW_H;
    return {
      x: Math.max(0, Math.min(VIEW_W, sx)),
      y: Math.max(0, Math.min(VIEW_H, sy)),
    };
  }

  findNpcAtWorld(wx, wy) {
    const npcs = getResolvedZoneNpcs(this.currentZone, this.quest ? this.quest.npc_id : null);
    for (const npc of npcs) {
      if (wx >= npc.x - 16 && wx <= npc.x + 16 && wy >= npc.y - 30 && wy <= npc.y + 8) {
        return npc;
      }
    }
    return null;
  }

  _emitState() {
    if (typeof this.onStateChange !== "function") return;
    const scene = getZoneScene(this.currentZone);
    const activeQuestNpcId = this.quest ? this.quest.npc_id : null;
    const nearest = findNearestNpcInZone(this.currentZone, this.state.cobeX, this.state.cobeY, activeQuestNpcId);
    this.state.nearestNpc = nearest;
    const doneCount = this.allQuests.filter((q) => q.completed).length;
    const totalCount = this.allQuests.length || 15;

    this.onStateChange({
      zone: this.currentZone,
      zoneName: scene.name,
      portals: scene.portals || [],
      nearestNpc: nearest,
      coins: this.state.coins,
      carryingItem: (this.state.worldState && this.state.worldState.carrying_item) || null,
      battery: this.state.battery,
      xp: this.state.xp,
      doneCount,
      totalCount,
      speechLines: [...this.state.speechLines],
      cobePctX: Math.max(12, Math.min(88, (this.state.cobeX / VIEW_W) * 100)),
      cobePctY: Math.max(18, Math.min(85, ((this.state.cobeY - 26) / VIEW_H) * 100)),
    });
  }

  setThinking(active) {
    if (this._isPlayingSequence) return;
    this.state.thinking = active;
    if (active) {
      this.state.expr = 1;
      this.state.cobeSheet = "cobe_expressions_sheet";
      this.state.cobeRow = 1;
    } else {
      this.state.cobeSheet = "cobe_sheet";
      this.state.cobeRow = 0;
      this.state.cobeCol = 0;
    }
  }

  _addFlyingItem(x, y, tx, ty, item, durationMs = 420) {
    if (this.reducedMotion) return;
    this.state.flyingItems.push({ x, y, tx, ty, item, elapsed: 0, durationMs });
  }

  _addLightningArc(x1, y1, x2, y2) {
    if (this.reducedMotion) return;
    this.state.lightningArcs.push({ x1, y1, x2, y2, life: 1.0 });
  }

  triggerCelebration(cx, cy, count = 20) {
    if (this.reducedMotion) return;
    this.state.shockwaves.push({ x: cx, y: cy, r: 4, alpha: 1 });
    for (let i = 0; i < count; i += 1) {
      const ang = (Math.PI * 2 * i) / count;
      const spd = 25 + Math.random() * 35;
      this.state.particles.push({
        x: cx,
        y: cy,
        vx: Math.cos(ang) * spd * 0.025,
        vy: Math.sin(ang) * spd * 0.025 - 0.55,
        color: i % 2 === 0 ? "#38bdf8" : "#fef08a",
        life: 1,
      });
    }
  }

  _startLoop() {
    if (this._rafId !== null) return;
    const tick = (ts) => {
      const dt = this._lastTs ? Math.min(0.05, (ts - this._lastTs) / 1000) : 0.016;
      this._lastTs = ts;
      this._update(ts, dt);
      this.render(ts);
      this._rafId = requestAnimationFrame(tick);
    };
    this._rafId = requestAnimationFrame(tick);
  }

  _updateAtmosphere(dt, t) {
    let targetDusk = 0;
    let targetNight = 0;
    if (this.timeMode === "senja") {
      targetDusk = 0.85;
      targetNight = 0.25;
    } else if (this.timeMode === "malam") {
      targetDusk = 0.2;
      targetNight = 0.88;
    } else if (this.timeMode === "auto") {
      const cycle = (Math.sin(t * 0.18) + 1) * 0.5;
      targetNight = Math.max(0, (cycle - 0.55) * 1.9);
      targetDusk = Math.sin(cycle * Math.PI) * 0.8;
    }
    this.currentDusk += (targetDusk - this.currentDusk) * Math.min(1, dt * 3);
    this.currentNight += (targetNight - this.currentNight) * Math.min(1, dt * 3);
  }

  _update(ts, dt) {
    const t = ts / 1000;
    this._updateAtmosphere(dt, t);
    const targetGate = this.state.worldState && this.state.worldState.gate_open ? 1 : 0;
    this.gateOpenAnim += (targetGate - this.gateOpenAnim) * Math.min(1, dt * 6);

    if (this.zoneFade > 0) {
      this.zoneFade = Math.max(0, this.zoneFade - dt * 5.5);
    }

    this.state.dustPuffs = this.state.dustPuffs
      .map((p) => ({ ...p, x: p.x - 0.2, y: p.y - 0.1, life: p.life - 0.04 }))
      .filter((p) => p.life > 0);
    this.state.particles = this.state.particles
      .map((p) => ({ ...p, x: p.x + p.vx, y: p.y + p.vy, vy: p.vy + 0.04, life: p.life - 0.022 }))
      .filter((p) => p.life > 0);
    this.state.shockwaves = this.state.shockwaves
      .map((sw) => ({ ...sw, r: sw.r + 1.5, alpha: sw.alpha - 0.025 }))
      .filter((sw) => sw.alpha > 0);
    this.state.flyingItems = this.state.flyingItems
      .map((fi) => ({ ...fi, elapsed: fi.elapsed + dt * 1000 }))
      .filter((fi) => fi.elapsed < fi.durationMs);
    this.state.lightningArcs = this.state.lightningArcs
      .map((la) => ({ ...la, life: la.life - dt * 3.5 }))
      .filter((la) => la.life > 0);

    if (!this.reducedMotion) {
      for (const bug of this.ambientButterflies) {
        bug.phase += dt * 1.9;
      }
    }

    if (!this._isPlayingSequence) {
      let mx = this.input.dx;
      let my = this.input.dy;

      if (mx === 0 && my === 0 && this.walkTarget) {
        const dx = this.walkTarget.x - this.state.cobeX;
        const dy = this.walkTarget.y - this.state.cobeY;
        const dist = Math.hypot(dx, dy);
        if (dist <= 4) {
          this.walkTarget = null;
          if (this._pendingNpcOpen && typeof this.onArriveNpc === "function") {
            const npc = this._pendingNpcOpen;
            this._pendingNpcOpen = null;
            this.onArriveNpc(npc);
          }
        } else {
          mx = dx / dist;
          my = dy / dist;
        }
      }

      if (mx !== 0 || my !== 0) {
        const speed = 84;
        const mag = Math.hypot(mx, my) || 1;
        const nextX = this.state.cobeX + (mx / mag) * speed * dt;
        const nextY = this.state.cobeY + (my / mag) * speed * dt;

        if (ts >= this._portalCooldownUntil) {
          const portal = checkZonePortal(this.currentZone, nextX, nextY);
          if (portal) {
            this.switchZone(portal.toZone, portal.destX, portal.destY, true);
            return;
          }
        }

        const ws = this.state.worldState || {};
        if (!isPointBlockedInZone(this.currentZone, nextX, this.state.cobeY, ws)) {
          this.state.cobeX = nextX;
        }
        if (!isPointBlockedInZone(this.currentZone, this.state.cobeX, nextY, ws)) {
          this.state.cobeY = nextY;
        }

        if (Math.abs(mx) >= Math.abs(my)) {
          this.state.dir = mx < 0 ? "left" : "right";
          this.state.facing = this.state.dir;
        } else {
          this.state.dir = my < 0 ? "up" : "down";
        }
        this.state.cobeSheet = "cobe_sheet";
        this.state.cobeRow = 1;
        const wf = Math.floor(t * 9) % 4;
        this.state.cobeCol = wf;
        this.state.walkFrame = wf;
        if (!this.reducedMotion && Math.random() < 0.18) {
          this.state.dustPuffs.push({ x: this.state.cobeX - 2, y: this.state.cobeY, life: 0.8 });
        }
        if (ts - this._stepSoundTick > 260) {
          this._stepSoundTick = ts;
          sfx.playStep();
        }
        this._emitState();
      } else if (this.state.thinking && !this.reducedMotion) {
        this.state.cobeSheet = "cobe_expressions_sheet";
        this.state.cobeRow = 1;
        this.state.cobeCol = Math.floor(ts / 380) % 4;
        this.state.walkFrame = 0;
      } else {
        this.state.cobeSheet = "cobe_sheet";
        this.state.cobeRow = 0;
        const cycle = ts % 3400;
        this.state.cobeCol = cycle > 3150 ? 1 : 0;
        this.state.walkFrame = 0;
      }
    }
  }

  async _walkToPoint(tx, ty, alive, wait) {
    const startX = this.state.cobeX;
    const startY = this.state.cobeY;
    const dist = Math.hypot(tx - startX, ty - startY);
    if (dist < 4) return;
    const steps = Math.max(4, Math.min(20, Math.round(dist / 6)));
    this.state.cobeSheet = "cobe_sheet";
    this.state.cobeRow = 1;
    if (Math.abs(tx - startX) >= Math.abs(ty - startY)) {
      this.state.dir = tx < startX ? "left" : "right";
      this.state.facing = this.state.dir;
    } else {
      this.state.dir = ty < startY ? "up" : "down";
    }
    for (let i = 1; i <= steps; i += 1) {
      if (!alive()) return;
      const ratio = i / steps;
      this.state.cobeX = startX + (tx - startX) * ratio;
      this.state.cobeY = startY + (ty - startY) * ratio;
      this.state.cobeCol = i % 4;
      this.state.walkFrame = i % 4;
      if (!this.reducedMotion && i % 2 === 0) {
        this.state.dustPuffs.push({ x: this.state.cobeX - 2, y: this.state.cobeY, life: 0.8 });
      }
      this._emitState();
      await wait(40);
    }
    this.state.cobeRow = 0;
    this.state.cobeCol = 0;
    this.state.walkFrame = 0;
  }

  async playAnimations(events, questContext = null) {
    const token = ++this._animCancelToken;
    this._isPlayingSequence = true;
    this.walkTarget = null;
    this.state.thinking = false;
    this.state.speechLines = [];
    this.state.shakeOffset = 0;
    this.state.litStones = 0;

    if (questContext && typeof questContext.total_xp === "number") {
      this.state.xp = questContext.total_xp;
    }
    if (this.quest && this.quest.zone && this.currentZone !== this.quest.zone) {
      this.switchZone(this.quest.zone, null, null, false);
    }
    this._emitState();

    const alive = () => token === this._animCancelToken;
    const wait = (ms) =>
      new Promise((resolve) => {
        setTimeout(resolve, this.reducedMotion ? Math.min(ms, 100) : ms);
      });

    try {
      for (const ev of events || []) {
        if (!alive()) return;

        if (ev.type === "hud_update") {
          const vd = ev.visual_data || {};
          if (typeof vd.coins === "number") {
            this.state.coins = vd.coins;
            sfx.playCoin();
          }
          if (typeof vd.battery === "number") this.state.battery = vd.battery;
          this._emitState();
        } else if (ev.type === "world_state") {
          this.setWorldState(ev.world_state);
        } else if (ev.type === "walk_to_prop") {
          const targets = getZoneScene(this.currentZone).interactTargets || {};
          const pt = targets[ev.prop];
          if (pt) {
            await this._walkToPoint(pt.x, pt.y, alive, wait);
          }
        } else if (ev.type === "prop_interact") {
          this.state.cobeSheet = "cobe_sheet";
          this.state.cobeRow = 0;
          this.state.cobeCol = 2;
          this.state.expr = 3;

          if (ev.prop === "canteen_display") {
            sfx.playCoin();
            this._addFlyingItem(this.state.cobeX, this.state.cobeY - 12, 216, 132, "coin", 360);
            this._addFlyingItem(190, 96, this.state.cobeX, this.state.cobeY - 12, ev.carrying || "melon_bread", 420);
            this.triggerCelebration(190, 96, 14);
          } else if (ev.prop === "school_gate") {
            sfx.playPop();
            this.triggerCelebration(340, 96, 18);
            // Walk straight UNDER the newly opened School Gate arch to demonstrate overhead depth!
            await this._walkToPoint(340, 74, alive, wait);
            await wait(160);
            await this._walkToPoint(340, 128, alive, wait);
          } else if (ev.prop === "club_lockers") {
            sfx.playPop();
            this._addFlyingItem(40, 96, this.state.cobeX, this.state.cobeY - 12, "key", 420);
            this.triggerCelebration(40, 96, 14);
          } else {
            sfx.playPop();
            this.triggerCelebration(this.state.cobeX, this.state.cobeY - 12, 14);
          }

          if (ev.carrying) {
            this.state.popItem = { name: ev.carrying, progress: 0 };
            for (let f = 1; f <= 8; f += 1) {
              if (!alive()) return;
              this.state.popItem = { name: ev.carrying, progress: f / 8 };
              await wait(55);
            }
            this.state.popItem = null;
          } else {
            await wait(300);
          }
        } else if (ev.type === "oop_overlay") {
          this.state.oopOverlay = ev.overlay || null;
          sfx.playZap();
        } else if (ev.type === "confused") {
          this.state.oopOverlay = null;
          this.state.expr = 1;
          this.state.cobeSheet = "cobe_expressions_sheet";
          this.state.cobeRow = 0;
          sfx.playError();
          if (ev.stdout_lines && ev.stdout_lines.length) {
            this.state.speechLines = ev.stdout_lines.slice(0, 3);
            this._emitState();
          }
          const offsets = this.reducedMotion ? [0] : [-3, 3, -2, 2, 0];
          for (let i = 0; i < 4; i += 1) {
            if (!alive()) return;
            this.state.cobeCol = i;
            this.state.shakeOffset = offsets[i % offsets.length];
            await wait(220);
          }
          this.state.shakeOffset = 0;
        } else if (ev.type === "speech_lines") {
          this.state.cobeSheet = "cobe_sheet";
          this.state.cobeRow = 0;
          this.state.cobeCol = 2;
          const lines = ev.lines || [];
          for (const line of lines) {
            if (!alive()) return;
            this.state.speechLines = [...this.state.speechLines, line].slice(-3);
            this._emitState();
            sfx.playTalk();
            await wait(lines.length > 1 ? 360 : 580);
          }
        } else if (ev.type === "item_pop") {
          const items = ev.items || [];
          for (const item of items.slice(0, 5)) {
            if (!alive()) return;
            sfx.playPop();
            this._spawnParticles(this.state.cobeX, this.state.cobeY - 14, "#FACC15", 8);
            for (let f = 0; f <= 7; f += 1) {
              if (!alive()) return;
              this.state.popItem = { name: item, progress: f / 7 };
              await wait(40);
            }
          }
          this.state.popItem = null;
        } else if (ev.type === "walk_steps") {
          const scene = getZoneScene(this.currentZone);
          const stones = this.currentZone === 4 ? scene.steppingStones || [] : [];
          const steps = Math.max(1, Math.min(8, ev.steps || 4));
          const labels = ev.labels || [];

          if (stones.length) {
            for (let s = 0; s < Math.min(steps, stones.length); s += 1) {
              if (!alive()) return;
              const st = stones[s];
              await this._walkToPoint(st.x, st.y, alive, wait);
              this.state.litStones = s + 1;
              sfx.playPop();
              this.triggerCelebration(st.x, st.y - 4, 8);
              await wait(140);
            }
          } else {
            const dx = this.state.cobeX > VIEW_W - 80 ? -14 : 14;
            for (let s = 0; s < steps; s += 1) {
              if (!alive()) return;
              if (labels[s]) {
                this.state.speechLines = [String(labels[s])];
                this._emitState();
              }
              sfx.playStep();
              await this._walkToPoint(this.state.cobeX + dx, this.state.cobeY, alive, wait);
            }
          }
        } else if (ev.type === "battery_steps") {
          const steps = ev.steps && ev.steps.length ? ev.steps : [40, 60, 80, 100];
          for (const val of steps) {
            if (!alive()) return;
            this.state.battery = val;
            this.state.speechLines = [`Battery: ${val}%`];
            sfx.playZap();
            this._addLightningArc(this.state.cobeX - 24, this.state.cobeY - 46, this.state.cobeX, this.state.cobeY - 22);
            this._spawnParticles(this.state.cobeX, this.state.cobeY - 16, "#38BDF8", 8);
            this._emitState();
            await wait(340);
          }
        } else if (ev.type === "collect") {
          const crystalPt = (getZoneScene(this.currentZone).interactTargets || {}).park_crystal;
          if (crystalPt) {
            await this._walkToPoint(crystalPt.x, crystalPt.y, alive, wait);
          }
          if (!alive()) return;
          this.state.expr = 3;
          this.state.cobeSheet = "cobe_sheet";
          this.state.cobeRow = 2;
          sfx.playFanfare();
          if (crystalPt) {
            this._addFlyingItem(this.state.cobeX, this.state.cobeY - 14, crystalPt.x, crystalPt.y - 24, "orb", 380);
            this.triggerCelebration(crystalPt.x, crystalPt.y - 18, 22);
          } else {
            this.triggerCelebration(this.state.cobeX, this.state.cobeY - 14, 20);
          }
          await wait(460);
        } else if (ev.type === "celebrate") {
          this.state.expr = 3;
          this.state.cobeSheet = "cobe_sheet";
          this.state.cobeRow = 3;
          sfx.playFanfare();
          const archPt = (getZoneScene(this.currentZone).interactTargets || {}).finish_arch;
          if (archPt) {
            await this._walkToPoint(archPt.x, archPt.y - 20, alive, wait);
          }
          this.triggerCelebration(this.state.cobeX, this.state.cobeY - 14, 24);
          await wait(550);
        } else if (ev.type === "wave") {
          this.state.expr = 3;
          this.state.cobeSheet = "cobe_sheet";
          this.state.cobeRow = 0;
          sfx.playPop();
          this.triggerCelebration(this.state.cobeX, this.state.cobeY - 14, 16);
          for (const col of [2, 3, 2, 3, 0]) {
            if (!alive()) return;
            this.state.cobeCol = col;
            await wait(120);
          }
        } else if (ev.type === "npc_react") {
          if (this.quest && this.quest.npc_id) {
            this.state.npcCols.set(this.quest.npc_id, ev.pose === "celebrate" ? 3 : 2);
          }
          await wait(160);
        }
      }
    } finally {
      if (alive()) {
        this._isPlayingSequence = false;
        this.state.cobeRow = 0;
        this.state.cobeCol = 0;
        this.state.walkFrame = 0;
        this.state.speechLines = [];
        this._emitState();
      }
    }
  }

  _spawnParticles(x, y, color, count) {
    if (this.reducedMotion) return;
    for (let i = 0; i < count; i += 1) {
      const angle = (Math.PI * 2 * i) / count + Math.random() * 0.4;
      const speed = 0.5 + Math.random() * 0.9;
      this.state.particles.push({
        x,
        y,
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed - 0.7,
        color,
        life: 1,
      });
    }
  }

  _npcHasOpenQuests(npcId) {
    if (!this.allQuests.length) return true;
    const owned = this.allQuests.filter((q) => q.npc_id === npcId);
    if (!owned.length) return false;
    return owned.some((q) => !q.completed);
  }

  render(ts = 0) {
    const ctx = this.ctx;
    const t = ts / 1000;
    const z = this.currentZone;
    const scene = getZoneScene(z);
    const ws = this.state.worldState || {};

    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, VIEW_W, VIEW_H);

    // =========================================================================
    // PASS 1: STATIC TERRAIN + INTERACTIVE GRASS TUFTS + GROUND ANIMATIONS
    // =========================================================================
    ctx.drawImage(this.terrainByZone[z] || this.terrainByZone[1], 0, 0);

    for (const g of this.grassByZone[z] || []) {
      const dist = Math.hypot(g.x - this.state.cobeX, g.y - this.state.cobeY);
      const targetBend =
        dist < 14
          ? Math.sign(g.x - this.state.cobeX || 1) * (14 - dist) * 0.28
          : Math.sin(t * 2.2 + g.x) * 0.7;
      g.bend += (targetBend - g.bend) * 0.2;
      const b = Math.round(g.bend);
      px(ctx, g.x, g.y, 1, 2, PAL.grassDeep);
      px(ctx, g.x + b, g.y - 2, 1, 2, PAL.grassHighlight);
    }

    drawZoneGroundAnim(z, ctx, t, ws, this.state.litStones);
    for (const animal of scene.animals || []) {
      if (animal.layer === "water") {
        drawZoneAnimal(ctx, animal, t);
      }
    }

    // =========================================================================
    // PASS 2: Y-SORTED WORLD ENTITIES (WALLS, DOORS, GATES, FENCES, NPCs, ANIMALS, COBE)
    // =========================================================================
    const drawables = getZoneYEntities(z, t, this.currentNight, ws, this.gateOpenAnim).map((e) => ({
      sortY: e.sortY,
      draw: () => e.draw(ctx),
    }));

    for (const animal of scene.animals || []) {
      if (!animal.layer || animal.layer === "ground") {
        drawables.push({
          sortY: animal.y,
          draw: () => drawZoneAnimal(ctx, animal, t),
        });
      }
    }

    const activeQuestNpcId = this.quest ? this.quest.npc_id : null;
    const npcs = getResolvedZoneNpcs(z, activeQuestNpcId);
    for (const npc of npcs) {
      const isNear = this.state.nearestNpc && this.state.nearestNpc.id === npc.id;
      const isOpen = this._npcHasOpenQuests(npc.id);
      const customSheet = this.customSprites[npc.id];
      const sheet = customSheet || (this.characterStyle === "all_assets" ? this.images.get(npc.id) : null);
      const col = this.state.npcCols.get(npc.id) ?? 2;

      drawables.push({
        sortY: npc.y,
        draw: () => {
          if (isNear) {
            ctx.strokeStyle = "#facc15";
            ctx.lineWidth = 1.5;
            ctx.beginPath();
            ctx.ellipse(npc.x, npc.y + 1, 10, 4, 0, 0, Math.PI * 2);
            ctx.stroke();
          }
          if (sheet) {
            px(ctx, npc.x - 5, npc.y - 1, 11, 3, "rgba(28, 34, 26, 0.35)");
            drawSheetFrame(ctx, sheet, 4, 1, isNear ? 0 : col, 0, npc.x - 12, npc.y - 24, 24, 26, false);
          } else {
            drawCodeNpc(ctx, npc, t);
          }
          drawQuestMarker(ctx, npc.x, npc.y, isOpen, isNear, t);
        },
      });
    }

    drawables.push({
      sortY: this.state.cobeY,
      draw: () => {
        const cx = Math.round(this.state.cobeX + this.state.shakeOffset);
        const cy = Math.round(this.state.cobeY);
        const customCobe = this.customSprites.cobe_sheet;
        const customExpr = this.customSprites.cobe_expressions_sheet;
        const useCobeAsset =
          Boolean(customCobe) || this.characterStyle === "cobe_asset" || this.characterStyle === "all_assets";
        const sheet = customCobe || (useCobeAsset ? this.images.get(this.state.cobeSheet) : null);
        const exprSheet = customExpr || (useCobeAsset ? this.images.get("cobe_expressions_sheet") : null);

        if (sheet) {
          px(ctx, cx - 5, cy - 1, 11, 3, "rgba(28, 34, 26, 0.35)");
          const flipX = this.state.facing === "left";
          if (this.state.walkFrame === 0 && this.state.expr > 0 && exprSheet) {
            drawSheetFrame(ctx, exprSheet, 4, 2, this.state.expr - 1, 0, cx - 13, cy - 25, 26, 28, flipX);
          } else {
            drawSheetFrame(ctx, sheet, 4, 4, this.state.cobeCol, this.state.cobeRow, cx - 13, cy - 25, 26, 28, flipX);
          }
          if (ws.carrying_item) {
            const ox = this.state.facing === "left" ? cx - 18 : cx + 9;
            drawPixelItem(ctx, ws.carrying_item, ox, cy - 13);
          }
        } else {
          drawCodeCobe(ctx, cx, cy, {
            facing: this.state.facing,
            dir: this.state.dir,
            walkFrame: this.state.walkFrame,
            expr: this.state.expr,
            carryingItem: ws.carrying_item,
            shakeOffset: 0,
            t,
          });
        }
      },
    });

    drawables.sort((a, b) => a.sortY - b.sortY);
    for (const entry of drawables) entry.draw();

    // =========================================================================
    // PASS 3: OVERHEAD LAYER (ROOFS, CHIMNEYS, ARCH LINTELS, TREE CANOPIES)
    // =========================================================================
    drawZoneOverhead(z, ctx, t, this.currentNight, ws);

    for (const animal of scene.animals || []) {
      if (animal.layer === "air") {
        drawZoneAnimal(ctx, animal, t);
      }
    }

    // Dust, flying items, pop item, lightning, shockwaves, sparkles, butterflies
    for (const puff of this.state.dustPuffs) {
      ctx.fillStyle = `rgba(255, 255, 255, ${puff.life * 0.65})`;
      ctx.fillRect(Math.round(puff.x), Math.round(puff.y), 3, 3);
    }

    for (const fi of this.state.flyingItems) {
      const p = Math.min(1, fi.elapsed / fi.durationMs);
      const ix = fi.x + (fi.tx - fi.x) * p;
      const iy = fi.y + (fi.ty - fi.y) * p - Math.sin(p * Math.PI) * 18;
      drawPixelItem(ctx, fi.item, ix - 5, iy - 5);
    }

    if (this.state.popItem) {
      const liftY = this.state.cobeY - 26 - Math.sin(this.state.popItem.progress * Math.PI) * 16;
      drawPixelItem(ctx, this.state.popItem.name, this.state.cobeX - 5, liftY);
    }

    for (const la of this.state.lightningArcs) {
      ctx.save();
      ctx.strokeStyle = `rgba(56, 189, 248, ${la.life})`;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(la.x1, la.y1);
      ctx.lineTo((la.x1 + la.x2) / 2 - 4, (la.y1 + la.y2) / 2);
      ctx.lineTo(la.x2, la.y2);
      ctx.stroke();
      ctx.restore();
    }

    for (const sw of this.state.shockwaves) {
      ctx.save();
      ctx.strokeStyle = `rgba(56, 189, 248, ${sw.alpha})`;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(sw.x, sw.y, sw.r, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }

    for (const pt of this.state.particles) {
      ctx.globalAlpha = Math.max(0, pt.life);
      ctx.fillStyle = pt.color;
      ctx.fillRect(Math.round(pt.x), Math.round(pt.y), 2, 2);
      ctx.globalAlpha = 1;
    }

    for (const bug of this.ambientButterflies) {
      const bx = Math.round(bug.x + Math.cos(bug.phase) * 10);
      const by = Math.round(bug.y + Math.sin(bug.phase * 1.7) * 6);
      const bFrame = Math.floor(t * 8 + bug.phase) % 2;
      drawSprite(ctx, "butterfly", bFrame, bx, by, {
        paletteOverrides: { t: bug.color, T: bug.color },
      });
    }

    // Dusk / Night grading + additive glows + fireflies
    if (this.currentDusk > 0.02) {
      ctx.fillStyle = `rgba(235, 115, 52, ${this.currentDusk * 0.22})`;
      ctx.fillRect(0, 0, VIEW_W, VIEW_H);
    }
    if (this.currentNight > 0.02 || ws.lamps_lit || ws.crystal_powered) {
      if (this.currentNight > 0.02) {
        ctx.fillStyle = `rgba(14, 24, 52, ${this.currentNight * 0.48})`;
        ctx.fillRect(0, 0, VIEW_W, VIEW_H);
      }
      ctx.save();
      ctx.globalCompositeOperation = "lighter";

      if (this.currentNight > 0.15) {
        for (const g of scene.windowGlows || []) {
          const glow = ctx.createRadialGradient(g.x, g.y, 2, g.x, g.y, g.r);
          glow.addColorStop(0, `rgba(254, 240, 138, ${this.currentNight * 0.45})`);
          glow.addColorStop(1, "rgba(254, 240, 138, 0)");
          ctx.fillStyle = glow;
          ctx.fillRect(g.x - g.r, g.y - g.r, g.r * 2, g.r * 2);
        }

        for (let i = 0; i < this.fireflies.length; i += 1) {
          const ff = this.fireflies[i];
          const fx = ff.x + Math.sin(t * 1.1 + ff.phase) * 12;
          const fy = ff.y + Math.cos(t * 0.9 + i) * 9;
          const pulse = (Math.sin(t * 4 + ff.phase) + 1) * 0.5;
          if (pulse > 0.25) {
            px(ctx, fx, fy, 2, 2, `rgba(250, 250, 130, ${this.currentNight * pulse})`);
          }
        }
      }

      if (ws.crystal_powered && (z === 1 || z === 4)) {
        const cx = z === 1 ? 400 : 250;
        const cy = z === 1 ? 122 : 116;
        const cg = ctx.createRadialGradient(cx, cy, 2, cx, cy, 26);
        cg.addColorStop(0, "rgba(56, 189, 248, 0.48)");
        cg.addColorStop(1, "rgba(56, 189, 248, 0)");
        ctx.fillStyle = cg;
        ctx.fillRect(cx - 26, cy - 26, 52, 52);
      }
      ctx.restore();
    }

    // Level 3 OOP overlay at native 480x270 1:1 scale
    if (this.state.oopOverlay) {
      this._drawOopOverlay();
    }

    if (this.zoneFade > 0) {
      ctx.fillStyle = `rgba(20, 26, 21, ${this.zoneFade * 0.65})`;
      ctx.fillRect(0, 0, VIEW_W, VIEW_H);
    }
  }

  _drawOopOverlay() {
    const ctx = this.ctx;
    const ov = this.state.oopOverlay;
    if (!ov) return;

    ctx.save();
    for (const rect of ov.rects || []) {
      const x = Math.round(rect.x || 0);
      const y = Math.round(rect.y || 0);
      const w = Math.max(8, Math.round(rect.w || 40));
      const h = Math.max(8, Math.round(rect.h || 30));
      const color = rect.color || "#38BDF8";
      ctx.fillStyle = "rgba(56, 189, 248, 0.18)";
      ctx.fillRect(x, y, w, h);
      ctx.strokeStyle = color;
      ctx.lineWidth = 2;
      ctx.strokeRect(x + 1, y + 1, w - 2, h - 2);
    }

    for (const clk of ov.clicks || []) {
      const cx = Math.round(clk.x || 0);
      const cy = Math.round(clk.y || 0);
      const color = clk.hit ? "#22C55E" : "#EF4444";
      ctx.strokeStyle = color;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(cx - 6, cy);
      ctx.lineTo(cx + 6, cy);
      ctx.moveTo(cx, cy - 6);
      ctx.lineTo(cx, cy + 6);
      ctx.stroke();
      ctx.fillStyle = color;
      ctx.fillRect(cx - 2, cy - 2, 4, 4);
    }
    ctx.restore();
  }
}

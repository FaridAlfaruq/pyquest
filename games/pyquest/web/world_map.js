/* 480x270 (16:9) 4-Zone Natural Cozy Village layout with logical wall-gate junctions, backyard roof depth, and zero road overlaps. */

export const VIEW_W = 480;
export const VIEW_H = 270;

export const NPC_META = {
  npc_cat_scarf: {
    id: "npc_cat_scarf",
    name: "Calico Cat",
    role: "School Gate",
    badge: "CAT",
    bodyCol: "#f5efe6",
    headCol: "#faf6f0",
    earCol: "#9a4a24",
    accent: "scarf",
  },
  npc_bunny_ribbon: {
    id: "npc_bunny_ribbon",
    name: "Bunny Ribbon",
    role: "Eco-Garden",
    badge: "BUN",
    bodyCol: "#2d4c8a",
    headCol: "#faf6f0",
    earCol: "#f5efe6",
    accent: "ribbon",
  },
  npc_panda_chef: {
    id: "npc_panda_chef",
    name: "Chef Panda",
    role: "Village Bakery",
    badge: "PAN",
    bodyCol: "#d94e45",
    headCol: "#faf6f0",
    earCol: "#2e222f",
    accent: "chef",
  },
  npc_raccoon_clerk: {
    id: "npc_raccoon_clerk",
    name: "Raccoon Clerk",
    role: "School Co-op",
    badge: "RAC",
    bodyCol: "#2b7a4b",
    headCol: "#b5aea4",
    earCol: "#635b52",
    accent: "visor",
  },
  npc_fox_cap: {
    id: "npc_fox_cap",
    name: "Fox Cap",
    role: "Robotics Workshop",
    badge: "FOX",
    bodyCol: "#2563eb",
    headCol: "#e06b2b",
    earCol: "#9a3b14",
    accent: "cap",
  },
  npc_owl_ranger: {
    id: "npc_owl_ranger",
    name: "Professor Owl",
    role: "Eco-Pond Park",
    badge: "OWL",
    bodyCol: "#2f6b4f",
    headCol: "#8b5e3c",
    earCol: "#5c3b24",
    accent: "owl",
  },
};

export const WORLD_NPCS = Object.values(NPC_META);

export const ZONE_SCENES = {
  1: {
    zone: 1,
    name: "Zone 1: School Courtyard",
    spawn: { x: 190, y: 178 },
    npcs: [{ id: "npc_cat_scarf", x: 218, y: 152 }],
    portals: [
      { x: 320, y: 0, w: 40, h: 20, toZone: 2, destX: 340, destY: 244, label: "Zone 2", arrow: "up" },
      { x: 462, y: 162, w: 18, h: 34, toZone: 3, destX: 24, destY: 178, label: "Zone 3", arrow: "right" },
    ],
    trees: [
      { x: 28, y: 122, type: "birch", seed: 0.5 },
      { x: 446, y: 130, type: "oak", seed: 1.4 },
      { x: 294, y: 242, type: "birch", seed: 2.2 },
      { x: 432, y: 246, type: "oak", seed: 3.1 },
      { x: 118, y: 248, type: "oak", seed: 4.0 },
    ],
    pathRects: [
      // Main courtyard avenue left-to-right (to Zone 3)
      { x: 108, y: 164, w: 372, h: 30 },
      // Flagstone spur from Schoolhouse door to courtyard avenue
      { x: 174, y: 114, w: 34, h: 58 },
      // Gate avenue up to Zone 2
      { x: 322, y: 0, w: 36, h: 172 },
      // Side garden lane around Caretaker Cottage (allows walking behind its roof!)
      { x: 22, y: 118, w: 96, h: 24 },
      { x: 100, y: 118, w: 22, h: 72 },
    ],
    solidRects: [
      // North koi pond behind west campus wall
      { x: 0, y: 0, w: 132, h: 86 },
      // Continuous Campus Wall (west, mid, east segments)
      { x: 0, y: 92, w: 136, h: 18 },
      { x: 244, y: 92, w: 72, h: 18 },
      { x: 364, y: 92, w: 116, h: 18 },
      // 2-Story Schoolhouse front wall footprint (y: 72..114)
      { x: 136, y: 72, w: 108, h: 42 },
      // Gate brick pillars
      { x: 312, y: 84, w: 12, h: 28 },
      { x: 356, y: 84, w: 12, h: 28 },
      // Notice board hugging campus wall
      { x: 264, y: 110, w: 32, h: 16 },
      // Caretaker Cottage front base ONLY (y: 152..184 so Cobe walks behind roof y: 124..148!)
      { x: 36, y: 152, w: 60, h: 32 },
      // Recessed courtyard flowerbed (bottom-left)
      { x: 26, y: 204, w: 74, h: 48 },
      // Picket fence & bench below road
      { x: 138, y: 214, w: 120, h: 20 },
      // Gate Crystal Pedestal
      { x: 392, y: 124, w: 18, h: 16 },
    ],
    gateBlockRect: { x: 322, y: 88, w: 36, h: 22 },
    interactTargets: {
      school_gate: { x: 340, y: 128 },
      park_crystal: { x: 400, y: 148 },
    },
    windowGlows: [
      { x: 164, y: 92, r: 22 },
      { x: 218, y: 92, r: 22 },
      { x: 190, y: 54, r: 24 },
      { x: 76, y: 168, r: 18 },
    ],
    animals: [
      { id: "butterfly", x: 64, y: 224, layer: "air", tint: "#facc15", rx: 14, ry: 8, speed: 1.3 },
    ],
  },

  2: {
    zone: 2,
    name: "Zone 2: Bakery & Eco-Farm",
    spawn: { x: 216, y: 174 },
    npcs: [
      { id: "npc_bunny_ribbon", x: 132, y: 164 },
      { id: "npc_panda_chef", x: 216, y: 138 },
      { id: "npc_raccoon_clerk", x: 392, y: 142 },
    ],
    portals: [
      { x: 320, y: 250, w: 40, h: 20, toZone: 1, destX: 340, destY: 36, label: "Zone 1", arrow: "down" },
      { x: 462, y: 162, w: 18, h: 34, toZone: 4, destX: 24, destY: 176, label: "Zone 4", arrow: "right" },
    ],
    trees: [
      { x: 38, y: 48, type: "birch", seed: 0.9 },
      { x: 318, y: 58, type: "oak", seed: 1.7 },
      { x: 446, y: 122, type: "birch", seed: 2.5 },
      { x: 46, y: 244, type: "oak", seed: 3.4 },
      { x: 422, y: 246, type: "birch", seed: 4.2 },
    ],
    pathRects: [
      // Village Bakery street connecting eco-garden -> plaza -> Zone 4
      { x: 122, y: 162, w: 358, h: 30 },
      // South avenue connecting to Zone 1 School Gate
      { x: 322, y: 184, w: 36, h: 86 },
      // Bakery porch spur
      { x: 174, y: 122, w: 84, h: 46 },
      // Co-op spur
      { x: 374, y: 118, w: 36, h: 50 },
      // Backyard lane behind Bakery & Co-op roofs
      { x: 132, y: 44, w: 176, h: 26 },
    ],
    solidRects: [
      // Eco-Farm garden bed (left)
      { x: 16, y: 80, w: 98, h: 108 },
      // Bakery front wall footprint (y: 78..122, roof extends up to y: 22 so Cobe walks behind roof!)
      { x: 146, y: 78, w: 142, h: 44 },
      // Co-op vending & menu stall
      { x: 356, y: 76, w: 72, h: 42 },
      // Picnic tables below road
      { x: 146, y: 214, w: 50, h: 22 },
      { x: 242, y: 214, w: 50, h: 22 },
    ],
    interactTargets: {
      canteen_display: { x: 190, y: 134 },
      canteen_counter: { x: 242, y: 134 },
    },
    windowGlows: [
      { x: 164, y: 92, r: 22 },
      { x: 266, y: 92, r: 22 },
    ],
    animals: [
      { id: "cow", x: 84, y: 212, rx: 10, speed: 0.42 },
      { id: "sheep", x: 116, y: 234, rx: 10, speed: 0.55 },
      { id: "chicken", x: 54, y: 204, rx: 10, speed: 0.72 },
      { id: "chicken", x: 320, y: 122, rx: 10, speed: 0.8 },
      { id: "sleep_cat", x: 256, y: 130, rx: 0, speed: 0 },
    ],
  },

  3: {
    zone: 3,
    name: "Zone 3: Robotics Workshop",
    spawn: { x: 229, y: 176 },
    npcs: [{ id: "npc_fox_cap", x: 229, y: 142 }],
    portals: [
      { x: 0, y: 162, w: 18, h: 34, toZone: 1, destX: 446, destY: 178, label: "Zone 1", arrow: "left" },
      { x: 120, y: 0, w: 38, h: 20, toZone: 4, destX: 140, destY: 244, label: "Zone 4", arrow: "up" },
    ],
    trees: [
      { x: 34, y: 244, type: "oak", seed: 0.7 },
      { x: 176, y: 246, type: "birch", seed: 1.5 },
      { x: 326, y: 244, type: "oak", seed: 2.3 },
      { x: 452, y: 238, type: "birch", seed: 3.6 },
      { x: 438, y: 56, type: "birch", seed: 4.5 },
    ],
    pathRects: [
      // Main courtyard avenue from Zone 1 across Workshop & Arena
      { x: 0, y: 162, w: 436, h: 30 },
      // North avenue to Zone 4
      { x: 122, y: 0, w: 34, h: 172 },
      // Covered Smart Locker Pavilion concrete entry spur
      { x: 42, y: 122, w: 46, h: 46 },
      // Robotics Maker Workshop garage concrete ramp
      { x: 204, y: 122, w: 50, h: 46 },
      // Robot Testing Arena entry walkway
      { x: 370, y: 150, w: 46, h: 18 },
    ],
    solidRects: [
      // Covered Smart Locker Pavilion (brick annex + 4 lockers + keypad + noticeboard + bench)
      { x: 18, y: 66, w: 92, h: 56 },
      // Robotics Maker Workshop front wall footprint (y: 74..122, roof y: 18..76)
      { x: 166, y: 74, w: 126, h: 48 },
      // Separated Concrete Robot Testing Arena & Charging Yard (34px clear margin from Workshop!)
      { x: 326, y: 72, w: 138, h: 80 },
      // Courtyard bench below road
      { x: 214, y: 214, w: 44, h: 18 },
    ],
    interactTargets: {
      club_lockers: { x: 64, y: 134 },
    },
    windowGlows: [
      { x: 188, y: 94, r: 22 },
      { x: 86, y: 96, r: 18 },
      { x: 394, y: 86, r: 20 },
    ],
  },

  4: {
    zone: 4,
    name: "Zone 4: Eco-Pond Park",
    spawn: { x: 250, y: 176 },
    npcs: [{ id: "npc_owl_ranger", x: 162, y: 146 }],
    portals: [
      { x: 0, y: 162, w: 18, h: 34, toZone: 2, destX: 446, destY: 176, label: "Zone 2", arrow: "left" },
      { x: 120, y: 250, w: 40, h: 20, toZone: 3, destX: 138, destY: 36, label: "Zone 3", arrow: "down" },
    ],
    trees: [
      { x: 42, y: 238, type: "oak", seed: 1.1 },
      { x: 176, y: 66, type: "birch", seed: 2.0 },
      { x: 320, y: 62, type: "oak", seed: 2.8 },
      { x: 438, y: 236, type: "birch", seed: 3.9 },
      { x: 334, y: 244, type: "oak", seed: 4.8 },
    ],
    pathRects: [
      // Park promenade from Zone 2 across stepping stones
      { x: 0, y: 162, w: 360, h: 30 },
      // South road to Zone 3
      { x: 122, y: 182, w: 36, h: 88 },
      // Flagstone Finish Arch & Crystal plaza
      { x: 214, y: 86, w: 72, h: 84 },
      // Pond bridge approach
      { x: 90, y: 92, w: 32, h: 78 },
    ],
    solidRects: [
      // Eco-Pond shoreline (bridge at x 90..122, y 92..106 is walkable!)
      { x: 12, y: 12, w: 146, h: 76 },
      // Finish Arch left & right pillars ONLY (center x 228..272 is open to walk UNDER arch!)
      { x: 214, y: 78, w: 14, h: 26 },
      { x: 272, y: 78, w: 14, h: 26 },
      // Crystal Pedestal
      { x: 241, y: 118, w: 18, h: 14 },
      // Flush Duck & Chicken Sanctuary Pen
      { x: 344, y: 28, w: 116, h: 98 },
      // Park bench below promenade
      { x: 196, y: 214, w: 44, h: 18 },
    ],
    interactTargets: {
      park_crystal: { x: 250, y: 142 },
      finish_arch: { x: 250, y: 102 },
    },
    steppingStones: [
      { x: 186, y: 176 },
      { x: 218, y: 176 },
      { x: 250, y: 176 },
      { x: 282, y: 176 },
      { x: 314, y: 176 },
    ],
    windowGlows: [
      { x: 196, y: 112, r: 24 },
      { x: 304, y: 112, r: 24 },
    ],
    animals: [
      { id: "duck_swim", x: 76, y: 54, layer: "water", rx: 22, speed: 0.65 },
      { id: "duck_walk", x: 386, y: 92, rx: 16, speed: 0.75 },
      { id: "chicken", x: 428, y: 98, rx: 12, speed: 0.85 },
      { id: "dragonfly", x: 52, y: 38, layer: "air", rx: 18, ry: 7, speed: 1.8 },
      { id: "butterfly", x: 118, y: 48, layer: "air", tint: "#f472b6", rx: 12, ry: 6, speed: 1.4 },
    ],
  },
};

export function getZoneScene(zone) {
  return ZONE_SCENES[zone] || ZONE_SCENES[1];
}

export function getResolvedZoneNpcs(zone, _activeQuestNpcId = null) {
  const scene = getZoneScene(zone);
  return scene.npcs.map((entry) => {
    const meta = NPC_META[entry.id] || NPC_META.npc_cat_scarf;
    return { ...meta, x: entry.x, y: entry.y };
  });
}

export function isPointOnPathInZone(zone, x, y) {
  const scene = getZoneScene(zone);
  for (const r of scene.pathRects) {
    if (x >= r.x && x <= r.x + r.w && y >= r.y && y <= r.y + r.h) {
      return true;
    }
  }
  return false;
}

export function isPointBlockedInZone(zone, x, y, worldState = {}) {
  if (x < 10 || x > VIEW_W - 10 || y < 18 || y > VIEW_H - 8) {
    return true;
  }
  const scene = getZoneScene(zone);
  const foot = { x: x - 5, y: y - 4, w: 10, h: 6 };
  for (const r of scene.solidRects) {
    if (
      foot.x < r.x + r.w &&
      foot.x + foot.w > r.x &&
      foot.y < r.y + r.h &&
      foot.y + foot.h > r.y
    ) {
      return true;
    }
  }
  if (scene.gateBlockRect && !worldState.gate_open) {
    const g = scene.gateBlockRect;
    if (
      foot.x < g.x + g.w &&
      foot.x + foot.w > g.x &&
      foot.y < g.y + g.h &&
      foot.y + foot.h > g.y
    ) {
      return true;
    }
  }
  return false;
}

export function findNearestNpcInZone(zone, cobeX, cobeY, activeQuestNpcId = null, maxDist = 30) {
  const list = getResolvedZoneNpcs(zone, activeQuestNpcId);
  let best = null;
  let bestDist = maxDist;
  for (const npc of list) {
    const d = Math.hypot(cobeX - npc.x, cobeY - npc.y);
    if (d <= bestDist) {
      bestDist = d;
      best = npc;
    }
  }
  return best;
}

export function checkZonePortal(zone, x, y) {
  const scene = getZoneScene(zone);
  for (const p of scene.portals) {
    if (x >= p.x && x <= p.x + p.w && y >= p.y && y <= p.y + p.h) {
      return p;
    }
  }
  return null;
}

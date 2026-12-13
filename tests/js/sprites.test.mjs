import assert from "node:assert/strict";
import { SPRITE_DEFS, validateSprites } from "../../games/pyquest/web/sprites.js";

const errors = validateSprites();
assert.deepEqual(errors, [], `Sprite matrix validation errors: ${errors.join("; ")}`);

const requiredChars = [
  "cobe_down",
  "cobe_up",
  "cobe_side",
  "npc_cat_scarf",
  "npc_bunny_ribbon",
  "npc_panda_chef",
  "npc_raccoon_clerk",
  "npc_fox_cap",
  "npc_owl_ranger",
];

for (const id of requiredChars) {
  const def = SPRITE_DEFS[id];
  assert.ok(def, `Missing character sprite: ${id}`);
  assert.ok(def.frames.length >= 2, `${id} must have >= 2 frames`);
  assert.equal(def.frames[0].length, 24, `${id} height must be 24`);
  assert.equal(def.frames[0][0].length, 16, `${id} width must be 16`);
}

for (const id of ["chicken", "cow", "sheep", "sleep_cat", "duck_swim", "duck_walk", "butterfly", "dragonfly"]) {
  const def = SPRITE_DEFS[id];
  assert.ok(def, `Missing animal/insect sprite: ${id}`);
  assert.ok(def.frames.length >= 2, `${id} must have >= 2 frames`);
}

console.log(`SPRITES_OK: ${Object.keys(SPRITE_DEFS).length} sprite definitions validated.`);

// World themes (roadmap F1.1): levels 1-2 keep the base village; themed levels overlay it.
const { ZONE_SCENES, LEVEL_THEMES, getZoneScene, setActiveLevel, getResolvedZoneNpcs } = await import(
  "../../games/pyquest/web/world_map.js"
);
for (const lvl of [1, 2]) {
  for (const z of [1, 2, 3, 4]) assert.equal(getZoneScene(z, lvl), ZONE_SCENES[z], `Level ${lvl} zone ${z} must be the base scene`);
}
for (const lvl of [3, 4, 5]) {
  for (const z of [1, 2, 3, 4]) {
    const scene = getZoneScene(z, lvl);
    assert.equal(scene.name, LEVEL_THEMES[lvl][z].name);
    assert.ok(scene.name.startsWith(`Zone ${z}: `), `Theme name must keep the zone number: ${scene.name}`);
    assert.deepEqual(scene.solidRects.slice(0, ZONE_SCENES[z].solidRects.length), ZONE_SCENES[z].solidRects, "Theme must keep base collision");
  }
}
// Guest NPCs (roadmap F1.2): sprite + meta exist, they stand on a walkable path, and sit away from residents.
const { NPC_META, isPointOnPathInZone, isPointBlockedInZone, checkZonePortal } = await import("../../games/pyquest/web/world_map.js");
for (const lvl of [3, 4, 5]) {
  for (const z of [1, 2, 3, 4]) {
    const guests = LEVEL_THEMES[lvl][z].npcs || [];
    assert.ok(guests.length >= 1, `Level ${lvl} zone ${z} needs a guest NPC`);
    for (const g of guests) {
      assert.ok(NPC_META[g.id], `Missing NPC_META for ${g.id}`);
      const def = SPRITE_DEFS[g.id];
      assert.ok(def && def.frames.length >= 2, `Missing 2-frame sprite for ${g.id}`);
      assert.equal(def.frames[0].length, 24, `${g.id} height must be 24`);
      assert.equal(def.frames[0][0].length, 16, `${g.id} width must be 16`);
      setActiveLevel(lvl);
      assert.ok(isPointOnPathInZone(z, g.x, g.y) && !isPointBlockedInZone(z, g.x, g.y), `${g.id} must stand on a walkable path`);
      assert.equal(checkZonePortal(z, g.x, g.y), null, `${g.id} must not stand in a portal`);
      for (const r of ZONE_SCENES[z].npcs) {
        assert.ok(Math.hypot(g.x - r.x, g.y - r.y) > 40, `${g.id} too close to resident ${r.id}`);
      }
    }
  }
}
assert.ok(NPC_META.npc_crow_kiko && SPRITE_DEFS.npc_crow_kiko, "Kiko needs meta + sprite for the AI 1 story");

// World reacts (roadmap F2.3): Kiko only appears in AI 1 Zone 4 after that zone is cleared; nothing else is gated.
{
  const { getResolvedZoneNpcs, setClearedZones, isZoneCleared } = await import("../../games/pyquest/web/world_map.js");
  const hasKiko = () => getResolvedZoneNpcs(4).some((n) => n.id === "npc_crow_kiko");
  setActiveLevel(4);
  setClearedZones([]);
  assert.ok(!hasKiko() && !isZoneCleared(4), "Kiko must stay hidden before the final exam");
  setClearedZones([1, 2, 3]);
  assert.ok(!hasKiko(), "Kiko needs Zone 4 itself cleared");
  setClearedZones([1, 2, 3, 4]);
  assert.ok(hasKiko() && isZoneCleared(4), "Kiko appears once Zone 4 is cleared");
  assert.ok(getResolvedZoneNpcs(4).some((n) => n.id === "npc_badger_guard"), "guest stays after clearing");
  for (const lvl of [1, 2, 3, 5]) {
    setActiveLevel(lvl);
    for (const z of [1, 2, 3, 4]) {
      assert.ok(!getZoneScene(z).npcs.some((n) => n.whenZoneCleared), `L${lvl} Z${z}: only AI 1 has a story unlock NPC`);
    }
  }
  setClearedZones([]);
}

// Dialogue (roadmap F1.4 + §4 guardrails): guests greet/thank, residents chat; max 3 lines, max 15 words.
const shortLines = (lines, who) => {
  assert.ok(Array.isArray(lines) && lines.length >= 1 && lines.length <= 3, `${who}: needs 1-3 lines`);
  for (const l of lines) assert.ok(l.split(/\s+/).length <= 15, `${who}: line too long: ${l}`);
};
for (const lvl of [3, 4, 5]) {
  for (const z of [1, 2, 3, 4]) {
    const theme = LEVEL_THEMES[lvl][z];
    for (const g of theme.npcs) {
      shortLines(NPC_META[g.id].greet, g.id);
      shortLines([NPC_META[g.id].thanks], `${g.id} thanks`);
    }
    for (const r of ZONE_SCENES[z].npcs) shortLines(theme.chatter && theme.chatter[r.id], `L${lvl} Z${z} ${r.id} chatter`);
  }
}

// Theme props (roadmap F1.5): off paths/buildings/portals, away from NPCs, and every portal + NPC stays reachable.
const overlap = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
for (const lvl of [1, 2, 3, 4, 5]) {
  setActiveLevel(lvl);
  for (const z of [1, 2, 3, 4]) {
    const scene = getZoneScene(z);
    const base = ZONE_SCENES[z];
    const added = scene.solidRects.slice(base.solidRects.length);
    assert.equal(added.length, (scene.props || []).length, `L${lvl} Z${z}: one footprint per prop`);
    for (const r of added) {
      for (const pr of base.pathRects) assert.ok(!overlap(r, pr), `L${lvl} Z${z}: prop blocks a path`);
      for (const sr of base.solidRects) assert.ok(!overlap(r, sr), `L${lvl} Z${z}: prop overlaps a building`);
      for (const p of base.portals) assert.ok(!overlap(r, p), `L${lvl} Z${z}: prop overlaps a portal`);
      for (const n of [...scene.npcs, base.spawn]) {
        assert.ok(!overlap(r, { x: n.x - 12, y: n.y - 12, w: 24, h: 24 }), `L${lvl} Z${z}: prop too close to NPC/spawn`);
      }
    }
    // Flood fill from spawn on a 2px grid (gate counted open: it is quest-gated in Level 1, not by props).
    const seen = new Set();
    const key = (x, y) => `${x},${y}`;
    const queue = [[base.spawn.x, base.spawn.y]];
    seen.add(key(base.spawn.x, base.spawn.y));
    while (queue.length) {
      const [x, y] = queue.pop();
      for (const [dx, dy] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) {
        const nx = x + dx;
        const ny = y + dy;
        if (seen.has(key(nx, ny)) || isPointBlockedInZone(z, nx, ny, { gate_open: true })) continue;
        seen.add(key(nx, ny));
        queue.push([nx, ny]);
      }
    }
    const reachableIn = (rect) => [...seen].some((k) => {
      const [x, y] = k.split(",").map(Number);
      return x >= rect.x && x <= rect.x + rect.w && y >= rect.y && y <= rect.y + rect.h;
    });
    for (const p of base.portals) assert.ok(reachableIn(p), `L${lvl} Z${z}: portal to zone ${p.toZone} unreachable`);
    for (const n of scene.npcs) assert.ok(reachableIn({ x: n.x - 30, y: n.y - 30, w: 60, h: 60 }), `L${lvl} Z${z}: ${n.id} unreachable`);
  }
}

setActiveLevel(4);
assert.equal(getZoneScene(2).name, LEVEL_THEMES[4][2].name, "setActiveLevel must drive the default level");
assert.ok(getResolvedZoneNpcs(1).some((n) => n.id === "npc_cat_scarf"), "Base residents stay in themed zones");
setActiveLevel(1);
assert.equal(getZoneScene(2), ZONE_SCENES[2]);
console.log("WORLD_THEMES_OK: level overlays validated.");

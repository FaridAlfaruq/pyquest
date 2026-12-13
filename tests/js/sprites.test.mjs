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

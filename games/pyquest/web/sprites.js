/* Crisp Hand-Crafted 3-Tone Cel-Shaded Pixel Sprite Matrices + Offscreen Canvas Cache. */

const CHAR_BASE = {
  o: "#2e222f", // warm espresso outline
  w: "#faf6f0", // warm cream highlight
  k: "#1e293b", // deep slate
  n: "#0f172a", // navy visor / shadow
  b: "#2563eb", // cobalt blue mid
  B: "#60a5fa", // sky highlight
  d: "#1e3a8a", // dark blue shadow
  y: "#facc15", // bright gold
  Y: "#fef08a", // pale gold glint
  g: "#22c55e", // emerald green
  G: "#86efac", // light green
  e: "#15803d", // dark emerald
  r: "#ef4444", // coral red
  R: "#fca5a5", // soft pink/coral highlight
  p: "#f472b6", // blush pink
  P: "#fbcfe8", // pale pink
  c: "#38bdf8", // cyan accent
  C: "#bae6fd", // ice cyan highlight
};

export const SPRITE_DEFS = {
  // =========================================================================
  // COBE (16x24) - Bear-robot protagonist with glowing antenna & VR visor
  // =========================================================================
  cobe_down: {
    palette: {
      ...CHAR_BASE,
      f: "#c97a3e", // fur mid
      F: "#e59c5c", // fur highlight
      s: "#9a5424", // fur shadow
      a: "#f3d2a2", // belly cream
      A: "#fde6c4", // belly highlight
      h: "#7c3f18", // boot brown
    },
    frames: [
      [
        ".......yy.......",
        "......oYYo......",
        ".......oo.......",
        "..ooo......ooo..",
        ".oFffo.oo.ofFso.",
        ".oFffooFFooffso.",
        "oFffffffffffffso",
        "oFffbbbbbbbbffso",
        "oFfbBBBBBBBBbfso",
        "oFfbnnnnnnnnbdso",
        "oFfbnnccnnccndso",
        ".oFfbddddddbdso.",
        "..ooossssssssoo.",
        "..oBboAAAAAAobbo",
        ".oBbbowAAAAwobdo",
        ".obdbofAAAAfoddo",
        "..ooooffAAffooo.",
        ".....offffffo...",
        ".....osssssso...",
        ".....oooooooo...",
        "....ohhho.ohhho.",
        "....ohfho.ohfho.",
        "....ooooo.ooooo.",
        "................",
      ],
      [
        ".......yy.......",
        "......oYYo......",
        ".......oo.......",
        "..ooo......ooo..",
        ".oFffo.oo.ofFso.",
        "oFfffooFFoooffso",
        "oFffffffffffffso",
        "oFffbbbbbbbbffso",
        "oFfbBBBBBBBBbfso",
        "oFfbnnnnnnnnbdso",
        "oFfbnnccnnccndso",
        ".oFfbddddddbdso.",
        "..ooossssssssoo.",
        ".oBbofAAAAAAobbo",
        ".obboowAAAAwoddo",
        "..oo.ofAAAAfo...",
        ".....offAAffo...",
        ".....offffffo...",
        ".....osssssso...",
        "....ohhhoorhh...",
        "....ohfho.oooo..",
        "....ooooo.......",
        "................",
        "................",
      ],
      [
        "................",
        ".......yy.......",
        "......oYYo......",
        "..ooo..oo..ooo..",
        ".oFffo.oo.ofFso.",
        ".oFffooFFooffso.",
        "oFffffffffffffso",
        "oFffbbbbbbbbffso",
        "oFfbBBBBBBBBbfso",
        "oFfbnnnnnnnnbdso",
        "oFfbnnccnnccndso",
        ".oFfbddddddbdso.",
        "..ooossssssssoo.",
        "..oBboAAAAAAobbo",
        ".oBbbowAAAAwobdo",
        ".obdbofAAAAfoddo",
        "..ooooffAAffooo.",
        ".....offffffo...",
        ".....osssssso...",
        ".....oooooooo...",
        "....ohhho.ohhho.",
        "....ohfho.ohfho.",
        "....ooooo.ooooo.",
        "................",
      ],
      [
        ".......yy.......",
        "......oYYo......",
        ".......oo.......",
        "..ooo......ooo..",
        ".oFffo.oo.ofFso.",
        "oFfffooFFoooffso",
        "oFffffffffffffso",
        "oFffbbbbbbbbffso",
        "oFfbBBBBBBBBbfso",
        "oFfbnnnnnnnnbdso",
        "oFfbnnccnnccndso",
        ".oFfbddddddbdso.",
        "..ooossssssssoo.",
        "..oBboAAAAAAobbo",
        ".oBbowAAAAwoobdo",
        "...oofAAAAfo.oo.",
        ".....offAAffo...",
        ".....offffffo...",
        ".....osssssso...",
        ".....oo.ohhho...",
        "....ooooohfho...",
        "........ooooo...",
        "................",
        "................",
      ],
    ],
  },

  cobe_up: {
    palette: {
      ...CHAR_BASE,
      f: "#c97a3e",
      F: "#e59c5c",
      s: "#9a5424",
      h: "#7c3f18",
    },
    frames: [
      [
        ".......yy.......",
        "......oYYo......",
        ".......oo.......",
        "..ooo......ooo..",
        ".oFffo.oo.ofFso.",
        ".oFffooFFooffso.",
        "oFffffffffffffso",
        "oFffffffffffffso",
        "oFffffffffffffso",
        "oFfffffffffffsso",
        "oFffssssssssssso",
        ".oFfsssssssssso.",
        "..oooooooooooo..",
        "..oBbobBBBBbodbo",
        ".oBbbobBBbBboddO".replace("O", "o"),
        ".obdbobbbbbboddo",
        "..oooobddddbooo.",
        ".....obddddbo...",
        ".....ooooooSo...".replace("S", "o"),
        "....ohhho.ohhho.",
        "....ohfho.ohfho.",
        "....ooooo.ooooo.",
        "................",
        "................",
      ],
      [
        ".......yy.......",
        "......oYYo......",
        ".......oo.......",
        "..ooo......ooo..",
        ".oFffo.oo.ofFso.",
        ".oFffooFFooffso.",
        "oFffffffffffffso",
        "oFffffffffffffso",
        "oFffffffffffffso",
        "oFfffffffffffsso",
        "oFffssssssssssso",
        ".oFfsssssssssso.",
        "..oooooooooooo..",
        ".oBbbobBBBBbodbo",
        ".obdbobBBbBboooo",
        "..oooobbbbbboddo",
        ".....obddddbo...",
        ".....obddddbo...",
        "....ohhhooooo...",
        "....ohfho.......",
        "....ooooo.ohhho.",
        "..........ooooo.",
        "................",
        "................",
      ],
      [
        "................",
        ".......yy.......",
        "......oYYo......",
        "..ooo..oo..ooo..",
        ".oFffo.oo.ofFso.",
        ".oFffooFFooffso.",
        "oFffffffffffffso",
        "oFffffffffffffso",
        "oFffffffffffffso",
        "oFfffffffffffsso",
        "oFffssssssssssso",
        ".oFfsssssssssso.",
        "..oooooooooooo..",
        "..oBbobBBBBbodbo",
        ".oBbbobBBbBboddo",
        ".obdbobbbbbboddo",
        "..oooobddddbooo.",
        ".....obddddbo...",
        ".....oooooooo...",
        "....ohhho.ohhho.",
        "....ohfho.ohfho.",
        "....ooooo.ooooo.",
        "................",
        "................",
      ],
      [
        ".......yy.......",
        "......oYYo......",
        ".......oo.......",
        "..ooo......ooo..",
        ".oFffo.oo.ofFso.",
        ".oFffooFFooffso.",
        "oFffffffffffffso",
        "oFffffffffffffso",
        "oFffffffffffffso",
        "oFfffffffffffsso",
        "oFffssssssssssso",
        ".oFfsssssssssso.",
        "..oooooooooooo..",
        "..oBbobBBBBbobbo",
        "..oooobBBbBboddo",
        "..oBbobbbbbbooo.",
        ".....obddddbo...",
        ".....obddddbo...",
        ".....ooooohhhho.",
        "..........ohfho.",
        "....ohhho.ooooo.",
        "....ooooo.......",
        "................",
        "................",
      ],
    ],
  },

  cobe_side: {
    palette: {
      ...CHAR_BASE,
      f: "#c97a3e",
      F: "#e59c5c",
      s: "#9a5424",
      a: "#f3d2a2",
      A: "#fde6c4",
      h: "#7c3f18",
    },
    frames: [
      [
        "......yy........",
        ".....oYYo.......",
        "......oo........",
        "...ooo..........",
        "..oFffooooo.....",
        "..oFffFfffFso...",
        "..oFffffffffso..",
        "..oFfffbbbbbbso.",
        "..oFffbBBBBBBbo.",
        "..oFffbnnnccnno.",
        "..oFffbnnnccnno.",
        "...oFfbddddddo..",
        "...oobssssssso..",
        "..oBbofffAAAAo..",
        ".oBbboBboAAAAo..",
        ".obdbobdofffso..",
        "..ooooddoffssso.",
        "......ooosssso..",
        ".....oooooooo...",
        ".....ohhhoohho..",
        ".....ohfhoohfo..",
        ".....ooooooooo..",
        "................",
        "................",
      ],
      [
        "......yy........",
        ".....oYYo.......",
        "......oo........",
        "...ooo..........",
        "..oFffooooo.....",
        "..oFffFfffFso...",
        "..oFffffffffso..",
        "..oFfffbbbbbbso.",
        "..oFffbBBBBBBbo.",
        "..oFffbnnnccnno.",
        "..oFffbnnnccnno.",
        "...oFfbddddddo..",
        "...oobssssssso..",
        "..oBbofffAAAAo..",
        ".oBbbobBoAAAAo..",
        ".obdboooooffso..",
        "..oooo....ssso..",
        ".....ohhhoohho..",
        ".....ohfho.ohfo.",
        ".....ooooo.oooo.",
        "................",
        "................",
        "................",
        "................",
      ],
      [
        "................",
        "......yy........",
        ".....oYYo.......",
        "...ooo.oo.......",
        "..oFffooooo.....",
        "..oFffFfffFso...",
        "..oFffffffffso..",
        "..oFfffbbbbbbso.",
        "..oFffbBBBBBBbo.",
        "..oFffbnnnccnno.",
        "..oFffbnnnccnno.",
        "...oFfbddddddo..",
        "...oobssssssso..",
        "..oBbofffAAAAo..",
        ".oBbboBboAAAAo..",
        ".obdbobdofffso..",
        "..ooooddoffssso.",
        "......ooosssso..",
        ".....oooooooo...",
        ".....ohhhoohho..",
        ".....ohfhoohfo..",
        ".....ooooooooo..",
        "................",
        "................",
      ],
      [
        "......yy........",
        ".....oYYo.......",
        "......oo........",
        "...ooo..........",
        "..oFffooooo.....",
        "..oFffFfffFso...",
        "..oFffffffffso..",
        "..oFfffbbbbbbso.",
        "..oFffbBBBBBBbo.",
        "..oFffbnnnccnno.",
        "..oFffbnnnccnno.",
        "...oFfbddddddo..",
        "...oobssssssso..",
        "..oBbofffAAAAo..",
        ".oBbbobboAAAAo..",
        "..ooobdbboffso..",
        ".....oooodssso..",
        "......ohhhohho..",
        ".....ohfho.ohfo.",
        ".....ooooo.oooo.",
        "................",
        "................",
        "................",
        "................",
      ],
    ],
  },

  // =========================================================================
  // 6 DISTINCT COZY NPCs (16x24)
  // =========================================================================
  npc_cat_scarf: {
    palette: {
      ...CHAR_BASE,
      m: "#f5efe6", // cream fur
      M: "#ffffff", // white highlight
      t: "#d97724", // ginger calico patch
      s: "#7c4a2d", // dark calico patch
      l: "#cbd5e1", // pale shade
    },
    frames: [
      [
        "................",
        "................",
        "..oo........oo..",
        ".oPto......oPso.",
        ".otmmoooooosmso.",
        "ottMmmmmmmmmssso",
        "ottmmmmmttmmmsso",
        "ommoommmmmmoommo",
        "omwoowmmmmwoowmo",
        "ommmmmmpommmmmmo",
        ".ommmmmmmmmmmmo.",
        "..ooorrrrrrrro..",
        "..oorRRRRRRRro..",
        "..ommrroooormo..",
        ".ommmrroMmorroo.",
        ".ommmrmmMmmooo..",
        "..ooommmmmmooo..",
        "....ommmmmmo..oo",
        "....olmmmllo.oto",
        "....ommoommoomo.",
        "....ooo..ooooo..",
        "................",
        "................",
        "................",
      ],
      [
        "................",
        "................",
        "..oo........oo..",
        ".oPto......oPso.",
        ".otmmoooooosmso.",
        "ottMmmmmmmmmssso",
        "ottmmmmmttmmmsso",
        "ommoommmmmmoommo",
        "omwoowmmmmwoowmo",
        "ommmmmmpommmmmmo",
        ".ommmmmmmmmmmmo.",
        "..ooorrrrrrrro..",
        "..oorRRRRRRRro..",
        "..ommrroooormo..",
        ".ommmrroMmorroo.",
        ".ommmrmmMmmooo..",
        "..ooommmmmmooo..",
        "....ommmmmmo.oo.",
        "....olmmmllooso.",
        "....ommoommooo..",
        "....ooo..oooo...",
        "................",
        "................",
        "................",
      ],
    ],
  },

  npc_bunny_ribbon: {
    palette: {
      ...CHAR_BASE,
      m: "#faf6f0", // snowy bunny fur
      M: "#ffffff",
      l: "#d6d1c9", // soft fur shadow
      a: "#2d4c8a", // cobalt pinafore
      A: "#4b74bd", // highlight dress
    },
    frames: [
      [
        "...oo......oo...",
        "..oPmo....omPo..",
        "..oPmo....omPo..",
        "..oPmo....omPo..",
        "..ommo....ommo..",
        "..ommmooooommo..",
        ".omMMmmmmmmmllo.",
        ".ommmmmmmmmmmlo.",
        "ommoommmmmmoommo",
        "ompoommmmmmoopmo",
        ".ommmmmppmmmmo..",
        "..ooorpPprrooo..",
        "...ooppppppo....",
        "..ommaAAAammo...",
        ".ommmaAAAAammo..",
        ".ollmaAAAAammo..",
        "..oooaawwaaaoo..",
        "....oaawwaaao...",
        "....oaaaaaaao...",
        "....ommoommoo...",
        "....ooo..ooo....",
        "................",
        "................",
        "................",
      ],
      [
        "...oo.......oo..",
        "..oPmo.....omPo.",
        "..oPmo....omPo..",
        "..oPmo....omPo..",
        "..ommo....ommo..",
        "..ommmooooommo..",
        ".omMMmmmmmmmllo.",
        ".ommmmmmmmmmmlo.",
        "ommoommmmmmoommo",
        "ompoommmmmmoopmo",
        ".ommmmmppmmmmo..",
        "..ooorpPprrooo..",
        "...ooppppppo....",
        "..ommaAAAammo...",
        ".ommmaAAAAammo..",
        ".ollmaAAAAammo..",
        "..oooaawwaaaoo..",
        "....oaawwaaao...",
        "....oaaaaaaao...",
        "....ommoommoo...",
        "....ooo..ooo....",
        "................",
        "................",
        "................",
      ],
    ],
  },

  npc_panda_chef: {
    palette: {
      ...CHAR_BASE,
      m: "#faf6f0", // white fur
      M: "#ffffff", // toque highlight
      l: "#cbd5e1", // hat pleat shade
      s: "#231f28", // charcoal panda patch
      a: "#dc2626", // chef neckerchief
    },
    frames: [
      [
        "....oooooooo....",
        "...oMMMMMMMMo...",
        "..oMMlMMMMlMMo..",
        "..ommmmmmmmmmo..",
        "..oossoooossoo..",
        ".ossooooooooosso",
        ".ossooMMMMMoosso",
        "..ommoommmmoommo",
        ".omsssommmossmmo",
        ".omswoommmowsmmo",
        "..ommmmooommmmo.",
        "...oooorrrrooo..",
        "..osssaMMMMasso.",
        ".osssmaMMMMamsoo",
        ".osssoaaaaaaosoo",
        "..oooowwwwwwooo.",
        "....oowwwwwwoo..",
        "....osssossso...",
        "....osso.osso...",
        "....oooo.oooo...",
        "................",
        "................",
        "................",
        "................",
      ],
      [
        "................",
        "....oooooooo....",
        "...oMMMMMMMMo...",
        "..oMMlMMMMlMMo..",
        "..ommmmmmmmmmo..",
        "..oossoooossoo..",
        ".ossooooooooosso",
        ".ossooMMMMMoosso",
        "..ommoommmmoommo",
        ".omsssommmossmmo",
        ".omswoommmowsmmo",
        "..ommmmooommmmo.",
        "...oooorrrrooo..",
        "..osssaMMMMasso.",
        ".osssmaMMMMamsoo",
        ".osssoaaaaaaosoo",
        "..oooowwwwwwooo.",
        "....oowwwwwwoo..",
        "....osssossso...",
        "....osso.osso...",
        "....oooo.oooo...",
        "................",
        "................",
        "................",
      ],
    ],
  },

  npc_raccoon_clerk: {
    palette: {
      ...CHAR_BASE,
      m: "#b8b0a4", // warm grey fur
      M: "#dbd5cc", // fur highlight
      s: "#574e47", // dark bandit mask & ring
      v: "#16a34a", // green visor & apron
      V: "#4ade80", // visor rim
    },
    frames: [
      [
        "................",
        "..oo........oo..",
        ".osmo......omso.",
        ".osmmmooooommso.",
        "ommMMmmmmmmMMmmo",
        "omvvvvvvvvvvvvmo",
        "omvVVVVVVVVVVvmo",
        "omsssoommmmoossm",
        "omsswoommmmoowsm",
        ".ommmmmssmmmmmo.",
        "..ooovvvvvvvoo..",
        "..ommvVVVVVvmmo.",
        ".ommmvvyvvvvmmo.",
        ".ommmvvvvvvvmmo.",
        "..ooovvvvvvvoo..",
        "....ommmmmmmo...",
        "....osmmmmmsoooo",
        "....ommoommoosmo",
        "....ooo..oooosoo",
        ".............oo.",
        "................",
        "................",
        "................",
        "................",
      ],
      [
        "................",
        "..oo........oo..",
        ".osmo......omso.",
        ".osmmmooooommso.",
        "ommMMmmmmmmMMmmo",
        "omvvvvvvvvvvvvmo",
        "omvVVVVVVVVVVvmo",
        "omsssoommmmoossm",
        "omsswoommmmoowsm",
        ".ommmmmssmmmmmo.",
        "..ooovvvvvvvoo..",
        "..ommvVVVVVvmmo.",
        ".ommmvvyvvvvmmo.",
        ".ommmvvvvvvvmmo.",
        "..ooovvvvvvvoo..",
        "....ommmmmmmooo.",
        "....osmmmmmmosmo",
        "....ommoommoosoo",
        "....ooo..ooooooo",
        "................",
        "................",
        "................",
        "................",
        "................",
      ],
    ],
  },

  npc_fox_cap: {
    palette: {
      ...CHAR_BASE,
      f: "#e06b2b", // bright fox orange
      F: "#f59e56", // highlight
      s: "#9a3b14", // shadow russet
      m: "#faf6f0", // white muzzle & tail tip
    },
    frames: [
      [
        ".....ooooooo....",
        "....oBBBBBBBo...",
        "..ooobbbbbbbb...",
        ".osfoobbbbbddd..",
        ".ofFFooooooooo..",
        "offFffffffffffso",
        "offooffffffoofso",
        "offffffmmfffffso",
        ".ommmmmoommmmmo.",
        "..oooommmmoooo..",
        "..offbbbbbbffo..",
        ".offfbBBBBbbffo.",
        ".ofsfbbyybbbfso.",
        "..ooobbbbbbbsoo.",
        "....obbbbbboooo.",
        "....odboobdoofmo",
        "....ooo..oooofso",
        "............omo.",
        ".............oo.",
        "................",
        "................",
        "................",
        "................",
        "................",
      ],
      [
        ".....ooooooo....",
        "....oBBBBBBBo...",
        "..ooobbbbbbbb...",
        ".osfoobbbbbddd..",
        ".ofFFooooooooo..",
        "offFffffffffffso",
        "offooffffffoofso",
        "offffffmmfffffso",
        ".ommmmmoommmmmo.",
        "..oooommmmoooo..",
        "..offbbbbbbffo..",
        ".offfbBBBBbbffo.",
        ".ofsfbbyybbbfso.",
        "..ooobbbbbbbsoo.",
        "....obbbbbbo.oo.",
        "....odboobdoofmo",
        "....ooo..oooofso",
        ".............oo.",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
      ],
    ],
  },

  npc_owl_ranger: {
    palette: {
      ...CHAR_BASE,
      f: "#8b5e3c", // owl plumage brown
      F: "#b3825c", // crown highlight
      s: "#5c3b24", // dark plumage
      d: "#f5e9d4", // facial disc
      a: "#2f6b4f", // ranger vest
    },
    frames: [
      [
        "................",
        "..oo........oo..",
        ".oFfo......ofso.",
        ".oFFfoooooofFFo.",
        "oFffffffffffffso",
        "oFfddddddddddfsO".replace("O", "o"),
        "oFdoCCoodoCCodso",
        "oFdoCCoooyCCodso",
        "oFfddddyyddddfso",
        ".oFddddddddddso.",
        "..ooogggggggoo..",
        "..oaaGGGGGGaago.",
        ".ofaaGffffGaafoo",
        ".osaaaffffaaafo.",
        "..ooaaaaaaaaao..",
        "....oaaoooaao...",
        "....oyyo.oyyo...",
        "....ooo...ooo...",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
      ],
      [
        "................",
        "..oo........oo..",
        ".oFfo......ofso.",
        ".oFFfoooooofFFo.",
        "oFffffffffffffso",
        "oFfddddddddddfsO".replace("O", "o"),
        "oFdoCCoodoCCodso",
        "oFdoCCoooyCCodso",
        "oFfddddyyddddfso",
        ".oFddddddddddso.",
        "..ooogggggggoo..",
        "..oaaGGGGGGaago.",
        ".ofaaGffffGaafoo",
        "ofsaaaffffaaafoo",
        ".oooaaaaaaaaaoo.",
        "....oaaoooaao...",
        "....oyyo.oyyo...",
        "....ooo...ooo...",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
      ],
    ],
  },

  // =========================================================================
  // COZY ANIMALS & INSECTS
  // =========================================================================
  chicken: {
    palette: {
      ...CHAR_BASE,
      m: "#faf6f0",
      M: "#ffffff",
      l: "#cbd5e1",
    },
    frames: [
      [
        ".....oo.....",
        "....orrro...",
        "...oMMmmo...",
        "...omkomyy..",
        "...ommmmo...",
        ".oommmMmoo..",
        "oMmmmmmmmlo.",
        "ommlllllllo.",
        ".ooooooooo..",
        "....oy.oy...",
        "....oo.oo...",
        "............",
      ],
      [
        ".....oo.....",
        "....orrro...",
        "...oMMmmo...",
        "...omkomyy..",
        "...ommmmo...",
        ".oommmMmoo..",
        "oMmmmmmmmlo.",
        "ommlllllllo.",
        ".ooooooooo..",
        "...oy...oy..",
        "...oo...oo..",
        "............",
      ],
      [
        "............",
        "............",
        "....oo......",
        "...orrro....",
        "..oMMmmmo...",
        ".oomkommo...",
        "oMmmmmmmlo..",
        "ommlllllo...",
        ".ooooooo.yy.",
        "....oy.oy...",
        "....oo.oo...",
        "............",
      ],
    ],
  },

  cow: {
    palette: {
      ...CHAR_BASE,
      m: "#faf6f0",
      l: "#cbd5e1",
      s: "#334155",
      n: "#fbcfe8",
      h: "#d6b286",
    },
    frames: [
      [
        "..o......o........",
        ".ohoooooooh.......",
        ".ommmssmmmmooooooo",
        "omkommkmmmommmmssO".replace("O", "o"),
        "ommmmmmmmmomssmmmo",
        "onnnnnnnnnmmssmmmo",
        ".oooooooooommmmmmo",
        "...ommmssmmmmllllo",
        "...ommmssmmmmllllo",
        "...ooooooooooooooo",
        "...ommo.ommo.ommo.",
        "...osso.osso.osso.",
        "...oooo.oooo.oooo.",
        "..................",
      ],
      [
        ".o........o.......",
        ".ohoooooooh.......",
        ".ommmssmmmmooooooo",
        "omkommkmmmommmmssO".replace("O", "o"),
        "ommmmmmmmmomssmmmo",
        "onnnnnnnnnmmssmmmo",
        ".oooooooooommmmmmo",
        "...ommmssmmmmllllo",
        "...ommmssmmmmllllo",
        "...ooooooooooooooo",
        "...ommo.ommo.ommo.",
        "...osso.osso.osso.",
        "...oooo.oooo.oooo.",
        "..................",
      ],
    ],
  },

  sheep: {
    palette: {
      ...CHAR_BASE,
      m: "#faf6f0",
      M: "#ffffff",
      l: "#d6d1c9",
      f: "#475569",
      p: "#fbcfe8",
    },
    frames: [
      [
        "...oooo.oooo....",
        "..oMMMMoMMMMo...",
        ".oMMMMMMMMMMMo..",
        "offfoMMMMMMMmlo.",
        "ofkfoMMMMMMMmlo.",
        "offfpoMMMMmmmlo.",
        ".oooommmmmlllo..",
        "..ooooomlllloo..",
        "....offo..offo..",
        "....oooo..oooo..",
        "................",
        "................",
        "................",
      ],
      [
        "....oooo.oooo...",
        "...oMMMMoMMMMo..",
        "..oMMMMMMMMMMMo.",
        ".offfoMMMMMMmlo.",
        ".ofkfoMMMMMMmlo.",
        ".offfpoMMMmmmlo.",
        "..oooommmmlllo..",
        "..ooooomlllloo..",
        "....offo..offo..",
        "....oooo..oooo..",
        "................",
        "................",
        "................",
      ],
    ],
  },

  sleep_cat: {
    palette: {
      ...CHAR_BASE,
      f: "#e07a38",
      F: "#f59e56",
      s: "#9a4a24",
      a: "#faf6f0",
    },
    frames: [
      [
        "..............",
        "...oo..oo.....",
        "..oFfoofso....",
        "..offfffffoo..",
        ".ofkffkffFFfo.",
        ".offppffFFfffo",
        "..ooaaaaafffso",
        "...ossssssssoo",
        "....oooooooo..",
        "..............",
      ],
      [
        "..............",
        "..............",
        "...oo..oo.....",
        "..oFfoofso....",
        "..offfffffoo..",
        ".ofkffkffFFfo.",
        ".offppffFFfffo",
        "..ooaaaaafffso",
        "...ossssssssoo",
        "....oooooooo..",
      ],
    ],
  },

  duck_swim: {
    palette: {
      ...CHAR_BASE,
      m: "#faf6f0",
      M: "#ffffff",
      l: "#cbd5e1",
      q: "#f97316",
      a: "#78c7ff",
    },
    frames: [
      [
        "......ooo...",
        ".....oMMMo..",
        "....oMkMmo..",
        "....ommmoqq.",
        ".oooooommo..",
        "oMMmmmmmmlo.",
        "ommlllllllo.",
        "aaaaaaaaaaaa",
        ".aa.aaaa.aa.",
        "............",
      ],
      [
        "............",
        "......ooo...",
        ".....oMMMo..",
        "....oMkMmo..",
        "....ommmoqq.",
        ".oooooommo..",
        "oMMmmmmmmlo.",
        "aaaaaaaaaaaa",
        ".aa..aa..aa.",
        "............",
      ],
    ],
  },

  duck_walk: {
    palette: {
      ...CHAR_BASE,
      m: "#faf6f0",
      M: "#ffffff",
      l: "#cbd5e1",
      q: "#f97316",
    },
    frames: [
      [
        "......ooo...",
        ".....oMMMo..",
        "....oMkMmo..",
        "....ommmoqq.",
        ".oooooommo..",
        "oMMmmmmmmlo.",
        "ommlllllllo.",
        ".ooooooooo..",
        "....oq.oq...",
        "....qq.qq...",
        "............",
        "............",
      ],
      [
        "......ooo...",
        ".....oMMMo..",
        "....oMkMmo..",
        "....ommmoqq.",
        ".oooooommo..",
        "oMMmmmmmmlo.",
        "ommlllllllo.",
        ".ooooooooo..",
        "...oq...oq..",
        "...qq...qq..",
        "............",
        "............",
      ],
    ],
  },

  butterfly: {
    palette: {
      ...CHAR_BASE,
      t: "#facc15",
      T: "#fef08a",
    },
    frames: [
      [
        ".oo...oo.",
        "oTTo.oTTo",
        "oTtoootTo",
        ".ootktoo.",
        "otTo.otTo",
        ".oo...oo.",
        ".........",
      ],
      [
        "...ooo...",
        "..oTTo...",
        "..otkto..",
        "...oko...",
        "..otTo...",
        "...oo....",
        ".........",
      ],
    ],
  },

  dragonfly: {
    palette: {
      ...CHAR_BASE,
      w: "#e0f2fe",
      t: "#38bdf8",
      e: "#22c55e",
    },
    frames: [
      [
        ".ooo...ooo.",
        "owwwo.owwwo",
        "..oookooo..",
        "owwwo.owwwo",
        ".ooo.e.ooo.",
        ".....e.....",
        ".....t.....",
      ],
      [
        "....ooo....",
        "..owwwo....",
        "...ookoo...",
        "....oeo....",
        ".....e.....",
        ".....t.....",
        "...........",
      ],
    ],
  },
};

export function validateSprites() {
  const errors = [];
  for (const [id, def] of Object.entries(SPRITE_DEFS)) {
    if (!def || !def.palette || !Array.isArray(def.frames) || def.frames.length === 0) {
      errors.push(`${id}: missing palette or frames`);
      continue;
    }
    const baseH = def.frames[0].length;
    const baseW = baseH ? def.frames[0][0].length : 0;
    if (baseW === 0 || baseH === 0) {
      errors.push(`${id}: empty frame dimensions`);
      continue;
    }
    def.frames.forEach((frame, fIdx) => {
      if (frame.length !== baseH) {
        errors.push(`${id}[${fIdx}]: height ${frame.length} != ${baseH}`);
      }
      frame.forEach((row, rIdx) => {
        if (row.length !== baseW) {
          errors.push(`${id}[${fIdx}] row ${rIdx}: width ${row.length} != ${baseW}`);
        }
        for (const ch of row) {
          if (ch !== "." && !Object.prototype.hasOwnProperty.call(def.palette, ch)) {
            errors.push(`${id}[${fIdx}] row ${rIdx}: unknown palette key '${ch}'`);
          }
        }
      });
    });
  }
  return errors;
}

const OFFSCREEN_CACHE = new Map();

function getCachedFrame(id, frameIdx, paletteOverrides = null) {
  const def = SPRITE_DEFS[id];
  if (!def || typeof document === "undefined") return null;
  const idx = ((frameIdx % def.frames.length) + def.frames.length) % def.frames.length;
  const overrideKey = paletteOverrides ? JSON.stringify(paletteOverrides) : "";
  const cacheKey = `${id}:${idx}:${overrideKey}`;
  if (OFFSCREEN_CACHE.has(cacheKey)) return OFFSCREEN_CACHE.get(cacheKey);

  const frame = def.frames[idx];
  const h = frame.length;
  const w = frame[0].length;
  const pal = paletteOverrides ? { ...def.palette, ...paletteOverrides } : def.palette;

  const off = document.createElement("canvas");
  off.width = w;
  off.height = h;
  const octx = off.getContext("2d");
  octx.imageSmoothingEnabled = false;

  for (let y = 0; y < h; y += 1) {
    const row = frame[y];
    for (let x = 0; x < w; x += 1) {
      const ch = row[x];
      if (ch === ".") continue;
      const col = pal[ch];
      if (!col) continue;
      octx.fillStyle = col;
      octx.fillRect(x, y, 1, 1);
    }
  }

  OFFSCREEN_CACHE.set(cacheKey, off);
  return off;
}

export function drawSprite(ctx, id, frameIdx, anchorX, anchorY, opts = {}) {
  const { flipX = false, scale = 1, paletteOverrides = null } = opts;
  const off = getCachedFrame(id, frameIdx, paletteOverrides);
  if (!off) return false;
  const dw = Math.round(off.width * scale);
  const dh = Math.round(off.height * scale);
  const dx = Math.round(anchorX - dw / 2);
  const dy = Math.round(anchorY - dh);

  ctx.save();
  if (flipX) {
    ctx.translate(dx + dw, dy);
    ctx.scale(-1, 1);
    ctx.drawImage(off, 0, 0, dw, dh);
  } else {
    ctx.drawImage(off, dx, dy, dw, dh);
  }
  ctx.restore();
  return true;
}

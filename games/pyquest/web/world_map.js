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
  // Guest NPCs per level theme (roadmap §3). Sprites live in sprites.js under the same id.
  // greet/thanks are fallback dialogue when a quest has no dialogue_intro/dialogue_done (roadmap F1.4).
  npc_beaver_builder: {
    id: "npc_beaver_builder", name: "Beaver Builder", role: "Maker Fair", badge: "BEV",
    greet: ["Hi Cobe! The Maker Fair needs robot pets.", "A class is a blueprint, like a cookie cutter. Let's build!"],
    thanks: "Great build! Your blueprint works like a charm.",
  },
  npc_hamster_coder: {
    id: "npc_hamster_coder", name: "Hamster Chef-Coder", role: "Snack Stalls", badge: "HAM",
    greet: ["Welcome to the snack stalls!", "Python's math and random help us share snacks fairly."],
    thanks: "Yum! Every snack box is perfect now.",
  },
  npc_parrot_designer: {
    id: "npc_parrot_designer", name: "Parrot Designer", role: "Robot Pet Lab", badge: "PAR",
    greet: ["Squawk! Every robot pet needs buttons and screens.", "Let's design them with objects!"],
    thanks: "Beautiful design! The screen looks great.",
  },
  npc_turtle_judge: {
    id: "npc_turtle_judge", name: "Turtle Judge", role: "Game Arena", badge: "TUR",
    greet: ["I'm the fair judge. Slow and steady wins!", "Show me everything you learned."],
    thanks: "Well done! You passed this round.",
  },
  npc_meerkat_detective: {
    id: "npc_meerkat_detective", name: "Meerkat Detective", role: "Detective Club", badge: "MKT",
    greet: ["Psst, Cobe! Bread keeps vanishing from the bakery.", "Let's teach a computer to spot clues!"],
    thanks: "Nice detective work! One more clue found.",
  },
  npc_robo_hedgehog: {
    id: "npc_robo_hedgehog", name: "Bit the Robo-Hedgehog", role: "Snack Mystery", badge: "BIT",
    greet: ["Beep! I store camera pictures as grids of numbers.", "NumPy grids are my favorite snack!"],
    thanks: "Beep boop! The picture is clear now.",
  },
  npc_bat_nightvision: {
    id: "npc_bat_nightvision", name: "Bat Night-Vision", role: "Night Vision Lab", badge: "BAT",
    greet: ["I see best at night. Edges help me spot shapes.", "Let's find faces in the dark!"],
    thanks: "Wow, my night vision got sharper!",
  },
  npc_badger_guard: {
    id: "npc_badger_guard", name: "Badger Guard", role: "Camera Watch", badge: "BDG",
    greet: ["I guard the park camera all night.", "Help me detect who sneaks in!"],
    thanks: "Good job! The camera caught it.",
  },
  npc_firefly_tracker: {
    id: "npc_firefly_tracker", name: "Firefly Tracker", role: "Lantern Gate", badge: "FLY",
    greet: ["Welcome to the Lantern Festival!", "I track moving lights. Let's follow them with code!"],
    thanks: "Bright work! Every light has its own ID.",
  },
  npc_gecko_painter: {
    id: "npc_gecko_painter", name: "Gecko Painter", role: "Paint Market", badge: "GEK",
    greet: ["Let's paint in the air with our hands!", "The camera finds each finger for us."],
    thanks: "Wow, what a colorful painting!",
  },
  npc_chameleon_maskmaker: {
    id: "npc_chameleon_maskmaker", name: "Chameleon Mask-Maker", role: "AR Mask Workshop", badge: "CHM",
    greet: ["I make funny face masks for the festival.", "Faces have dots, like a connect-the-dots map."],
    thanks: "Ha! The mask fits perfectly.",
  },
  npc_dragon_ember: {
    id: "npc_dragon_ember", name: "Ember the Dragon Kid", role: "Dragon Stage", badge: "EMB",
    greet: ["Rawr! I want to breathe fire on stage.", "Open your mouth, and the filter does the rest!"],
    thanks: "Rawr! Best fire show ever!",
  },
  npc_crow_kiko: {
    id: "npc_crow_kiko", name: "Kiko the Crow", role: "Snack Collector", badge: "KIK",
    greet: ["Caw! Okay, okay, I took the bread.", "It was for my baby birds. Sorry!"],
    thanks: "Caw! Friends share snacks now.",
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

/*
 * Per-level overlays on top of ZONE_SCENES (see docs/pyquest_interactive_roadmap.md §3).
 * Arrays (npcs, solidRects, ...) are appended to the base zone; other keys replace it.
 * Levels without an entry (1, 2) use the base village unchanged.
 */
// Guest spots sit on each zone's main path, away from residents (checked in tests/js/sprites.test.mjs).
const GUEST_SPOT = { 1: { x: 276, y: 176 }, 2: { x: 292, y: 176 }, 3: { x: 300, y: 176 }, 4: { x: 300, y: 176 } };
const guest = (zone, id) => [{ id, ...GUEST_SPOT[zone] }];

// Theme prop slots on open grass (roadmap F1.5): one big booth + two small poles per zone.
// (x, y) is the bottom-center anchor; each prop also adds a solid footprint so Cobe walks around it.
const PROP_SLOTS = {
  1: { big: { x: 370, y: 236 }, small: [{ x: 300, y: 156 }, { x: 150, y: 160 }] },
  2: { big: { x: 215, y: 258 }, small: [{ x: 310, y: 150 }, { x: 450, y: 204 }] },
  3: { big: { x: 100, y: 236 }, small: [{ x: 310, y: 150 }, { x: 390, y: 205 }] },
  4: { big: { x: 400, y: 170 }, small: [{ x: 196, y: 140 }, { x: 300, y: 205 }] },
};
const SMALL_COLORS = ["#facc15", "#38bdf8"];

function themeProps(zone, bigType, smallType) {
  const slot = PROP_SLOTS[zone];
  const props = [
    { type: bigType, size: "big", ...slot.big },
    ...slot.small.map((pt, i) => ({ type: smallType, size: "small", color: SMALL_COLORS[i], ...pt })),
  ];
  const solidRects = props.map((pr) =>
    pr.size === "big" ? { x: pr.x - 15, y: pr.y - 12, w: 30, h: 12 } : { x: pr.x - 2, y: pr.y - 5, w: 6, h: 5 },
  );
  return { props, solidRects };
}

// chatter: small talk for residents who own no quests in that level (roadmap F1.4).
export const LEVEL_THEMES = {
  3: {
    1: {
      name: "Zone 1: Maker Fair Entrance", npcs: guest(1, "npc_beaver_builder"), ...themeProps(1, "maker_stall", "flag_pole"),
      chatter: { npc_cat_scarf: ["Beaver Builder is making robot pets. Go say hi!"] },
    },
    2: {
      name: "Zone 2: Snack & Craft Stalls", npcs: guest(2, "npc_hamster_coder"), ...themeProps(2, "maker_stall", "flag_pole"),
      chatter: {
        npc_bunny_ribbon: ["The craft stalls smell like cookies today!"],
        npc_panda_chef: ["I'm baking treats for the fair.", "Hamster runs the snack math."],
        npc_raccoon_clerk: ["The Co-op sells fair tickets. Count your coins carefully!"],
      },
    },
    3: {
      name: "Zone 3: Robot Pet Lab", npcs: guest(3, "npc_parrot_designer"), ...themeProps(3, "maker_stall", "flag_pole"),
      chatter: { npc_fox_cap: ["Parrot borrowed my workshop to build robot screens."] },
    },
    4: {
      name: "Zone 4: Game Arena Park", npcs: guest(4, "npc_turtle_judge"), ...themeProps(4, "maker_stall", "flag_pole"),
      chatter: { npc_owl_ranger: ["The game arena is ready. Turtle Judge is waiting!"] },
    },
  },
  4: {
    1: {
      name: "Zone 1: Detective Club HQ", npcs: guest(1, "npc_meerkat_detective"), ...themeProps(1, "clue_board", "cctv_pole"),
      chatter: { npc_cat_scarf: ["Meerkat Detective is on the bread case. Please help out!"] },
    },
    2: {
      name: "Zone 2: Bakery Snack Mystery", npcs: guest(2, "npc_robo_hedgehog"), ...themeProps(2, "clue_board", "cctv_pole"),
      chatter: {
        npc_bunny_ribbon: ["I saw crumbs near the garden this morning..."],
        npc_panda_chef: ["My bread vanished again!", "Bit is checking the camera pictures."],
        npc_raccoon_clerk: ["Hey, it wasn't me! I was asleep, I promise."],
      },
    },
    3: {
      name: "Zone 3: Night Vision Lab", npcs: guest(3, "npc_bat_nightvision"), ...themeProps(3, "clue_board", "cctv_pole"),
      chatter: { npc_fox_cap: ["Bat set up night goggles in my workshop. So cool!"] },
    },
    4: {
      name: "Zone 4: Camera Watch Park",
      // Kiko only shows up once Zone 4 (the final exam) is cleared: the end of the snack mystery (roadmap F2.3).
      npcs: [...guest(4, "npc_badger_guard"), { id: "npc_crow_kiko", x: 340, y: 176, whenZoneCleared: true }],
      ...themeProps(4, "clue_board", "cctv_pole"),
      chatter: {
        npc_owl_ranger: ["Badger Guard watches the park camera.", "Something with wings flies by at night..."],
        npc_crow_kiko: ["Caw! Sorry about the bread, Cobe.", "My chicks were hungry. Now the baker shares leftovers!"],
      },
    },
  },
  5: {
    1: {
      name: "Zone 1: Lantern Festival Gate", npcs: guest(1, "npc_firefly_tracker"), ...themeProps(1, "mask_booth", "lantern_post"),
      chatter: { npc_cat_scarf: ["The lanterns look so pretty tonight. Firefly knows them all."] },
    },
    2: {
      name: "Zone 2: Paint & Hands Market", npcs: guest(2, "npc_gecko_painter"), ...themeProps(2, "mask_booth", "lantern_post"),
      chatter: {
        npc_bunny_ribbon: ["Gecko Painter let me paint a carrot in the air!"],
        npc_panda_chef: ["I'm selling festival dumplings. Try the market games too!"],
        npc_raccoon_clerk: ["Want a mask? Chameleon makes the best ones in Zone 3."],
      },
    },
    3: {
      name: "Zone 3: AR Mask Workshop", npcs: guest(3, "npc_chameleon_maskmaker"), ...themeProps(3, "mask_booth", "lantern_post"),
      chatter: { npc_fox_cap: ["Chameleon's masks use my camera. Teamwork!"] },
    },
    4: {
      name: "Zone 4: Dragon Stage Park", npcs: guest(4, "npc_dragon_ember"), ...themeProps(4, "mask_booth", "lantern_post"),
      chatter: { npc_owl_ranger: ["Ember's dragon show starts soon. Don't miss it!"] },
    },
  },
};

let activeLevel = 1;
let clearedZones = new Set(); // zones whose quests are all done in the active level (roadmap F2.3, cosmetic only)

export function setClearedZones(zones) {
  clearedZones = new Set(zones);
}

export function isZoneCleared(zone) {
  return clearedZones.has(zone);
}
const sceneCache = new Map();

export function setActiveLevel(level) {
  activeLevel = Number(level) || 1;
}

function mergeScene(base, overlay) {
  const out = { ...base };
  for (const [key, val] of Object.entries(overlay)) {
    out[key] = Array.isArray(val) && Array.isArray(base[key]) ? [...base[key], ...val] : val;
  }
  return out;
}

export function getZoneScene(zone, level = activeLevel) {
  const base = ZONE_SCENES[zone] || ZONE_SCENES[1];
  const overlay = LEVEL_THEMES[level] && LEVEL_THEMES[level][base.zone];
  if (!overlay) return base;
  const key = `${level}:${base.zone}`;
  if (!sceneCache.has(key)) sceneCache.set(key, mergeScene(base, overlay));
  return sceneCache.get(key);
}

export function getResolvedZoneNpcs(zone, _activeQuestNpcId = null) {
  const scene = getZoneScene(zone);
  return scene.npcs.filter((entry) => !entry.whenZoneCleared || clearedZones.has(zone)).map((entry) => {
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

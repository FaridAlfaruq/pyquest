/* Hand-crafted 480x270 Cozy Pixel Village: 16x24 cel-shaded sprites, tiled meadow grass, dithered paths, detailed architecture, and 3-pass depth split. */

import { VIEW_H, VIEW_W, getZoneScene, isZoneCleared } from "./world_map.js?v=23";
import { drawSprite } from "./sprites.js?v=23";

export const PAL = {
  ink: "#2e222f",
  woodInk: "#3b2820",
  leafInk: "#284534",
  grassBase: "#588a49",
  grassLight: "#6b9e56",
  grassHighlight: "#80b566",
  grassDark: "#46733c",
  grassDeep: "#33592f",
  pathBase: "#d6b286",
  pathLight: "#e6c8a0",
  pathDark: "#ba9468",
  pathEdge: "#8a6845",
  stoneBase: "#cfc6b6",
  stoneLight: "#e3dbd0",
  stoneDark: "#9e9585",
  wallBrick: "#96745d",
  wallBrickLight: "#b59177",
  wallBrickDark: "#694d3b",
  soilBase: "#7c5238",
  soilDark: "#543522",
  soilLight: "#98694a",
  mudBank: "#6e4f3a",
  waterDeep: "#2576c8",
  waterBase: "#3a95e8",
  waterLight: "#78c7ff",
  waterFoam: "#d8f3ff",
  roofRed: "#9c4338",
  roofRedLight: "#be594b",
  roofRedDark: "#732e29",
  wallCream: "#ebd4b0",
  wallShadow: "#cfb38b",
  woodMid: "#8f5b3c",
  woodLight: "#b57a54",
  woodDark: "#5c3823",
  tealDark: "#2d5e5b",
  tealMid: "#3e7d78",
  tealLight: "#569c96",
  birchWhite: "#ebe6dc",
  birchShadow: "#bfb8ab",
  birchGold: "#d9a438",
  birchGoldLight: "#f2c85b",
  birchGoldDark: "#a67621",
  picketWhite: "#f2ede2",
  picketShadow: "#c4bdb0",
  awningCoral: "#dc5a4c",
  concreteLight: "#c8d0d8",
  concreteMid: "#a6b0ba",
  concreteDark: "#79838f",
  slatePad: "#353d47",
  slateGrid: "#454f5c",
  slateRoof: "#3d4856",
  slateRoofLight: "#59687a",
  slateRoofDark: "#2a333d",
  brickWarm: "#a85544",
  brickShadow: "#7d3d30",
  hazardYellow: "#f5c542",
  lockerBlue: "#3b6ea5",
  lockerBlueDark: "#264b73",
};

export function hash2(x, y) {
  const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453123;
  return n - Math.floor(n);
}

export function px(c, x, y, w, h, col) {
  c.fillStyle = col;
  c.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
}

export function box(c, x, y, w, h, fill, stroke = PAL.ink) {
  px(c, x, y, w, h, stroke);
  if (w > 2 && h > 2) {
    px(c, x + 1, y + 1, w - 2, h - 2, fill);
  }
}

export function circle(c, cx, cy, r, col) {
  c.fillStyle = col;
  const ir = Math.ceil(r);
  for (let dy = -ir; dy <= ir; dy += 1) {
    for (let dx = -ir; dx <= ir; dx += 1) {
      if (dx * dx + dy * dy <= r * r) {
        c.fillRect(Math.round(cx + dx), Math.round(cy + dy), 1, 1);
      }
    }
  }
}

export function getWindowColor(nightAmt) {
  return nightAmt > 0.35 ? "#fef08a" : "#3a7bd5";
}

function drawFourBandPond(tctx, x0, y0, maxW, maxH) {
  const isPond = (lx, ly) => {
    if (lx < 4 || ly < 4 || lx > maxW - 4 || ly > maxH - 4) return false;
    const notch = Math.sin(lx * 0.08) * 5 + Math.cos(ly * 0.13) * 4;
    const cornerCut = Math.max(0, (lx - (maxW - 46)) * 0.72 + (ly - (maxH - 42)) * 0.85);
    return ly + notch + cornerCut * 0.4 < maxH - 6 && lx + notch * 0.75 < maxW - 8;
  };

  for (let y = 0; y < maxH + 4; y += 1) {
    for (let x = 0; x < maxW + 4; x += 1) {
      if (isPond(x, y)) {
        const shallow = !isPond(x + 3, y) || !isPond(x, y + 3) || !isPond(x - 3, y) || !isPond(x, y - 3);
        const deep = isPond(x + 7, y + 7) && isPond(x - 6, y - 6);
        px(tctx, x0 + x, y0 + y, 1, 1, shallow ? PAL.waterLight : deep ? PAL.waterDeep : PAL.waterBase);
      } else if (isPond(x - 2, y) || isPond(x + 2, y) || isPond(x, y - 2) || isPond(x, y + 2)) {
        px(tctx, x0 + x, y0 + y, 1, 1, PAL.mudBank);
      } else if (isPond(x - 4, y) || isPond(x + 4, y) || isPond(x, y - 4) || isPond(x, y + 4)) {
        px(tctx, x0 + x, y0 + y, 1, 1, PAL.grassDeep);
      }
    }
  }
}

function drawOrganicPaths(tctx, pathRects) {
  // Outer scalloped dark moss/grass transition border
  for (const s of pathRects) {
    for (let py = s.y - 3; py < s.y + s.h + 3; py += 1) {
      for (let pxX = s.x - 3; pxX < s.x + s.w + 3; pxX += 1) {
        if (pxX < 0 || pxX >= VIEW_W || py < 0 || py >= VIEW_H) continue;
        const wave = Math.round(Math.sin(pxX * 0.17 + py * 0.14) * 1.8);
        if (
          pxX >= s.x - 1 + wave &&
          pxX < s.x + s.w + 1 + wave &&
          py >= s.y - 1 + wave &&
          py < s.y + s.h + 1 + wave
        ) {
          const edgeNoise = hash2(pxX, py);
          px(tctx, pxX, py, 1, 1, edgeNoise > 0.72 ? PAL.grassDark : PAL.grassDeep);
        }
      }
    }
  }
  // Inner warm dirt path with 2-tone beveled rim and mottled soil texture
  for (const s of pathRects) {
    for (let py = s.y; py < s.y + s.h; py += 1) {
      for (let pxX = s.x; pxX < s.x + s.w; pxX += 1) {
        if (pxX < 0 || pxX >= VIEW_W || py < 0 || py >= VIEW_H) continue;
        const wave = Math.round(Math.sin(pxX * 0.17 + py * 0.14) * 1.5);
        if (
          pxX >= s.x + wave &&
          pxX < s.x + s.w + wave &&
          py >= s.y + wave &&
          py < s.y + s.h + wave
        ) {
          const isEdge =
            pxX <= s.x + wave + 1 ||
            pxX >= s.x + s.w + wave - 2 ||
            py <= s.y + wave + 1 ||
            py >= s.y + s.h + wave - 2;
          if (isEdge) {
            px(tctx, pxX, py, 1, 1, hash2(pxX, py) > 0.68 ? PAL.pathEdge : PAL.pathDark);
          } else {
            const h = hash2(pxX + 11, py + 7);
            const col = h < 0.06 ? PAL.pathLight : h > 0.94 ? PAL.pathDark : PAL.pathBase;
            px(tctx, pxX, py, 1, 1, col);
          }
        }
      }
    }
  }
}

function drawFlagstoneApron(tctx, x, y, w, h) {
  // Warm sandstone plaza with 2px raised stone curb, beveled pavers, and mossy crevices
  px(tctx, x + 1, y + h, w - 2, 2, "rgba(20, 30, 22, 0.25)");
  box(tctx, x, y, w, h, PAL.stoneBase, PAL.stoneDark);
  px(tctx, x + 1, y + 1, w - 2, 1, PAL.stoneLight);
  px(tctx, x + 1, y + h - 2, w - 2, 2, PAL.stoneDark);
  for (let py = y + 4; py < y + h - 4; py += 8) {
    px(tctx, x + 2, py, w - 4, 1, PAL.stoneDark);
    px(tctx, x + 2, py + 1, w - 4, 1, PAL.stoneLight);
    const offset = ((py - y) / 8) % 2 === 0 ? 0 : 6;
    for (let pxX = x + 6 + offset; pxX < x + w - 4; pxX += 12) {
      px(tctx, pxX, py + 1, 1, 6, PAL.stoneDark);
      px(tctx, pxX + 1, py + 1, 1, 6, PAL.stoneLight);
    }
  }
  px(tctx, x + 2, y + 2, 2, 2, PAL.grassDark);
  px(tctx, x + w - 5, y + h - 4, 2, 2, PAL.grassDark);
}

function drawRecessedPlot(tctx, x, y, w, h) {
  // Rounded sunken soil plot with timber trim & tilled rows
  px(tctx, x + 2, y, w - 4, h, PAL.woodInk);
  px(tctx, x, y + 2, w, h - 4, PAL.woodInk);
  px(tctx, x + 2, y + 2, w - 4, h - 4, PAL.soilBase);
  px(tctx, x + 3, y + 2, w - 6, 2, PAL.soilDark);
  px(tctx, x + 2, y + 3, 2, h - 6, PAL.soilDark);
  for (let rowY = y + 6; rowY < y + h - 4; rowY += 7) {
    px(tctx, x + 5, rowY, w - 10, 1, PAL.soilDark);
    px(tctx, x + 5, rowY + 1, w - 10, 1, PAL.soilLight);
  }
}

export function buildZoneTerrain(zone, tctx) {
  const scene = getZoneScene(zone);
  // 1. Handcrafted 16x16 meadow tile variants (tufts, clovers, and tiny wildflowers)
  px(tctx, 0, 0, VIEW_W, VIEW_H, PAL.grassBase);
  for (let ty = 0; ty < VIEW_H; ty += 16) {
    for (let tx = 0; tx < VIEW_W; tx += 16) {
      const th = hash2(tx * 0.5 + zone * 13, ty * 0.5 + zone * 29);
      // Subtle sun/shade tile patch variation
      if (th < 0.25) {
        px(tctx, tx + 2, ty + 3, 6, 3, PAL.grassLight);
        px(tctx, tx + 10, ty + 10, 4, 3, PAL.grassLight);
      } else if (th < 0.58) {
        // 3-blade grass tuft
        px(tctx, tx + 5, ty + 9, 5, 2, PAL.grassDark);
        px(tctx, tx + 5, ty + 7, 1, 2, PAL.grassLight);
        px(tctx, tx + 7, ty + 6, 1, 3, PAL.grassHighlight);
        px(tctx, tx + 9, ty + 7, 1, 2, PAL.grassLight);
      } else if (th < 0.82) {
        // 3-leaf clover patch
        px(tctx, tx + 10, ty + 5, 2, 2, PAL.grassLight);
        px(tctx, tx + 12, ty + 6, 2, 2, PAL.grassDark);
        px(tctx, tx + 11, ty + 4, 2, 1, PAL.grassHighlight);
      } else {
        // Meadow wildflower + grass blade
        px(tctx, tx + 4, ty + 11, 2, 2, PAL.grassDark);
        px(tctx, tx + 4, ty + 9, 1, 2, PAL.grassLight);
        const petal = th > 0.92 ? "#fef08a" : th > 0.87 ? "#f9a8d4" : "#faf6f0";
        px(tctx, tx + 4, ty + 7, 2, 2, petal);
        px(tctx, tx + 4, ty + 8, 1, 1, "#f59e0b");
      }
    }
  }

  // 2. Ponds (4-band shoreline)
  if (zone === 1) {
    drawFourBandPond(tctx, 0, 0, 128, 84);
  } else if (zone === 4) {
    drawFourBandPond(tctx, 14, 12, 144, 78);
  }

  // 3. Organic scalloped dirt paths
  drawOrganicPaths(tctx, scene.pathRects);

  // Sparse natural pebbles on roads
  for (let i = 0; i < 14; i += 1) {
    const pxX = 36 + ((i * 73 + zone * 19) % (VIEW_W - 72));
    const pyY = 40 + ((i * 53 + zone * 29) % (VIEW_H - 64));
    const onPath = scene.pathRects.some((r) => pxX >= r.x + 4 && pxX <= r.x + r.w - 8 && pyY >= r.y + 4 && pyY <= r.y + r.h - 6);
    if (onPath) {
      px(tctx, pxX, pyY, 4, 2, PAL.pathDark);
      px(tctx, pxX, pyY, 3, 1, PAL.pathLight);
    }
  }

  // 4. Flagstone courtyard aprons & recessed gardens
  if (zone === 1) {
    drawFlagstoneApron(tctx, 166, 114, 52, 28); // Schoolhouse porch plaza
    drawFlagstoneApron(tctx, 314, 108, 52, 34); // Gate threshold apron
    drawRecessedPlot(tctx, 26, 204, 74, 48); // Recessed courtyard flowerbed
  } else if (zone === 2) {
    drawRecessedPlot(tctx, 16, 82, 94, 46); // Eco-Farm upper crop plot
    drawRecessedPlot(tctx, 16, 134, 94, 48); // Eco-Farm lower carrot plot
    drawFlagstoneApron(tctx, 168, 120, 96, 22); // Bakery front porch
    drawFlagstoneApron(tctx, 366, 116, 54, 18); // Co-op porch
  } else if (zone === 3) {
    // Grounded Locker Pavilion concrete plinth & front apron
    box(tctx, 16, 66, 96, 58, PAL.concreteMid, PAL.ink);
    px(tctx, 18, 68, 92, 54, PAL.concreteLight);
    drawFlagstoneApron(tctx, 40, 120, 52, 20);
    // Robotics Maker Workshop sloped concrete bay apron
    box(tctx, 202, 120, 54, 24, PAL.concreteMid, PAL.ink);
    px(tctx, 204, 121, 50, 20, PAL.concreteLight);
    px(tctx, 204, 139, 50, 3, PAL.concreteDark);

    // Separated Concrete Robot Testing Arena & Charging Yard (x: 326..464, y: 72..152)
    px(tctx, 328, 152, 134, 4, "rgba(20, 30, 22, 0.28)");
    box(tctx, 326, 72, 138, 80, PAL.concreteMid, PAL.ink);
    px(tctx, 328, 74, 134, 76, PAL.concreteLight);
    box(tctx, 333, 79, 124, 66, PAL.slatePad, PAL.ink);
    // Concrete panel grid seams
    for (let gx = 353; gx < 455; gx += 20) px(tctx, gx, 80, 1, 64, PAL.slateGrid);
    for (let gy = 95; gy < 143; gy += 16) px(tctx, 334, gy, 122, 1, PAL.slateGrid);
    // 4 L-shaped yellow-black hazard corner markers
    for (const [cx, cy, dx, dy] of [
      [333, 79, 1, 1],
      [456, 79, -1, 1],
      [333, 144, 1, -1],
      [456, 144, -1, -1],
    ]) {
      for (let i = 0; i < 10; i += 2) {
        px(tctx, cx + dx * i, cy, 2, 2, i % 4 === 0 ? PAL.hazardYellow : PAL.ink);
        px(tctx, cx, cy + dy * i, 2, 2, i % 4 === 0 ? PAL.hazardYellow : PAL.ink);
      }
    }
    // Painted white dashed rover lane loop inside pad
    for (let rx = 354; rx <= 434; rx += 8) {
      px(tctx, rx, 98, 5, 1, "#e2e8f0");
      px(tctx, rx, 132, 5, 1, "#e2e8f0");
    }
    for (let ry = 100; ry <= 130; ry += 6) {
      px(tctx, 352, ry, 1, 4, "#e2e8f0");
      px(tctx, 438, ry, 1, 4, "#e2e8f0");
    }
    // Entry stone pad connecting Arena down to main road
    drawFlagstoneApron(tctx, 370, 150, 46, 16);
  } else if (zone === 4) {
    drawFlagstoneApron(tctx, 214, 92, 72, 62); // Finish Arch & Crystal plaza
    // Wooden bridge with pilings & water reflections
    px(tctx, 94, 104, 3, 6, PAL.waterDeep);
    px(tctx, 115, 104, 3, 6, PAL.waterDeep);
    box(tctx, 90, 90, 32, 16, PAL.woodMid, PAL.woodInk);
    for (let bx = 92; bx < 120; bx += 4) {
      px(tctx, bx, 91, 3, 14, PAL.woodLight);
    }
    px(tctx, 90, 91, 32, 2, PAL.woodDark);
    px(tctx, 90, 103, 32, 2, PAL.woodDark);
  }
}

// =========================================================================
// PASS 1: GROUND ANIMATIONS (WATER, CROPS, LANTERNS)
// =========================================================================

function drawPondAnimations(c, t, x0, y0, maxW, maxH) {
  const fishX = x0 + maxW * 0.45 + Math.sin(t * 0.7) * 20;
  const fishY = y0 + maxH * 0.56 + Math.cos(t * 0.5) * 6;
  px(c, fishX, fishY, 5, 2, PAL.waterDeep);
  px(c, fishX + (Math.cos(t * 0.7) > 0 ? -2 : 5), fishY, 2, 2, PAL.waterDeep);

  const ripples = [
    [x0 + 24, y0 + 22],
    [x0 + 78, y0 + 30],
    [x0 + 48, y0 + 52],
  ];
  ripples.forEach(([rx, ry], i) => {
    const shift = Math.round(Math.sin(t * 2 + i) * 2);
    px(c, rx + shift, ry, 6, 1, PAL.waterFoam);
  });

  const lotusY = y0 + 24 + Math.round(Math.sin(t * 2.2) * 1);
  circle(c, x0 + 26, lotusY + 2, 5, "#ec4899");
  circle(c, x0 + 26, lotusY, 4, "#f9a8d4");
  px(c, x0 + 25, lotusY - 1, 2, 2, "#fef08a");
  circle(c, x0 + 50, y0 + 40 + Math.round(Math.cos(t * 1.8) * 1), 4, PAL.grassLight);

  const reeds = [
    [x0 + 18, y0 + maxH - 16],
    [x0 + 26, y0 + maxH - 12],
    [x0 + 34, y0 + maxH - 18],
  ];
  reeds.forEach(([rx, ry], idx) => {
    const sway = Math.round(Math.sin(t * 2.5 + idx) * 1);
    px(c, rx + sway, ry - 7, 1, 9, PAL.grassDark);
    box(c, rx + sway - 1, ry - 8, 3, 4, PAL.woodMid, PAL.woodInk);
  });
}

export function drawZoneGroundAnim(zone, c, t, ws, litStones = 0) {
  if (zone === 1) {
    drawPondAnimations(c, t, 0, 0, 128, 84);
    // Courtyard flowers inside recessed flowerbed (26..100, 204..252)
    for (let col = 0; col < 5; col += 1) {
      const fx = 34 + col * 13;
      const sway = Math.round(Math.sin(t * 2.2 + col) * 1);
      px(c, fx, 218, 2, 7, PAL.grassDark);
      circle(c, fx + 1 + sway, 216, 4, col % 2 === 0 ? "#f59e0b" : "#f43f5e");
      px(c, fx + sway, 215, 2, 2, "#fef08a");
      circle(c, fx + 2, 238, 3, col % 2 === 0 ? "#e879f9" : "#ffffff");
    }
  } else if (zone === 2) {
    // Swaying wheat + radishes in upper Eco-Farm plot (16..110, 82..128)
    const wind = Math.round(Math.sin(t * 2.6) * 1.2);
    for (let row = 0; row < 2; row += 1) {
      for (let col = 0; col < 3; col += 1) {
        const wx = 26 + col * 12;
        const wy = 98 + row * 14;
        px(c, wx, wy - 4, 2, 6, "#d97706");
        box(c, wx + wind - 1, wy - 8, 4, 5, "#f6c343", PAL.woodInk);
      }
    }
    for (let row = 0; row < 2; row += 1) {
      for (let col = 0; col < 2; col += 1) {
        const vx = 72 + col * 16;
        const vy = 98 + row * 14;
        circle(c, vx, vy - 2, 4, PAL.grassLight);
        circle(c, vx, vy + 2, 2.5, row === 0 ? "#e53e3e" : "#f0fff4");
      }
    }
    // Carrots in lower Eco-Farm plot (16..110, 134..182)
    for (let row = 0; row < 2; row += 1) {
      for (let col = 0; col < 4; col += 1) {
        const cx = 28 + col * 14;
        const cy = 150 + row * 14;
        px(c, cx, cy - 3, 4, 3, PAL.grassLight);
        px(c, cx, cy, 4, 4, "#ed8936");
      }
    }
  } else if (zone === 4) {
    drawPondAnimations(c, t, 14, 12, 144, 78);
    // 5 Stepping-Stone Lanterns along promenade (y: 176)
    const stones = getZoneScene(4).steppingStones || [];
    stones.forEach((st, idx) => {
      const lit = idx < (litStones || 0);
      box(c, st.x - 7, st.y - 4, 14, 7, lit ? "#38bdf8" : PAL.stoneLight, PAL.ink);
      px(c, st.x - 5, st.y - 2, 10, 3, lit ? "#fef08a" : PAL.stoneDark);
    });
  }
}

// =========================================================================
// PASS 2: Y-SORTED WORLD ENTITIES (WALLS, DOORS, GATES, FENCES, TRUNKS)
// =========================================================================

function drawBrickWallSegment(c, x, y, w) {
  px(c, x, y + 16, w, 3, "rgba(20, 30, 22, 0.25)");
  box(c, x, y, w, 16, PAL.wallBrick, PAL.ink);
  px(c, x + 1, y + 1, w - 2, 3, PAL.stoneLight); // stone coping cap
  for (let bx = x + 6; bx < x + w - 4; bx += 10) {
    px(c, bx, y + 7, 1, 7, PAL.wallBrickDark);
  }
}

function drawFenceBox(c, x0, y0, w, h) {
  const x1 = x0 + w;
  const y1 = y0 + h;
  px(c, x0, y0 + 3, w, 2, PAL.woodLight);
  px(c, x0, y1 - 6, w, 2, PAL.woodLight);
  for (let py = y0; py <= y1 - 8; py += 14) {
    box(c, x0 - 1, py, 4, 10, PAL.woodMid, PAL.woodInk);
    box(c, x1 - 3, py, 4, 10, PAL.woodMid, PAL.woodInk);
  }
  for (let pxX = x0; pxX <= x1 - 4; pxX += 16) {
    box(c, pxX, y0 - 1, 4, 8, PAL.woodMid, PAL.woodInk);
    box(c, pxX, y1 - 9, 4, 11, PAL.woodMid, PAL.woodInk);
  }
}

function drawParkBench(c, bx, by) {
  px(c, bx + 2, by + 13, 38, 3, "rgba(20, 30, 22, 0.25)");
  box(c, bx, by, 42, 12, PAL.woodMid, PAL.woodInk);
  px(c, bx + 1, by + 1, 40, 3, PAL.woodLight);
  px(c, bx + 1, by + 6, 40, 3, PAL.woodLight);
  px(c, bx + 4, by + 12, 3, 4, PAL.woodDark);
  px(c, bx + 35, by + 12, 3, 4, PAL.woodDark);
}

export function drawPixelItem(c, rawName, x, y) {
  const key = String(rawName || "").toLowerCase().trim();
  const ix = Math.round(x);
  const iy = Math.round(y);

  if (key.includes("bread") || key.includes("roti") || key === "melon_bread") {
    box(c, ix, iy + 2, 10, 7, "#f59e0b", PAL.woodInk);
    px(c, ix + 1, iy + 3, 8, 2, "#fde68a");
    px(c, ix + 3, iy + 4, 1, 3, "#b45309");
    px(c, ix + 6, iy + 4, 1, 3, "#b45309");
    return;
  }
  if (key.includes("apple") || key.includes("apel")) {
    px(c, ix + 4, iy, 2, 2, PAL.grassLight);
    box(c, ix + 1, iy + 2, 8, 7, "#ef4444", PAL.ink);
    px(c, ix + 2, iy + 3, 2, 2, "#fca5a5");
    return;
  }
  if (key.includes("milk") || key.includes("susu")) {
    box(c, ix + 2, iy + 1, 6, 9, "#f8fafc", PAL.ink);
    px(c, ix + 3, iy + 4, 4, 3, "#f472b6");
    return;
  }
  if (key.includes("tea") || key.includes("teh") || key.includes("juice")) {
    box(c, ix + 2, iy + 2, 6, 8, key.includes("juice") ? "#fb923c" : "#d97706", PAL.woodInk);
    px(c, ix + 5, iy, 1, 3, "#38bdf8");
    return;
  }
  if (key.includes("onigiri")) {
    box(c, ix + 1, iy + 2, 8, 7, "#faf6f0", PAL.ink);
    px(c, ix + 3, iy + 6, 4, 3, "#2e222f");
    return;
  }
  if (key.includes("chips") || key.includes("keripik")) {
    box(c, ix + 1, iy + 1, 8, 9, "#ef4444", PAL.ink);
    px(c, ix + 2, iy + 4, 6, 3, "#facc15");
    return;
  }
  if (key.includes("book") || key.includes("buku")) {
    box(c, ix + 1, iy + 1, 8, 8, "#2563eb", PAL.ink);
    px(c, ix + 2, iy + 2, 2, 6, "#93c5fd");
    return;
  }
  if (key.includes("pencil") || key.includes("pensil") || key.includes("pen")) {
    box(c, ix + 3, iy + 1, 4, 8, "#facc15", PAL.ink);
    px(c, ix + 3, iy + 1, 4, 2, "#f472b6");
    return;
  }
  if (key.includes("bottle") || key.includes("botol")) {
    box(c, ix + 3, iy + 2, 4, 8, "#38bdf8", PAL.ink);
    px(c, ix + 4, iy, 2, 2, "#1d4ed8");
    return;
  }
  if (key.includes("key")) {
    box(c, ix + 1, iy + 3, 4, 4, "#facc15", PAL.woodInk);
    px(c, ix + 5, iy + 4, 4, 2, "#facc15");
    px(c, ix + 7, iy + 6, 2, 2, "#facc15");
    return;
  }
  if (key.includes("coin")) {
    box(c, ix + 2, iy + 2, 6, 6, "#facc15", PAL.woodInk);
    px(c, ix + 4, iy + 3, 2, 4, "#fef08a");
    return;
  }
  if (key.includes("orb")) {
    circle(c, ix + 5, iy + 5, 4, "#38bdf8");
    circle(c, ix + 4, iy + 4, 2, "#e0f2fe");
    return;
  }
  box(c, ix + 2, iy + 2, 6, 6, "#facc15", PAL.ink);
  px(c, ix + 4, iy + 1, 2, 8, "#fef08a");
  px(c, ix + 1, iy + 4, 8, 2, "#fef08a");
}

function drawTreeTrunk(c, x, y, type) {
  px(c, x - 12, y - 2, 24, 4, "rgba(20, 30, 22, 0.3)");
  if (type === "birch") {
    box(c, x - 3, y - 28, 6, 28, PAL.birchWhite, PAL.ink);
    px(c, x + 1, y - 27, 1, 26, PAL.birchShadow);
    px(c, x - 4, y - 3, 2, 3, PAL.birchShadow);
    px(c, x + 3, y - 3, 2, 3, PAL.birchShadow);
    for (let sy = y - 24; sy < y - 4; sy += 6) {
      px(c, x - 2, sy, 3, 1, PAL.ink);
      px(c, x, sy + 3, 2, 1, PAL.ink);
    }
  } else {
    box(c, x - 5, y - 22, 10, 22, PAL.woodMid, PAL.woodInk);
    px(c, x - 4, y - 21, 2, 20, PAL.woodLight);
    px(c, x + 2, y - 21, 2, 20, PAL.woodDark);
    px(c, x - 1, y - 16, 1, 8, PAL.woodDark);
    px(c, x - 7, y - 4, 3, 4, PAL.woodMid);
    px(c, x + 5, y - 4, 3, 4, PAL.woodDark);
  }
  // Tiny grass tufts hugging root base
  px(c, x - 6, y - 1, 2, 2, PAL.grassDark);
  px(c, x + 5, y - 1, 2, 2, PAL.grassLight);
}

function drawTreeCanopy(c, x, y, type, t, seed) {
  const sway = Math.round(Math.sin(t * 1.9 + seed) * 1.1);
  if (type === "birch") {
    const clusters = [
      [0, -40, 11],
      [-8, -32, 9],
      [8, -32, 9],
      [-5, -24, 8],
      [6, -24, 8],
    ];
    clusters.forEach(([dx, dy, r]) => circle(c, x + dx + sway, y + dy, r + 1, PAL.leafInk));
    clusters.forEach(([dx, dy, r]) => circle(c, x + dx + sway, y + dy, r, PAL.birchGoldDark));
    clusters.forEach(([dx, dy, r]) => circle(c, x + dx + sway - 1, y + dy - 1, r * 0.8, PAL.birchGold));
    clusters.forEach(([dx, dy, r]) => circle(c, x + dx + sway - 2, y + dy - 2, r * 0.45, PAL.birchGoldLight));
    px(c, x - 5 + sway, y - 44, 3, 2, "#fef08a");
    px(c, x + 3 + sway, y - 35, 2, 2, "#fef08a");
  } else {
    const clusters = [
      [0, -32, 14],
      [-11, -24, 11],
      [11, -24, 11],
      [-7, -17, 9],
      [8, -17, 9],
    ];
    clusters.forEach(([dx, dy, r]) => circle(c, x + dx + sway, y + dy, r + 1, PAL.leafInk));
    clusters.forEach(([dx, dy, r]) => circle(c, x + dx + sway, y + dy, r, PAL.grassDeep));
    clusters.forEach(([dx, dy, r]) => circle(c, x + dx + sway - 1, y + dy - 1, r * 0.85, PAL.grassBase));
    clusters.forEach(([dx, dy, r]) => circle(c, x + dx + sway - 2, y + dy - 3, r * 0.5, PAL.grassLight));
    px(c, x - 6 + sway, y - 38, 4, 2, PAL.grassHighlight);
    px(c, x + 3 + sway, y - 28, 3, 2, PAL.grassHighlight);
    px(c, x - 11 + sway, y - 27, 3, 2, PAL.grassHighlight);
  }
}

function drawFramedWindow(c, wx, wy, w, h, winCol, withFlowerBox = false) {
  box(c, wx, wy, w, h, PAL.woodDark, PAL.ink);
  px(c, wx + 2, wy + 2, w - 4, h - 4, winCol);
  px(c, wx + 2, wy + 2, w - 4, 2, "rgba(255,255,255,0.28)");
  px(c, wx + 3, wy + 4, 2, 4, "#ffffff"); // diagonal glass sheen
  px(c, wx + Math.floor(w / 2) - 1, wy + 2, 2, h - 4, PAL.woodDark);
  px(c, wx + 2, wy + Math.floor(h / 2), w - 4, 1, PAL.woodDark);
  if (withFlowerBox) {
    box(c, wx - 2, wy + h - 1, w + 4, 6, PAL.woodMid, PAL.woodInk);
    px(c, wx, wy + h - 3, w, 3, PAL.grassLight);
    px(c, wx + 3, wy + h - 3, 2, 2, "#f43f5e");
    px(c, wx + 9, wy + h - 4, 2, 2, "#facc15");
    px(c, wx + w - 5, wy + h - 3, 2, 2, "#e879f9");
  }
}

function drawPaneledDoor(c, dx, dy, w, h, doubleDoor = false) {
  box(c, dx, dy, w, h, PAL.woodDark, PAL.woodInk);
  px(c, dx + 2, dy + 2, w - 4, h - 3, PAL.woodMid);
  px(c, dx + 3, dy + 3, w - 6, h - 5, PAL.woodLight);
  if (doubleDoor) {
    const mid = dx + Math.floor(w / 2);
    px(c, mid - 1, dy + 2, 2, h - 3, PAL.woodDark);
    px(c, dx + 4, dy + 5, 4, 7, PAL.woodMid);
    px(c, mid + 2, dy + 5, 4, 7, PAL.woodMid);
    px(c, mid - 4, dy + 13, 2, 2, "#fde68a");
    px(c, mid + 2, dy + 13, 2, 2, "#fde68a");
  } else {
    px(c, dx + 4, dy + 4, w - 8, 6, PAL.woodMid);
    px(c, dx + 4, dy + 12, w - 8, 6, PAL.woodMid);
    px(c, dx + w - 5, dy + 11, 2, 2, "#fde68a");
  }
  px(c, dx - 1, dy + h, w + 2, 2, PAL.stoneLight);
}

function drawShingledRoofCourse(c, rx, ry, rw, row, midCol, lightCol, darkCol) {
  px(c, rx, ry, rw, 1, PAL.ink);
  if (rw > 4) {
    px(c, rx + 2, ry, rw - 4, 1, row % 4 === 0 ? darkCol : midCol);
    px(c, rx + 2, ry, Math.max(2, Math.floor((rw - 4) * 0.46)), 1, lightCol);
    if (row % 4 === 2 && rw > 12) {
      for (let sx = rx + 6; sx < rx + rw - 6; sx += 8) {
        px(c, sx, ry, 1, 1, darkCol);
      }
    }
  }
}

export function getZoneYEntities(zone, t, nightAmt, ws, gateOpenAnim = 0) {
  const scene = getZoneScene(zone);
  const winCol = getWindowColor(nightAmt);
  const items = [];

  for (const tree of scene.trees || []) {
    items.push({
      sortY: tree.y,
      draw: (c) => drawTreeTrunk(c, tree.x, tree.y, tree.type),
    });
  }

  if (zone === 1) {
    // Continuous stone/brick Campus Wall connecting flush to Schoolhouse & Gate
    items.push({ sortY: 110, draw: (c) => drawBrickWallSegment(c, 0, 92, 136) });
    items.push({ sortY: 110, draw: (c) => drawBrickWallSegment(c, 244, 92, 68) });
    items.push({ sortY: 110, draw: (c) => drawBrickWallSegment(c, 368, 92, 112) });

    // 2-Story Schoolhouse front facade (y: 66..114)
    items.push({
      sortY: 114,
      draw: (c) => {
        const x = 136;
        px(c, x + 2, 112, 104, 4, "rgba(20, 30, 22, 0.3)");
        box(c, x, 64, 108, 48, PAL.wallCream, PAL.ink);
        px(c, x + 2, 65, 104, 4, PAL.wallShadow); // eave drop shadow
        // Corner stone quoins & plaster highlight
        for (let qy = 69; qy < 106; qy += 6) {
          px(c, x + 1, qy, 4, 3, PAL.stoneLight);
          px(c, x + 103, qy, 4, 3, PAL.wallShadow);
        }
        box(c, x, 107, 108, 5, PAL.stoneDark, PAL.ink); // stone foundation
        drawPaneledDoor(c, x + 44, 84, 20, 25, true);
        // Porch wall lanterns
        px(c, x + 40, 86, 3, 4, nightAmt > 0.3 ? "#fef08a" : "#f59e0b");
        px(c, x + 65, 86, 3, 4, nightAmt > 0.3 ? "#fef08a" : "#f59e0b");
        drawFramedWindow(c, 148, 80, 18, 14, winCol, true);
        drawFramedWindow(c, 212, 80, 18, 14, winCol, true);
        // Notice board hugging campus wall right of Schoolhouse
        px(c, 268, 116, 3, 7, PAL.woodDark);
        px(c, 288, 116, 3, 7, PAL.woodDark);
        box(c, 264, 98, 32, 20, PAL.woodMid, PAL.woodInk);
        px(c, 266, 100, 28, 16, "#fde68a");
        px(c, 269, 103, 9, 6, "#ffffff");
        px(c, 281, 104, 9, 8, "#38bdf8");
      },
    });

    // School Gate Pillars & Animated Swinging Iron Leaves
    items.push({
      sortY: 112,
      draw: (c) => {
        const gx = 312;
        const gy = 80;
        box(c, gx, gy, 12, 32, PAL.wallBrick, PAL.ink);
        px(c, gx + 1, gy + 1, 10, 3, PAL.stoneLight);
        px(c, gx + 2, gy + 4, 4, 26, PAL.wallBrickLight);
        box(c, gx + 44, gy, 12, 32, PAL.wallBrick, PAL.ink);
        px(c, gx + 45, gy + 1, 10, 3, PAL.stoneLight);
        px(c, gx + 46, gy + 4, 4, 26, PAL.wallBrickLight);

        const openShift = Math.round(gateOpenAnim * 13);
        const leafW = Math.max(4, 18 - openShift);
        box(c, gx + 12, gy + 6, leafW, 24, "#3b4754", PAL.ink);
        px(c, gx + 14, gy + 8, Math.max(1, leafW - 4), 20, "#475569");
        box(c, gx + 44 - leafW, gy + 6, leafW, 24, "#3b4754", PAL.ink);
        px(c, gx + 46 - leafW, gy + 8, Math.max(1, leafW - 4), 20, "#475569");
        if (gateOpenAnim < 0.35) {
          px(c, gx + 26, gy + 16, 4, 4, "#facc15");
        }
      },
    });

    // Caretaker Cottage front base (y: 152..184 so Cobe walks behind roof y: 122..152!)
    items.push({
      sortY: 184,
      draw: (c) => {
        const cx = 36;
        px(c, cx + 2, 182, 56, 4, "rgba(20, 30, 22, 0.3)");
        box(c, cx, 150, 60, 32, PAL.wallCream, PAL.ink);
        px(c, cx + 2, 151, 56, 3, PAL.wallShadow);
        // Half-timbered vertical & stone base trim
        px(c, cx + 2, 154, 2, 24, PAL.woodMid);
        px(c, cx + 56, 154, 2, 24, PAL.woodMid);
        box(c, cx, 178, 60, 4, PAL.stoneDark, PAL.ink);
        drawPaneledDoor(c, cx + 10, 159, 14, 22, false);
        drawFramedWindow(c, cx + 33, 159, 15, 13, winCol, true);
        // Purple flower pot beside door
        box(c, cx - 6, 170, 9, 11, PAL.woodMid, PAL.woodInk);
        circle(c, cx - 2, 167, 4, "#e879f9");
        px(c, cx - 3, 166, 2, 2, "#fef08a");
      },
    });

    // Gate Crystal Pedestal
    items.push({
      sortY: 138,
      draw: (c) => {
        const powered = Boolean(ws.crystal_powered);
        box(c, 393, 128, 14, 9, PAL.stoneDark, PAL.ink);
        const fy = powered ? Math.round(Math.sin(t * 4) * 2) : 0;
        box(c, 396, 116 + fy, 8, 11, powered ? "#38bdf8" : "#94a3b8", PAL.ink);
        px(c, 398, 118 + fy, 3, 6, powered ? "#e0f2fe" : "#cbd5e1");
      },
    });

    // Foreground picket fence & park bench below courtyard avenue
    items.push({
      sortY: 230,
      draw: (c) => {
        const drawPicket = (px0, py0, cnt) => {
          px(c, px0, py0 + 4, cnt * 6, 2, PAL.picketShadow);
          px(c, px0, py0 + 10, cnt * 6, 2, PAL.picketShadow);
          for (let i = 0; i < cnt; i += 1) {
            box(c, px0 + i * 6, py0, 5, 14, PAL.picketWhite, PAL.ink);
          }
        };
        drawPicket(138, 214, 6);
        drawParkBench(c, 178, 214);
        drawPicket(224, 214, 6);
      },
    });
  } else if (zone === 2) {
    // Scarecrow & Watering Farmer in Eco-Farm
    items.push({
      sortY: 120,
      draw: (c) => {
        const scSway = Math.round(Math.sin(t * 1.5) * 1);
        px(c, 42, 74, 2, 14, PAL.woodDark);
        box(c, 33 + scSway, 66, 20, 4, "#dc2626", PAL.ink);
        box(c, 38 + scSway, 65, 10, 10, "#dc2626", PAL.ink);
        box(c, 39 + scSway, 59, 8, 6, "#f3d2a2", PAL.ink);
        box(c, 35 + scSway, 57, 16, 3, "#f6c343", PAL.ink);
      },
    });
    items.push({
      sortY: 146,
      draw: (c) => {
        const fx = 62;
        const fy = 142;
        const bob = Math.sin(t * 3) > 0 ? 0 : 1;
        box(c, fx - 4, fy - 8 + bob, 9, 8, "#2563eb", PAL.ink);
        box(c, fx - 5, fy - 14 + bob, 11, 6, "#f3d2a2", PAL.ink);
        box(c, fx - 7, fy - 16 + bob, 15, 3, "#f6c343", PAL.ink);
        box(c, fx - 9, fy - 6 + bob, 6, 5, "#94a3b8", PAL.ink);
        for (let d = 0; d < 3; d += 1) {
          const ph = (t * 3 + d * 0.3) % 1;
          px(c, fx - 11 - Math.round(ph * 4), fy - 4 + Math.round(ph * 8), 1, 2, PAL.waterLight);
        }
      },
    });

    // Bakery & Canteen front wall (y: 72..122, roof y: 20..74)
    items.push({
      sortY: 122,
      draw: (c) => {
        const bx = 146;
        px(c, bx + 2, 120, 138, 4, "rgba(20, 30, 22, 0.3)");
        box(c, bx, 72, 142, 48, PAL.wallCream, PAL.ink);
        px(c, bx + 2, 73, 138, 4, PAL.wallShadow);
        for (let py = 104; py < 115; py += 4) {
          px(c, bx + 2, py, 138, 1, PAL.wallShadow);
        }
        box(c, bx, 115, 142, 5, PAL.stoneDark, PAL.ink);

        drawFramedWindow(c, bx + 8, 82, 18, 14, winCol, true);

        // Dynamic Bread Display (0..3 breads)
        box(c, bx + 30, 84, 38, 28, PAL.woodMid, PAL.woodInk);
        px(c, bx + 32, 86, 34, 14, "#bae6fd");
        px(c, bx + 32, 99, 34, 3, PAL.woodLight);
        const stock = typeof ws.canteen_bread_stock === "number" ? ws.canteen_bread_stock : 3;
        for (let i = 0; i < Math.min(3, Math.max(0, stock)); i += 1) {
          drawPixelItem(c, "melon_bread", bx + 33 + i * 10, 88);
        }

        // Dynamic Serving Counter
        box(c, bx + 76, 86, 56, 26, PAL.woodMid, PAL.woodInk);
        px(c, bx + 77, 87, 54, 5, PAL.woodLight);
        if (Array.isArray(ws.counter_items)) {
          ws.counter_items.slice(0, 4).forEach((name, idx) => {
            drawPixelItem(c, name, bx + 80 + idx * 12, 78);
          });
        }
      },
    });

    // Co-op Vending & Menu Kiosk (walled timber booth, 2 detailed machines, chalkboard menu)
    items.push({
      sortY: 118,
      draw: (c) => {
        const kx = 352;
        const ky = 69;
        // Ground shadow & stone plinth base
        px(c, kx + 1, 117, 78, 4, "rgba(20, 30, 22, 0.3)");
        box(c, kx, ky, 80, 48, PAL.wallCream, PAL.ink);
        px(c, kx + 2, ky + 1, 76, 5, PAL.wallShadow);
        px(c, kx + 2, ky + 33, 76, 11, "#dfcfb4");
        px(c, kx + 2, ky + 33, 76, 1, PAL.woodMid);
        box(c, kx, 113, 80, 5, PAL.stoneDark, PAL.ink);

        // Timber corner posts framing the kiosk alcove
        box(c, kx, ky, 4, 45, PAL.woodMid, PAL.woodInk);
        box(c, kx + 76, ky, 4, 45, PAL.woodMid, PAL.woodInk);

        // Two detailed snack & cold-drink vending machines
        const machines = [
          {
            x: 358,
            y: 76,
            body: "#dc2626",
            shade: "#991b1b",
            hi: "#f87171",
            rows: [
              ["#fb7185", "#fde047", "#38bdf8"],
              ["#4ade80", "#f97316", "#e879f9"],
            ],
          },
          {
            x: 384,
            y: 76,
            body: "#2563eb",
            shade: "#1e40af",
            hi: "#60a5fa",
            rows: [
              ["#bae6fd", "#38bdf8", "#fde047"],
              ["#93c5fd", "#fca5a5", "#a7f3d0"],
            ],
          },
        ];
        for (const vm of machines) {
          box(c, vm.x, vm.y, 23, 39, vm.body, PAL.ink);
          px(c, vm.x + 1, vm.y + 1, 18, 2, vm.hi);
          px(c, vm.x + 19, vm.y + 2, 3, 35, vm.shade);
          // Illuminated glass showcase
          box(c, vm.x + 2, vm.y + 4, 15, 19, "#bae6fd", PAL.ink);
          px(c, vm.x + 3, vm.y + 5, 13, 2, "#7dd3fc");
          vm.rows.forEach((rowColors, rIdx) => {
            const ry = vm.y + 7 + rIdx * 7;
            px(c, vm.x + 3, ry + 5, 13, 1, "#475569");
            rowColors.forEach((col, cIdx) => {
              const cx = vm.x + 4 + cIdx * 4;
              px(c, cx, ry, 3, 5, col);
              px(c, cx, ry, 3, 1, "#ffffff");
            });
          });
          // Status LED, keypad, coin slot, and bottom dispenser chute
          px(c, vm.x + 19, vm.y + 7, 2, 2, "#4ade80");
          px(c, vm.x + 18, vm.y + 11, 3, 8, "#1e293b");
          px(c, vm.x + 19, vm.y + 12, 1, 3, "#e2e8f0");
          box(c, vm.x + 3, vm.y + 27, 14, 7, "#0f172a", PAL.ink);
          px(c, vm.x + 4, vm.y + 28, 12, 2, "#64748b");
        }

        // Wood-framed chalkboard menu stand
        px(c, 412, 107, 2, 7, PAL.woodDark);
        px(c, 423, 107, 2, 7, PAL.woodDark);
        box(c, 410, 80, 17, 28, PAL.woodMid, PAL.woodInk);
        px(c, 412, 82, 13, 24, "#1e293b");
        px(c, 414, 84, 9, 2, "#fbbf24");
        const menuDots = ["#f87171", "#60a5fa", "#4ade80"];
        menuDots.forEach((dotCol, idx) => {
          const my = 89 + idx * 5;
          px(c, 414, my, 2, 2, dotCol);
          px(c, 417, my, 6 - (idx % 2), 2, "#fef3c7");
        });
        px(c, 412, 105, 13, 2, PAL.woodLight);
      },
    });

    items.push({ sortY: 228, draw: (c) => drawParkBench(c, 150, 214) });
    items.push({ sortY: 228, draw: (c) => drawParkBench(c, 246, 214) });
  } else if (zone === 3) {
    // 1. Covered Smart Locker Pavilion (brick annex + timber posts + 4 cobalt lockers + keypad + noticeboard + bench)
    items.push({
      sortY: 122,
      draw: (c) => {
        const px0 = 18;
        const py0 = 68;
        // Brick annex back wall & timber corner posts
        box(c, px0, py0, 92, 52, PAL.brickWarm, PAL.ink);
        px(c, px0 + 2, py0 + 2, 88, 6, PAL.brickShadow);
        for (let bx = px0 + 10; bx < px0 + 88; bx += 14) {
          px(c, bx, py0 + 12, 1, 36, PAL.brickShadow);
        }
        box(c, px0 + 1, py0, 5, 52, PAL.woodDark, PAL.ink);
        box(c, px0 + 86, py0, 5, 52, PAL.woodDark, PAL.ink);

        // 4 cobalt-blue slatted lockers anchored on concrete plinth
        const lx = px0 + 8;
        const ly = py0 + 8;
        box(c, lx, ly, 42, 42, "#1e293b", PAL.ink);
        for (let i = 0; i < 4; i += 1) {
          const dx = lx + 2 + i * 10;
          const isOpen = Boolean(ws.locker_open) && i === 1;
          if (isOpen) {
            box(c, dx, ly + 3, 9, 36, "#0f172a", PAL.ink);
            drawPixelItem(c, "key", dx, ly + 17);
            box(c, dx + 8, ly + 3, 3, 36, "#60a5fa", PAL.ink);
          } else {
            box(c, dx, ly + 3, 9, 36, PAL.lockerBlue, PAL.ink);
            px(c, dx + 1, ly + 4, 7, 34, PAL.lockerBlue);
            px(c, dx + 2, ly + 7, 5, 1, PAL.lockerBlueDark);
            px(c, dx + 2, ly + 10, 5, 1, PAL.lockerBlueDark);
            px(c, dx + 6, ly + 20, 1, 4, "#facc15");
            px(c, dx + 4, ly + 5, 2, 1, i === 1 ? "#4ade80" : "#38bdf8");
          }
        }

        // Cork noticeboard with club flyers + small wooden waiting bench
        box(c, px0 + 54, py0 + 8, 28, 20, PAL.woodMid, PAL.woodInk);
        px(c, px0 + 56, py0 + 10, 24, 16, "#d9a45b");
        px(c, px0 + 58, py0 + 12, 8, 6, "#f8fafc");
        px(c, px0 + 69, py0 + 12, 8, 7, "#bae6fd");
        px(c, px0 + 60, py0 + 20, 12, 4, "#fde68a");

        // Pedestal PIN keypad terminal + small bench
        box(c, px0 + 55, py0 + 34, 10, 16, "#334155", PAL.ink);
        px(c, px0 + 57, py0 + 36, 6, 5, ws.locker_open ? "#4ade80" : "#38bdf8");
        box(c, px0 + 68, py0 + 40, 17, 9, PAL.woodMid, PAL.woodInk);
        px(c, px0 + 69, py0 + 41, 15, 3, PAL.woodLight);
      },
    });

    // 2. Robotics Maker Workshop front facade (y: 74..122, roof y: 18..76)
    items.push({
      sortY: 122,
      draw: (c) => {
        const bx = 166;
        px(c, bx + 2, 120, 122, 4, "rgba(20, 30, 22, 0.28)");
        box(c, bx, 74, 126, 48, PAL.brickWarm, PAL.ink);
        px(c, bx + 2, 75, 122, 4, PAL.brickShadow);
        box(c, bx, 117, 126, 5, PAL.concreteDark, PAL.ink);

        // Glowing glass workbench bay window with oscilloscope waveform
        box(c, bx + 10, 84, 28, 22, "#1e293b", PAL.ink);
        px(c, bx + 12, 86, 24, 18, "#0f172a");
        px(c, bx + 14, 88, 12, 9, "#164e63");
        px(c, bx + 15, 92, 4, 2, "#4ade80");
        px(c, bx + 19, 90, 3, 2, "#4ade80");
        px(c, bx + 22, 93, 3, 2, "#4ade80");
        box(c, bx + 8, 106, 32, 4, PAL.woodMid, PAL.woodInk);

        // Ribbed metallic rolling garage bay shutter
        box(c, bx + 46, 84, 34, 34, "#475569", PAL.ink);
        for (let ry = 0; ry < 6; ry += 1) {
          box(c, bx + 48, 86 + ry * 5, 30, 4, "#94a3b8", "#334155");
          px(c, bx + 49, 87 + ry * 5, 28, 1, "#cbd5e1");
        }
        const ledOn = Math.floor(t * 4) % 2 === 0;
        box(c, bx + 41, 88, 4, 6, "#1e293b", PAL.ink);
        px(c, bx + 42, 89, 2, 4, ledOn ? "#4ade80" : "#15803d");
        box(c, bx + 81, 88, 4, 6, "#1e293b", PAL.ink);
        px(c, bx + 82, 89, 2, 4, ledOn ? "#facc15" : "#a16207");

        // Vent louver + Red rolling tool chest + potted shrub at right wall
        box(c, bx + 92, 84, 22, 12, "#334155", PAL.ink);
        px(c, bx + 94, 87, 18, 2, "#94a3b8");
        px(c, bx + 94, 91, 18, 2, "#94a3b8");
        box(c, bx + 90, 102, 18, 16, "#c94038", PAL.ink);
        px(c, bx + 92, 105, 14, 2, "#fca5a5");
        px(c, bx + 92, 110, 14, 2, "#fca5a5");
        box(c, bx + 111, 109, 10, 9, PAL.woodMid, PAL.woodInk);
        circle(c, bx + 116, 105, 5, PAL.grassDark);
        circle(c, bx + 115, 104, 4, PAL.grassLight);
      },
    });

    // 3. Separated Concrete Robot Testing Arena & Charging Yard (x: 326..464, y: 72..152)
    items.push({
      sortY: 152,
      draw: (c) => {
        // Charging Dock Pylon at north edge of test pad
        box(c, 386, 76, 18, 15, "#1e293b", PAL.ink);
        px(c, 388, 78, 14, 9, "#0f172a");
        const barPhase = Math.floor(t * 3) % 3;
        for (let b = 0; b < 3; b += 1) {
          px(c, 390 + b * 4, 80, 3, 5, b <= barPhase ? "#4ade80" : "#334155");
        }
        px(c, 394, 91, 2, 4, "#38bdf8");

        // 3 Orange/White safety cones framing the slalom lane
        for (const [cx, cy] of [
          [343, 92],
          [445, 92],
          [343, 134],
        ]) {
          box(c, cx - 3, cy, 7, 3, "#ea580c", PAL.ink);
          px(c, cx - 2, cy - 3, 5, 3, "#f97316");
          px(c, cx - 1, cy - 5, 3, 2, "#faf6f0");
        }

        // Animated 4-wheel mini test rover smoothly gliding on the painted rectangular lane
        const phase = (t * 0.28) % 1;
        let rovX = 395;
        let rovY = 115;
        if (phase < 0.25) {
          rovX = Math.round(356 + (phase / 0.25) * 78);
          rovY = 100;
        } else if (phase < 0.5) {
          rovX = 434;
          rovY = Math.round(100 + ((phase - 0.25) / 0.25) * 32);
        } else if (phase < 0.75) {
          rovX = Math.round(434 - ((phase - 0.5) / 0.25) * 78);
          rovY = 132;
        } else {
          rovX = 356;
          rovY = Math.round(132 - ((phase - 0.75) / 0.25) * 32);
        }
        const ledOn = Math.floor(t * 4) % 2 === 0;
        px(c, rovX - 7, rovY + 1, 14, 3, "rgba(15, 23, 42, 0.45)");
        box(c, rovX - 7, rovY - 7, 14, 8, "#38bdf8", PAL.ink);
        px(c, rovX - 5, rovY - 5, 10, 3, "#0f172a");
        px(c, rovX - 6, rovY + 1, 3, 2, PAL.ink);
        px(c, rovX + 3, rovY + 1, 3, 2, PAL.ink);
        px(c, rovX, rovY - 10, 1, 3, PAL.ink);
        px(c, rovX - 1, rovY - 11, 3, 2, ledOn ? "#4ade80" : "#facc15");
      },
    });

    items.push({ sortY: 228, draw: (c) => drawParkBench(c, 214, 214) });
  } else if (zone === 4) {
    // Finish Arch Left & Right Pillars (Cobe walks freely between x 228..272!)
    items.push({
      sortY: 104,
      draw: (c) => {
        box(c, 214, 62, 14, 42, PAL.woodMid, PAL.woodInk);
        box(c, 272, 62, 14, 42, PAL.woodMid, PAL.woodInk);
      },
    });

    // Crystal Pedestal & 2 Street Lamp Posts
    items.push({
      sortY: 132,
      draw: (c) => {
        const powered = Boolean(ws.crystal_powered);
        box(c, 243, 122, 14, 9, PAL.stoneDark, PAL.ink);
        const fy = powered ? Math.round(Math.sin(t * 4) * 2) : 0;
        box(c, 246, 110 + fy, 8, 11, powered ? "#38bdf8" : "#94a3b8", PAL.ink);
        px(c, 248, 112 + fy, 3, 6, powered ? "#e0f2fe" : "#cbd5e1");
        for (const lx of [196, 304]) {
          box(c, lx - 2, 110, 4, 22, "#334155", PAL.ink);
        }
      },
    });

    // Duck & Chicken Sanctuary Pen (x: 344..460, y: 28..126) - Sprite animals roam cleanly inside!
    items.push({
      sortY: 126,
      draw: (c) => {
        drawFenceBox(c, 344, 28, 116, 98);
        box(c, 358, 42, 18, 11, "#8c969e", PAL.ink);
        px(c, 360, 44, 14, 5, PAL.waterLight);
        px(c, 362, 45, 5, 2, PAL.waterFoam);
        box(c, 426, 40, 20, 13, "#f6c343", PAL.woodInk);
        px(c, 428, 42, 16, 3, "#fef08a");
        px(c, 428, 47, 16, 2, "#d97706");
      },
    });

    items.push({ sortY: 228, draw: (c) => drawParkBench(c, 196, 214) });
  }

  // Level-theme props (roadmap F1.5); (x, y) is the bottom-center anchor.
  // They "switch on" once the zone's quests are all done (roadmap F2.3, cosmetic only).
  const cleared = isZoneCleared(zone);
  for (const prop of scene.props || []) {
    items.push({ sortY: prop.y, draw: (c) => drawThemeProp(c, prop, t, nightAmt, cleared) });
  }

  return items;
}

function drawThemeProp(c, prop, t, nightAmt, cleared) {
  const { x, y } = prop;
  const shadowW = prop.size === "big" ? 29 : 7;
  px(c, x - Math.floor(shadowW / 2), y - 1, shadowW, 3, "rgba(20, 30, 22, 0.28)");
  if (prop.type === "maker_stall" || prop.type === "mask_booth") {
    const isMask = prop.type === "mask_booth";
    const stripeA = isMask ? "#7c3aed" : "#dc5a4c";
    const stripeB = isMask ? "#c4b5fd" : "#f2ede2";
    // posts + counter
    px(c, x - 13, y - 24, 2, 24, PAL.woodDark);
    px(c, x + 12, y - 24, 2, 24, PAL.woodDark);
    box(c, x - 14, y - 11, 29, 11, PAL.woodMid, PAL.woodInk);
    px(c, x - 13, y - 10, 27, 2, PAL.woodLight);
    // striped awning with scalloped edge
    box(c, x - 16, y - 30, 33, 7, stripeA, PAL.ink);
    for (let i = 0; i < 4; i += 1) px(c, x - 13 + i * 8, y - 29, 4, 5, stripeB);
    for (let i = 0; i < 8; i += 1) px(c, x - 15 + i * 4, y - 23, 3, 2, i % 2 ? stripeB : stripeA);
    if (isMask && cleared) {
      // festival masks hanging under the awning
      const masks = ["#f472b6", "#facc15", "#22c55e"];
      masks.forEach((col, i) => {
        const mx = x - 10 + i * 8;
        box(c, mx, y - 20, 6, 5, col, PAL.ink);
        px(c, mx + 1, y - 18, 1, 1, PAL.ink);
        px(c, mx + 4, y - 18, 1, 1, PAL.ink);
      });
    } else if (!isMask && cleared) {
      // tiny robot pet on the counter + sign
      box(c, x - 8, y - 18, 7, 7, PAL.concreteMid, PAL.ink);
      px(c, x - 7, y - 16, 2, 2, "#38bdf8");
      px(c, x - 4, y - 16, 2, 2, "#38bdf8");
      px(c, x - 5, y - 21, 1, 3, PAL.ink);
      px(c, x - 5, y - 22, 1, 1, Math.sin(t * 6) > 0 ? "#ef4444" : "#facc15");
      box(c, x + 2, y - 18, 10, 7, "#fde68a", PAL.woodInk);
      px(c, x + 4, y - 16, 6, 1, PAL.woodDark);
      px(c, x + 4, y - 14, 4, 1, PAL.woodDark);
    }
  } else if (prop.type === "clue_board") {
    // detective cork board on legs with photos and red string
    px(c, x - 10, y - 8, 2, 8, PAL.woodDark);
    px(c, x + 9, y - 8, 2, 8, PAL.woodDark);
    box(c, x - 14, y - 28, 29, 21, "#c08a55", PAL.woodInk);
    px(c, x - 13, y - 27, 27, 2, "#d9a66d");
    if (!cleared) return; // empty board until the zone's clues are found
    box(c, x - 11, y - 24, 7, 6, "#f8fafc", PAL.ink);
    box(c, x + 4, y - 23, 7, 6, "#f8fafc", PAL.ink);
    box(c, x - 4, y - 16, 7, 6, "#fef08a", PAL.ink);
    px(c, x - 9, y - 22, 3, 2, "#a16207"); // bread photo
    px(c, x + 6, y - 21, 3, 2, PAL.ink); // feather photo
    c.strokeStyle = "#ef4444";
    c.lineWidth = 1;
    c.beginPath();
    c.moveTo(x - 7.5, y - 18.5);
    c.lineTo(x - 0.5, y - 12.5);
    c.lineTo(x + 7.5, y - 17.5);
    c.stroke();
    px(c, x - 1, y - 14, 1, 1, "#ef4444");
  } else if (prop.type === "flag_pole") {
    px(c, x, y - 26, 1, 26, PAL.woodDark);
    px(c, x - 1, y - 2, 3, 2, PAL.woodInk);
    if (!cleared) return; // bare pole until the zone is done
    const wave = Math.round(Math.sin(t * 3 + x) * 1);
    c.fillStyle = prop.color || "#facc15";
    c.beginPath();
    c.moveTo(x + 1, y - 26);
    c.lineTo(x + 11, y - 22 + wave);
    c.lineTo(x + 1, y - 18);
    c.fill();
  } else if (prop.type === "cctv_pole") {
    px(c, x, y - 24, 2, 24, PAL.concreteDark);
    px(c, x - 1, y - 2, 4, 2, PAL.slatePad);
    box(c, x - 6, y - 28, 9, 5, PAL.concreteLight, PAL.ink);
    px(c, x - 8, y - 27, 3, 3, PAL.slatePad); // lens
    px(c, x + 1, y - 27, 1, 1, !cleared ? "#4b5563" : Math.floor(t * 2) % 2 ? "#ef4444" : "#7f1d1d"); // record LED blinks once the zone is done
  } else if (prop.type === "lantern_post") {
    px(c, x, y - 26, 2, 26, PAL.woodDark);
    px(c, x, y - 26, 8, 2, PAL.woodDark);
    const swing = Math.round(Math.sin(t * 2 + x) * 1);
    const lx = x + 7 + swing;
    if (cleared && nightAmt > 0.2) circle(c, lx, y - 18, 8, `rgba(253, 224, 71, ${0.18 + nightAmt * 0.22})`);
    px(c, lx, y - 24, 1, 2, PAL.ink);
    box(c, lx - 3, y - 22, 7, 8, cleared ? prop.color || "#ef4444" : "#6b7280", PAL.ink);
    const glow = cleared ? "#fde68a" : "#9ca3af"; // unlit paper lantern until the zone is done
    px(c, lx - 2, y - 20, 5, 1, glow);
    px(c, lx - 2, y - 17, 5, 1, glow);
  }
}

// =========================================================================
// PASS 3: OVERHEAD LAYER (ROOFS, CHIMNEYS, ARCH TOPS, TREE CANOPIES)
// =========================================================================

function drawChimneySmoke(c, cx, cy, t) {
  for (let i = 0; i < 4; i += 1) {
    const life = (t * 0.45 + i * 0.25) % 1;
    const sx = cx + Math.round(life * 16 + Math.sin(t * 2 + i) * 2);
    const sy = cy - Math.round(life * 20);
    const sr = Math.max(1, Math.round((1 - life * 0.6) * 3.2));
    circle(c, sx, sy, sr, "rgba(248, 245, 238, 0.82)");
  }
}

export function drawZoneOverhead(zone, c, t, nightAmt, ws) {
  const scene = getZoneScene(zone);
  const winCol = getWindowColor(nightAmt);

  if (zone === 1) {
    // Schoolhouse pitched red shingle roof + bell gable + chimney (y: 12..72)
    const x = 130;
    const y = 16;
    for (let row = 0; row < 52; row += 1) {
      const inset = Math.max(0, Math.round((52 - row) * 0.55));
      drawShingledRoofCourse(c, x + inset, y + row, 120 - inset * 2, row, PAL.roofRed, PAL.roofRedLight, PAL.roofRedDark);
    }
    box(c, x + 2, y + 50, 116, 4, PAL.woodDark, PAL.woodInk);
    // Clock/Bell Dormer
    box(c, x + 48, y + 26, 24, 22, PAL.wallCream, PAL.ink);
    box(c, x + 53, y + 31, 14, 12, PAL.woodDark, PAL.ink);
    px(c, x + 55, y + 33, 10, 8, winCol);
    // Brick Chimney + smoke
    box(c, x + 88, y + 10, 10, 22, "#9e968e", PAL.ink);
    box(c, x + 86, y + 8, 14, 3, "#6e6862", PAL.ink);
    drawChimneySmoke(c, x + 92, y + 8, t);

    // School Gate Overhead Arch Crossbeam (Cobe walks UNDER this!)
    box(c, 308, 66, 64, 14, PAL.woodMid, PAL.woodInk);
    px(c, 314, 69, 52, 8, "#fde68a");
    px(c, 326, 72, 28, 2, PAL.woodDark);

    // Caretaker Cottage Pitched Roof (Cobe walks BEHIND this!)
    const cx = 30;
    const cy = 120;
    for (let row = 0; row < 32; row += 1) {
      const halfSpan = Math.round(6 + row * 0.92);
      drawShingledRoofCourse(c, cx + 36 - halfSpan, cy + row, halfSpan * 2, row, PAL.roofRed, PAL.roofRedLight, PAL.roofRedDark);
    }
    box(c, cx + 2, cy + 31, 68, 3, PAL.woodDark, PAL.woodInk);
  } else if (zone === 2) {
    // Bakery Pitched Roof + Chimney + Striped Awning Overhang (y: 20..76)
    const bx = 140;
    const by = 20;
    for (let row = 0; row < 44; row += 1) {
      const inset = Math.max(0, Math.round((44 - row) * 0.42));
      drawShingledRoofCourse(c, bx + inset, by + row, 154 - inset * 2, row, PAL.roofRed, PAL.roofRedLight, PAL.roofRedDark);
    }
    box(c, bx + 2, by + 44, 150, 4, PAL.woodDark, PAL.woodInk);
    box(c, bx + 114, by + 8, 10, 20, "#9e968e", PAL.ink);
    box(c, bx + 112, by + 6, 14, 3, "#6e6862", PAL.ink);
    drawChimneySmoke(c, bx + 118, by + 6, t);

    // Striped Bakery Awning
    for (let ax = bx + 10; ax < bx + 142; ax += 8) {
      box(c, ax, by + 48, 8, 9, (ax / 8) % 2 === 0 ? PAL.awningCoral : "#fef3c7", PAL.woodInk);
    }

    // Co-op Kiosk Pitched Shingle Roof + Shop Signboard + Blue/Cream Striped Awning
    const kx = 348;
    const ky = 40;
    for (let row = 0; row < 22; row += 1) {
      const inset = Math.max(0, Math.round((22 - row) * 0.45));
      drawShingledRoofCourse(c, kx + inset, ky + row, 88 - inset * 2, row, "#2563eb", "#60a5fa", "#1e3a8a");
    }
    box(c, kx + 1, ky + 21, 86, 4, PAL.woodDark, PAL.woodInk);
    box(c, kx + 30, ky + 9, 28, 11, PAL.woodMid, PAL.woodInk);
    px(c, kx + 32, ky + 11, 24, 7, "#fef3c7");
    px(c, kx + 34, ky + 13, 3, 3, "#f59e0b");
    px(c, kx + 39, ky + 13, 15, 1, PAL.woodInk);
    px(c, kx + 39, ky + 15, 11, 1, PAL.woodDark);

    for (let i = 0; i < 10; i += 1) {
      const ax = 352 + i * 8;
      box(c, ax, 65, 8, 8, i % 2 === 0 ? "#2563eb" : "#fef3c7", PAL.ink);
      px(c, ax + 1, 71, 6, 1, i % 2 === 0 ? "#1d4ed8" : "#fde68a");
    }
  } else if (zone === 3) {
    // 1. Covered Smart Locker Pavilion Slanted Timber & Slate Shelter Roof (y: 44..68)
    box(c, 14, 48, 100, 20, PAL.slateRoof, PAL.ink);
    for (let row = 50; row < 65; row += 4) {
      px(c, 16, row, 96, 1, PAL.slateRoofLight);
    }
    box(c, 14, 64, 100, 5, PAL.woodMid, PAL.woodInk);

    // 2. Robotics Maker Workshop Corrugated Slate Pitched Roof + Solar Array + HVAC + Gear Sign + Awning
    const bx = 160;
    const by = 18;
    for (let row = 0; row < 54; row += 1) {
      const halfSpan = Math.round(16 + row * 1.0);
      drawShingledRoofCourse(c, bx + 69 - halfSpan, by + row, halfSpan * 2, row, PAL.slateRoof, PAL.slateRoofLight, PAL.slateRoofDark);
    }
    box(c, bx + 4, by + 53, 130, 4, PAL.woodMid, PAL.woodInk);

    // Rooftop skylight + tilted solar array + compact HVAC unit
    box(c, bx + 56, by + 26, 20, 14, PAL.woodDark, PAL.ink);
    px(c, bx + 58, by + 28, 16, 10, winCol);
    box(c, bx + 84, by + 16, 26, 13, "#1e3a8a", PAL.ink);
    px(c, bx + 86, by + 18, 22, 9, "#2a4b7c");
    px(c, bx + 88, by + 19, 8, 7, "#6cb4ee");
    px(c, bx + 98, by + 19, 8, 7, "#6cb4ee");
    box(c, bx + 32, by + 14, 14, 10, "#94a3b8", PAL.ink);
    px(c, bx + 35, by + 17, 8, 4, "#475569");

    // Gear/wrench emblem plaque centered over garage bay + coral/cream striped awning
    box(c, bx + 57, by + 50, 24, 11, PAL.woodMid, PAL.woodInk);
    circle(c, bx + 65, by + 55, 3, "#facc15");
    px(c, bx + 71, by + 54, 6, 2, "#cbd5e1");
    for (let sx = 0; sx < 6; sx += 1) {
      box(c, bx + 48 + sx * 7, by + 62, 7, 7, sx % 2 === 0 ? PAL.awningCoral : "#faf6f0", PAL.ink);
    }
  } else if (zone === 4) {
    // Finish Arch Top Banner (Cobe walks cleanly UNDER this!)
    const celebrated = Boolean(ws.finish_celebrated);
    box(c, 210, 48, 80, 14, celebrated ? "#f59e0b" : PAL.roofRed, PAL.woodInk);
    px(c, 216, 51, 68, 8, celebrated ? "#fef08a" : "#fde68a");
    if (celebrated) {
      px(c, 224, 62, 6, 4, "#38bdf8");
      px(c, 247, 62, 6, 4, "#4ade80");
      px(c, 270, 62, 6, 4, "#f472b6");
    }

    // Street Lamp Lantern Tops
    const lampsLit = Boolean(ws.lamps_lit) || nightAmt > 0.35;
    for (const lx of [196, 304]) {
      box(c, lx - 5, 102, 10, 9, "#1e293b", PAL.ink);
      px(c, lx - 3, 104, 6, 5, lampsLit ? "#fef08a" : "#94a3b8");
    }
  }

  for (const tree of scene.trees || []) {
    drawTreeCanopy(c, tree.x, tree.y, tree.type, t, tree.seed);
  }
}

// =========================================================================
// NATURAL 4-DIRECTION CHIBI RPG CHARACTERS (16x24 SPRITE MATRICES)
// =========================================================================

export function drawCodeCobe(c, x, y, opts) {
  const { facing, dir, walkFrame, expr, carryingItem, shakeOffset, t = 0 } = opts;
  const cx = Math.round(x + (shakeOffset || 0));
  const cy = Math.round(y);
  const isMoving = walkFrame > 0;
  const idleBreath = !isMoving && Math.sin(t * 3.2) > 0.45 ? 1 : 0;

  // Grounded oval foot shadow
  px(c, cx - 5, cy - 1, 11, 3, "rgba(28, 34, 26, 0.35)");

  const spriteId = dir === "up" ? "cobe_up" : dir === "left" || dir === "right" ? "cobe_side" : "cobe_down";
  const flipX = dir === "left";
  const frameIdx = isMoving ? walkFrame % 4 : 0;

  const visorColors = ["#38bdf8", "#facc15", "#4ade80", "#f472b6"];
  const vc = visorColors[Math.abs(expr || 0) % visorColors.length];
  const blink = !isMoving && expr === 0 && t % 3.8 > 3.65;
  const overrides = dir === "up" ? null : blink ? { c: "#0f172a" } : { c: vc };

  drawSprite(c, spriteId, frameIdx, cx, cy + idleBreath, {
    flipX,
    paletteOverrides: overrides,
  });

  if (carryingItem) {
    const ix = facing === "left" ? cx - 18 : cx + 9;
    drawPixelItem(c, carryingItem, ix, cy - 14 + idleBreath);
  }
}

export function drawCodeNpc(c, npc, t) {
  const x = Math.round(npc.x);
  const y = Math.round(npc.y);
  px(c, x - 5, y - 1, 11, 3, "rgba(28, 34, 26, 0.35)");
  const frameIdx = Math.floor(t * 2.1 + x * 0.13) % 2;
  drawSprite(c, npc.id, frameIdx, x, y);
}

export function drawZoneAnimal(c, animal, t) {
  const speed = animal.speed || 0.7;
  const rx = animal.rx || 0;
  const ry = animal.ry || 0;
  const phase = t * speed + animal.x * 0.17;
  const layer = animal.layer || "ground";

  if (layer === "air") {
    const ax = Math.round(animal.x + Math.cos(phase) * (rx || 14));
    const ay = Math.round(animal.y + Math.sin(phase * 1.6) * (ry || 6));
    const frameIdx = Math.floor(t * 9 + animal.x) % 2;
    const overrides = animal.tint ? { t: animal.tint, T: animal.tint } : null;
    px(c, ax - 2, ay + 6, 4, 2, "rgba(20, 30, 22, 0.22)");
    drawSprite(c, animal.id, frameIdx, ax, ay, { paletteOverrides: overrides });
    return;
  }

  const dx = rx ? Math.sin(phase) * rx : 0;
  const ax = Math.round(animal.x + dx);
  const ay = Math.round(animal.y);
  const flipX = rx > 0 && Math.cos(phase) < 0;

  if (layer === "water") {
    const rippleX = flipX ? ax + 6 : ax - 9;
    px(c, rippleX, ay - 1, 4, 1, PAL.waterFoam);
    const frameIdx = Math.floor(t * 2.5 + animal.x) % 2;
    drawSprite(c, animal.id, frameIdx, ax, ay, { flipX });
    return;
  }

  const shadowW = animal.id === "cow" ? 14 : animal.id === "sheep" ? 12 : 9;
  px(c, ax - Math.floor(shadowW / 2), ay - 1, shadowW, 3, "rgba(28, 34, 26, 0.3)");
  let frameIdx = Math.floor(t * 2.0 + animal.x * 0.11) % 2;
  if (animal.id === "chicken") {
    const seq = [0, 1, 0, 2];
    frameIdx = seq[Math.floor(t * 3.2 + animal.x * 0.1) % seq.length];
  } else if (animal.id === "sleep_cat") {
    frameIdx = Math.floor(t * 1.1) % 2;
  }
  drawSprite(c, animal.id, frameIdx, ax, ay, { flipX });
}

export function drawQuestMarker(c, x, y, isOpen, isNear, t, isLocked = false) {
  const floatY = isLocked ? 0 : Math.round(Math.sin(t * 4.5) * 1.5); // locked "!" stays still and grey
  if (isOpen) {
    box(c, x - 4, y - 33 + floatY, 9, 8, isLocked ? "#9ca3af" : isNear ? "#fef08a" : "#faf6f0", PAL.ink);
    px(c, x, y - 31 + floatY, 1, 3, PAL.ink);
    px(c, x, y - 27 + floatY, 1, 1, PAL.ink);
  } else {
    box(c, x - 4, y - 32 + floatY, 9, 7, "#4ade80", PAL.ink);
    px(c, x - 2, y - 29 + floatY, 2, 1, PAL.ink);
    px(c, x, y - 28 + floatY, 1, 1, PAL.ink);
    px(c, x + 1, y - 30 + floatY, 2, 1, PAL.ink);
  }
}

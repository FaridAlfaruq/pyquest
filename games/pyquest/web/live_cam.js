/* Live Webcam Playground for AI 1 & AI 2 Vision Quests (mirrors video, pixel filters, Euclidean motion tracking, and lazy MediaPipe Hands/FaceMesh AR). */

const W = 280;
const H = 168;

function loadExternalScript(src) {
  return new Promise((resolve, reject) => {
    const existing = document.querySelector(`script[src="${src}"]`);
    if (existing) {
      resolve();
      return;
    }
    const sc = document.createElement("script");
    sc.src = src;
    sc.crossOrigin = "anonymous";
    sc.onload = () => resolve();
    sc.onerror = () => reject(new Error(`Failed to load ${src}`));
    document.head.appendChild(sc);
  });
}

export class LiveCamController {
  constructor(canvas, onStatusChange) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
    this.onStatusChange = onStatusChange || (() => {});

    this.active = false;
    this.mode = "face_detect";
    this.stream = null;
    this.video = document.createElement("video");
    this.video.playsInline = true;
    this.video.muted = true;
    this.rafId = null;

    this.workCanvas = document.createElement("canvas");
    this.workCanvas.width = 140;
    this.workCanvas.height = 84;
    this.workCtx = this.workCanvas.getContext("2d", { willReadFrequently: true });

    this.paintCanvas = document.createElement("canvas");
    this.paintCanvas.width = W;
    this.paintCanvas.height = H;
    this.paintCtx = this.paintCanvas.getContext("2d");

    this.prevGray = null;
    this.trackerPts = new Map();
    this.nextId = 0;
    this.trails = new Map();

    this.handsModel = null;
    this.faceMeshModel = null;
    this.latestHands = null;
    this.latestFaceMesh = null;
    this.modelBusy = false;
    this.brushColor = "#f472b6";
    this.prevBrush = null;
  }

  setMode(mode) {
    this.mode = mode || "face_detect";
    this.prevBrush = null;
    this.paintCtx.clearRect(0, 0, W, H);
    this.trackerPts.clear();
    this.trails.clear();
    this.nextId = 0;
    if (this.active) {
      this._ensureModelForMode();
    }
  }

  async toggle(mode) {
    if (this.active) {
      this.stop();
      return false;
    }
    return this.start(mode);
  }

  async start(mode) {
    this.mode = mode || this.mode || "face_detect";
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      this.onStatusChange(false, "Camera API unavailable - Simulator");
      return false;
    }
    try {
      this.onStatusChange(false, "Starting camera...");
      this.stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 320 }, height: { ideal: 240 }, facingMode: "user" },
        audio: false,
      });
      this.video.srcObject = this.stream;
      await this.video.play();
      this.active = true;
      this.prevGray = null;
      this.paintCtx.clearRect(0, 0, W, H);
      this.onStatusChange(true, `Live Cam (${this.mode.replace("_", " ")})`);
      this._ensureModelForMode();
      this._loop();
      return true;
    } catch (_err) {
      this.stop("No camera permission - Simulator");
      return false;
    }
  }

  stop(statusText = "Simulator") {
    this.active = false;
    if (this.rafId !== null) {
      cancelAnimationFrame(this.rafId);
      this.rafId = null;
    }
    if (this.stream) {
      for (const track of this.stream.getTracks()) {
        track.stop();
      }
      this.stream = null;
    }
    this.video.srcObject = null;
    this.prevGray = null;
    this.prevBrush = null;
    this.latestHands = null;
    this.latestFaceMesh = null;
    this.onStatusChange(false, statusText);
  }

  async _ensureModelForMode() {
    if (this.mode === "hand_painter" && !this.handsModel) {
      try {
        this.onStatusChange(true, "Loading MediaPipe Hands...");
        await loadExternalScript("https://cdn.jsdelivr.net/npm/@mediapipe/hands/hands.js");
        if (window.Hands) {
          const hands = new window.Hands({
            locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`,
          });
          hands.setOptions({ maxNumHands: 1, modelComplexity: 0, minDetectionConfidence: 0.5, minTrackingConfidence: 0.5 });
          hands.onResults((res) => {
            this.latestHands = res && res.multiHandLandmarks ? res.multiHandLandmarks[0] || null : null;
          });
          this.handsModel = hands;
          if (this.active) this.onStatusChange(true, "Live Hands AR Ready");
        }
      } catch (_err) {
        if (this.active) this.onStatusChange(true, "Live Cam (Hands fallback)");
      }
    } else if ((this.mode === "face_mesh_pig" || this.mode === "face_mesh_dragon") && !this.faceMeshModel) {
      try {
        this.onStatusChange(true, "Loading FaceMesh AR...");
        await loadExternalScript("https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/face_mesh.js");
        if (window.FaceMesh) {
          const fm = new window.FaceMesh({
            locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${file}`,
          });
          fm.setOptions({ maxNumFaces: 1, refineLandmarks: false, minDetectionConfidence: 0.5, minTrackingConfidence: 0.5 });
          fm.onResults((res) => {
            this.latestFaceMesh = res && res.multiFaceLandmarks ? res.multiFaceLandmarks[0] || null : null;
          });
          this.faceMeshModel = fm;
          if (this.active) this.onStatusChange(true, "Live FaceMesh AR Ready");
        }
      } catch (_err) {
        if (this.active) this.onStatusChange(true, "Live Cam (Face fallback)");
      }
    }
  }

  _loop() {
    if (!this.active) return;
    if (this.video.readyState >= 2) {
      this._renderFrame();
      this._pumpModel();
    }
    this.rafId = requestAnimationFrame(() => this._loop());
  }

  _pumpModel() {
    if (this.modelBusy || !this.active) return;
    if (this.mode === "hand_painter" && this.handsModel) {
      this.modelBusy = true;
      this.handsModel.send({ image: this.video }).catch(() => {}).finally(() => { this.modelBusy = false; });
    } else if ((this.mode === "face_mesh_pig" || this.mode === "face_mesh_dragon") && this.faceMeshModel) {
      this.modelBusy = true;
      this.faceMeshModel.send({ image: this.video }).catch(() => {}).finally(() => { this.modelBusy = false; });
    }
  }

  _renderFrame() {
    const c = this.ctx;
    const wc = this.workCtx;
    const ww = this.workCanvas.width;
    const wh = this.workCanvas.height;

    wc.save();
    wc.translate(ww, 0);
    wc.scale(-1, 1);
    wc.drawImage(this.video, 0, 0, ww, wh);
    wc.restore();

    const frame = wc.getImageData(0, 0, ww, wh);
    const d = frame.data;

    if (this.mode === "blur") {
      c.save();
      c.filter = "blur(4px)";
      c.translate(W, 0);
      c.scale(-1, 1);
      c.drawImage(this.video, 0, 0, W, H);
      c.restore();
      c.filter = "none";
      this._hudTag(c, "LIVE: cv2.blur");
      return;
    }

    if (this.mode === "canny") {
      const gray = new Uint8Array(ww * wh);
      for (let i = 0; i < ww * wh; i += 1) {
        gray[i] = Math.round(0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2]);
      }
      for (let y = 1; y < wh - 1; y += 1) {
        for (let x = 1; x < ww - 1; x += 1) {
          const idx = y * ww + x;
          const mag = Math.abs(gray[idx + 1] - gray[idx - 1]) + Math.abs(gray[idx + ww] - gray[idx - ww]);
          const val = mag > 45 ? 255 : 10;
          const p = idx * 4;
          d[p] = val === 255 ? 56 : 12;
          d[p + 1] = val === 255 ? 240 : 20;
          d[p + 2] = val === 255 ? 255 : 32;
        }
      }
      wc.putImageData(frame, 0, 0);
      c.drawImage(this.workCanvas, 0, 0, W, H);
      this._hudTag(c, "LIVE: cv2.Canny");
      return;
    }

    if (this.mode === "cartoon") {
      for (let i = 0; i < d.length; i += 4) {
        d[i] = Math.floor(d[i] / 64) * 64 + 24;
        d[i + 1] = Math.floor(d[i + 1] / 64) * 64 + 24;
        d[i + 2] = Math.floor(d[i + 2] / 64) * 64 + 24;
      }
      wc.putImageData(frame, 0, 0);
      c.drawImage(this.workCanvas, 0, 0, W, H);
      this._hudTag(c, "LIVE: Cartoonizer");
      return;
    }

    // Draw mirrored crisp live camera base
    c.save();
    c.translate(W, 0);
    c.scale(-1, 1);
    c.drawImage(this.video, 0, 0, W, H);
    c.restore();

    if (this.mode === "tracker") {
      this._runMotionTracker(c, d, ww, wh);
      this._hudTag(c, "LIVE: EuclideanTracker");
    } else if (this.mode === "face_detect" || this.mode === "ssd") {
      this._runSkinRegionBox(c, d, ww, wh, this.mode === "ssd" ? "person 93%" : "face 95%");
      this._hudTag(c, this.mode === "ssd" ? "LIVE: MobileNetSSD" : "LIVE: Face Detect");
    } else if (this.mode === "hand_painter") {
      this._renderHandPainter(c);
      this._hudTag(c, "LIVE: Virtual Painter");
    } else if (this.mode === "face_mesh_pig" || this.mode === "face_mesh_dragon") {
      this._renderFaceMeshFilter(c);
      this._hudTag(c, this.mode === "face_mesh_pig" ? "LIVE: Pig Filter" : "LIVE: Dragon Fire");
    }
  }

  _runMotionTracker(c, d, ww, wh) {
    const gray = new Uint8Array(ww * wh);
    for (let i = 0; i < ww * wh; i += 1) {
      gray[i] = Math.round(0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2]);
    }
    const boxes = [];
    if (this.prevGray) {
      let minX = ww, minY = wh, maxX = -1, maxY = -1, hits = 0;
      for (let y = 2; y < wh - 2; y += 2) {
        for (let x = 2; x < ww - 2; x += 2) {
          if (Math.abs(gray[y * ww + x] - this.prevGray[y * ww + x]) > 26) {
            hits += 1;
            if (x < minX) minX = x;
            if (y < minY) minY = y;
            if (x > maxX) maxX = x;
            if (y > maxY) maxY = y;
          }
        }
      }
      if (hits > 18 && maxX > minX + 6 && maxY > minY + 6) {
        boxes.push([
          Math.round((minX / ww) * W),
          Math.round((minY / wh) * H),
          Math.round(((maxX - minX) / ww) * W),
          Math.round(((maxY - minY) / wh) * H),
        ]);
      }
    }
    this.prevGray = gray;

    const nextMap = new Map();
    for (const [bx, by, bw, bh] of boxes) {
      const cx = bx + bw / 2;
      const cy = by + bh / 2;
      let matchedId = null;
      for (const [oid, pt] of this.trackerPts.entries()) {
        if (Math.hypot(cx - pt[0], cy - pt[1]) < 60) {
          matchedId = oid;
          break;
        }
      }
      if (matchedId === null) {
        matchedId = this.nextId;
        this.nextId += 1;
      }
      nextMap.set(matchedId, [cx, cy]);
      const trail = this.trails.get(matchedId) || [];
      trail.push([cx, cy]);
      if (trail.length > 16) trail.shift();
      this.trails.set(matchedId, trail);

      c.strokeStyle = "#4ade80";
      c.lineWidth = 2;
      c.strokeRect(bx, by, bw, bh);
      c.fillStyle = "#4ade80";
      c.font = "bold 11px monospace";
      c.fillText(`ID ${matchedId}`, bx + 2, Math.max(12, by - 4));
      if (trail.length > 1) {
        c.strokeStyle = "#facc15";
        c.beginPath();
        trail.forEach(([tx, ty], i) => (i === 0 ? c.moveTo(tx, ty) : c.lineTo(tx, ty)));
        c.stroke();
      }
    }
    this.trackerPts = nextMap;
  }

  _runSkinRegionBox(c, d, ww, wh, label) {
    let minX = ww, minY = wh, maxX = -1, maxY = -1, count = 0;
    for (let y = 4; y < wh - 4; y += 2) {
      for (let x = 4; x < ww - 4; x += 2) {
        const p = (y * ww + x) * 4;
        const r = d[p], g = d[p + 1], b = d[p + 2];
        if (r > 85 && g > 40 && b > 20 && r > g && r > b && Math.abs(r - g) > 12) {
          count += 1;
          if (x < minX) minX = x;
          if (y < minY) minY = y;
          if (x > maxX) maxX = x;
          if (y > maxY) maxY = y;
        }
      }
    }
    if (count > 25 && maxX > minX + 8) {
      const bx = Math.round((minX / ww) * W);
      const by = Math.round((minY / wh) * H);
      const bw = Math.round(((maxX - minX) / ww) * W);
      const bh = Math.round(((maxY - minY) / wh) * H);
      c.strokeStyle = "#38bdf8";
      c.lineWidth = 2;
      c.strokeRect(bx, by, bw, bh);
      c.fillStyle = "#0f172a";
      c.fillRect(bx, Math.max(0, by - 14), 86, 14);
      c.fillStyle = "#38bdf8";
      c.font = "bold 10px monospace";
      c.fillText(label, bx + 4, Math.max(10, by - 3));
    }
  }

  _renderHandPainter(c) {
    // Selection color bar across top (mirrors VirtualPainter)
    const palette = [
      { x: 10, w: 74, col: "#f472b6", name: "PINK" },
      { x: 98, w: 74, col: "#38bdf8", name: "BLUE" },
      { x: 186, w: 84, col: "#4ade80", name: "GREEN" },
    ];
    for (const band of palette) {
      c.fillStyle = band.col;
      c.fillRect(band.x, 4, band.w, 18);
      c.strokeStyle = "#111827";
      c.lineWidth = 2;
      c.strokeRect(band.x, 4, band.w, 18);
    }

    const lms = this.latestHands;
    if (lms && lms.length >= 21) {
      const pt = (idx) => [Math.round((1 - lms[idx].x) * W), Math.round(lms[idx].y * H)];
      const [x8, y8] = pt(8);
      const indexUp = lms[8].y < lms[6].y;
      const midUp = lms[12].y < lms[10].y;
      for (let i = 0; i < 21; i += 1) {
        const [lx, ly] = pt(i);
        c.fillStyle = i === 8 || i === 12 ? "#fde047" : "#4ade80";
        c.fillRect(lx - 2, ly - 2, 4, 4);
      }
      if (indexUp && midUp) {
        this.prevBrush = null;
        if (y8 <= 30) {
          if (x8 < 90) this.brushColor = "#f472b6";
          else if (x8 < 180) this.brushColor = "#38bdf8";
          else this.brushColor = "#4ade80";
        }
      } else if (indexUp && !midUp) {
        if (this.prevBrush) {
          this.paintCtx.strokeStyle = this.brushColor;
          this.paintCtx.lineWidth = 4;
          this.paintCtx.lineCap = "round";
          this.paintCtx.beginPath();
          this.paintCtx.moveTo(this.prevBrush[0], this.prevBrush[1]);
          this.paintCtx.lineTo(x8, y8);
          this.paintCtx.stroke();
        }
        this.prevBrush = [x8, y8];
      } else {
        this.prevBrush = null;
      }
    }
    c.drawImage(this.paintCanvas, 0, 0);
  }

  _renderFaceMeshFilter(c) {
    const lms = this.latestFaceMesh;
    if (!lms || lms.length < 400) return;
    const pt = (idx) => [Math.round((1 - lms[idx].x) * W), Math.round(lms[idx].y * H)];
    if (this.mode === "face_mesh_pig") {
      const [nx, ny] = pt(5);
      const [lx, ly] = pt(49);
      const [rx, ry] = pt(279);
      const nw = Math.max(16, Math.round(Math.hypot(rx - lx, ry - ly) * 1.3));
      const nh = Math.round(nw * 0.75);
      c.fillStyle = "#f9a8d4";
      c.strokeStyle = "#9d174d";
      c.lineWidth = 2;
      c.beginPath();
      c.ellipse(nx, ny, nw / 2, nh / 2, 0, 0, Math.PI * 2);
      c.fill();
      c.stroke();
      c.fillStyle = "#831843";
      c.fillRect(nx - Math.round(nw * 0.2), ny - 2, 4, 5);
      c.fillRect(nx + Math.round(nw * 0.12), ny - 2, 4, 5);
    } else {
      const [, topY] = pt(10);
      const [, botY] = pt(152);
      const [, lipTopY] = pt(13);
      const [mx, lipBotY] = pt(14);
      const faceH = Math.max(1, botY - topY);
      const mouthPct = ((lipBotY - lipTopY) / faceH) * 100;
      const [lex, ley] = pt(159);
      const [rex, rey] = pt(386);
      c.fillStyle = "#facc15";
      c.fillRect(lex - 4, ley - 4, 8, 8);
      c.fillRect(rex - 4, rey - 4, 8, 8);
      if (mouthPct > 12) {
        const my = Math.round((lipTopY + lipBotY) / 2);
        const radius = Math.min(46, Math.round(mouthPct * 1.4));
        c.fillStyle = "rgba(249, 115, 22, 0.85)";
        c.beginPath();
        c.moveTo(mx, my);
        c.lineTo(mx - radius * 0.7, my + radius + 16);
        c.lineTo(mx + radius * 0.7, my + radius + 16);
        c.closePath();
        c.fill();
        c.fillStyle = "#fef08a";
        c.beginPath();
        c.arc(mx, my + 8, Math.max(5, radius * 0.35), 0, Math.PI * 2);
        c.fill();
      }
    }
  }

  _hudTag(c, text) {
    c.fillStyle = "rgba(18, 13, 17, 0.82)";
    c.fillRect(4, H - 18, Math.min(W - 8, text.length * 7 + 12), 14);
    c.fillStyle = "#4ade80";
    c.font = "bold 10px monospace";
    c.fillText(text, 8, H - 7);
  }
}

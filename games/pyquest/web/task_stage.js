/* Dedicated Right-Side Live Task Visualization Stage with 16 Specialized Choreographies (All 100 Normal/Hard Quests). */

import { NPC_META } from "./world_map.js?v=23";
import { PAL, box, circle, drawCodeCobe, drawCodeNpc, drawPixelItem, px } from "./pixel_art.js?v=23";

const STAGE_W = 280;
const STAGE_H = 168;

const QUEST_STAGE_MAP = {
  // Level 1 Normal
  q01: { template: "gate_marquee", caption: "School Gate LED Marquee" },
  q02: { template: "wallet_inspect", caption: "Student ID & Coin Jar" },
  q03: { template: "bakery_checkout", caption: "Bakery Register & Change" },
  q04: { template: "energy_telemetry", caption: "Telemetry Cable & f-string" },
  q05: { template: "list_conveyor", mode: "create", caption: "Backpack Slot Rack [0..2]" },
  q06: { template: "list_conveyor", mode: "swap", caption: "Snack Slot Swap [1]" },
  q07: { template: "list_conveyor", mode: "append_remove", caption: "Order Rack append & remove" },
  q08: { template: "list_conveyor", mode: "scan_sum", caption: "Score Scanner len & sum" },
  q09: { template: "tuple_vault", caption: "Immutable Tuple PIN Vault" },
  q10: { template: "set_filter_funnel", caption: "Unique Set Sieve Funnel" },
  q11: { template: "dict_menu_board", caption: "Key-Value Cubby Board" },
  q12: { template: "stepping_track", mode: "steps", caption: "Numbered Tile Track (1..5)" },
  q13: { template: "stepping_track", mode: "souvenirs", caption: "Bridge Souvenir Walk" },
  q14: { template: "energy_telemetry", mode: "charge", caption: "While Loop Battery Charge" },
  q15: { template: "stepping_track", mode: "accumulator", caption: "Finish Arch Crystal Surge" },

  // Level 1 Hard
  h01: { template: "logic_switch_gate", mode: "compare_buy", caption: "Cash vs Cost Switch Gate" },
  h02: { template: "logic_switch_gate", mode: "threshold", caption: "Visor Power Sensor Fork" },
  h03: { template: "logic_switch_gate", mode: "medal_tier", caption: "if / elif / else Medal Podium" },
  h04: { template: "logic_switch_gate", mode: "compound_and", caption: "Dual-Sensor AND Gate" },
  h05: { template: "stepping_track", mode: "even_step", caption: "range(2, 11, 2) Leap Track" },
  h06: { template: "list_conveyor", mode: "double", caption: "x2 Coin Multiplier Press" },
  h07: { template: "list_conveyor", mode: "max_crown", caption: "Max Score Pedestal Scan" },
  h08: { template: "list_conveyor", mode: "pair_sum", caption: "Pair Receipt Index Scan" },
  h09: { template: "conveyor_filter_guard", mode: "filter", caption: "Budget Filter Trapdoor" },
  h10: { template: "conveyor_filter_guard", mode: "while_buy", caption: "While Bread Stock Counter" },
  h11: { template: "conveyor_filter_guard", mode: "break_laser", caption: "Search Belt + break Laser" },
  h12: { template: "conveyor_filter_guard", mode: "continue_hop", caption: "Skip Empty Boxes (continue)" },
  h13: { template: "stepping_track", mode: "events", caption: "Boost & Mud Event Track" },
  h14: { template: "bakery_checkout", mode: "cart_filter", caption: "Budget Cart Checkout" },
  h15: { template: "conveyor_filter_guard", mode: "boss_surge", caption: "Crystal Surge Guard Belt" },

  // Level 2 Normal
  l2n01: { template: "energy_telemetry", mode: "drain", caption: "While Loop Power Drain" },
  l2n02: { template: "conveyor_filter_guard", mode: "break_laser", caption: "Gate Pass + break Laser" },
  l2n03: { template: "conveyor_filter_guard", mode: "continue_hop", caption: "Skip Sold-Out (continue)" },
  l2n04: { template: "logic_switch_gate", mode: "nested", caption: "Nested Clearance Check" },
  l2n05: { template: "logic_switch_gate", mode: "nested_price", caption: "Member Discount Branches" },
  l2n06: { template: "logic_switch_gate", mode: "nested_tree", caption: "Weather Decision Tree" },
  l2n07: { template: "matrix_grid_scanner", mode: "lockers", caption: "Nested Locker Grid (2x2)" },
  l2n08: { template: "matrix_grid_scanner", mode: "matrix_mul", caption: "Combo Price Matrix" },
  l2n09: { template: "matrix_grid_scanner", mode: "stars", caption: "Pixel Star Stamp Grid" },
  l2n10: { template: "matrix_grid_scanner", mode: "sum_2d", caption: "2D Scoreboard Scanner" },
  l2n11: { template: "function_machine", mode: "signal", caption: "def Signal Relay Machine" },
  l2n12: { template: "function_machine", mode: "param1", caption: "1-Parameter Greet Press" },
  l2n13: { template: "bakery_checkout", mode: "return_cost", caption: "calc_cost(4000, 3) Return" },
  l2n14: { template: "function_machine", mode: "default_bonus", caption: "Default Bonus Chute (+500)" },
  l2n15: { template: "function_machine", mode: "budget_boss", caption: "Budget Helper Boss Machine" },

  // Level 2 Hard
  l2h01: { template: "conveyor_filter_guard", mode: "while_buy", caption: "Limited Stock Break Loop" },
  l2h02: { template: "stepping_track", mode: "threshold", caption: "Steps Until Threshold" },
  l2h03: { template: "conveyor_filter_guard", mode: "continue_hop", caption: "Sensor Stream Guard" },
  l2h04: { template: "logic_switch_gate", mode: "four_tier", caption: "Four-Tier Lab Access" },
  l2h05: { template: "bakery_checkout", mode: "delivery_fee", caption: "Dynamic Delivery Register" },
  l2h06: { template: "logic_switch_gate", mode: "triangle", caption: "Triangle Gate Solver" },
  l2h07: { template: "matrix_grid_scanner", mode: "staircase", caption: "Number Staircase Matrix" },
  l2h08: { template: "matrix_grid_scanner", mode: "row_max", caption: "2D Row Maximum Scanner" },
  l2h09: { template: "matrix_grid_scanner", mode: "pairs", caption: "Qualifying Pair Matrix" },
  l2h10: { template: "matrix_grid_scanner", mode: "low_stock", caption: "2D Low-Stock Audit" },
  l2h11: { template: "function_machine", mode: "rank_fn", caption: "Rank Tier Function Box" },
  l2h12: { template: "function_machine", mode: "clamp_fn", caption: "Voucher Clamp Function" },
  l2h13: { template: "function_machine", mode: "sentinel_fn", caption: "Sentinel Sum Function" },
  l2h14: { template: "function_machine", mode: "even_2d_fn", caption: "2D Even Sum Function" },
  l2h15: { template: "function_machine", mode: "master_boss", caption: "Master Filter Boss Machine" },

  // Level 3 Normal
  l3n01: { template: "oop_spawn_pad", mode: "class_init", caption: "Class Blueprint Spawn" },
  l3n02: { template: "oop_spawn_pad", mode: "charge_method", caption: "Bot.charge() Method Pulse" },
  l3n03: { template: "oop_spawn_pad", mode: "multi_inst", caption: "Two Independent Instances" },
  l3n04: { template: "oop_spawn_pad", mode: "spend_param", caption: "Wallet.spend() Parameter" },
  l3n05: { template: "oop_spawn_pad", mode: "inherit", caption: "super() Subclass Upgrade" },
  l3n06: { template: "module_math_lab", mode: "ceil", caption: "math.ceil() Gauge Lab" },
  l3n07: { template: "module_math_lab", mode: "sqrt_dist", caption: "2D Vector sqrt Distance" },
  l3n08: { template: "module_math_lab", mode: "random_pick", caption: "random Snack Spinner" },
  l3n09: { template: "module_math_lab", mode: "rect_widget", caption: "pyquest_ui Widget Class" },

  // Level 3 Hard
  l3h01: { template: "oop_spawn_pad", mode: "clamp_init", caption: "Clamped __init__ Pad" },
  l3h02: { template: "oop_spawn_pad", mode: "spend_param", caption: "Guarded Spend Return" },
  l3h03: { template: "oop_spawn_pad", mode: "multi_inst", caption: "Object Comparison Duel" },
  l3h04: { template: "oop_spawn_pad", mode: "transfer", caption: "Safe Coin Transfer Beam" },
  l3h05: { template: "oop_spawn_pad", mode: "inherit", caption: "super() Method Override" },
  l3h06: { template: "module_math_lab", mode: "sqrt_dist", caption: "math.hypot Vector Gauge" },
  l3h07: { template: "module_math_lab", mode: "sqrt_dist", caption: "Point Distance Method" },
  l3h08: { template: "module_math_lab", mode: "random_pick", caption: "No-Repeat Random Draw" },
  l3h09: { template: "module_math_lab", mode: "rect_widget", caption: "MovingBox Subclass Rect" },

  // AI 1 Normal (Meetings 1-8)
  ai1n01: { template: "logic_switch_gate", mode: "ai_rule", caption: "ML Ripeness Rule Classifier" },
  ai1n02: { template: "list_conveyor", mode: "split", caption: "80/20 Train/Test Split" },
  ai1n03: { template: "oop_spawn_pad", mode: "class_init", caption: "Robot Class Blueprint" },
  ai1n04: { template: "oop_spawn_pad", mode: "inherit", caption: "DroneBot super() Inheritance" },
  ai1n05: { template: "pixel_matrix_stage", mode: "ttt", caption: "NumPy 3x3 Game Grid" },
  ai1n06: { template: "pixel_matrix_stage", mode: "ttt", caption: "Tic-Tac-Toe Row/Col Judge" },
  ai1n07: { template: "opencv_studio_stage", mode: "crop", caption: "OpenCV Crop & Resize", camMode: "blur" },
  ai1n08: { template: "opencv_studio_stage", mode: "blur", caption: "Blur & Circular Mask", camMode: "blur" },
  ai1n09: { template: "opencv_studio_stage", mode: "canny", caption: "Grayscale & Canny Edges", camMode: "canny" },
  ai1n10: { template: "opencv_studio_stage", mode: "cartoon", caption: "Color Mask & Cartoonizer", camMode: "cartoon" },
  ai1n11: { template: "detector_tracker_stage", mode: "face", caption: "Caffe Face Detection", camMode: "face_detect" },
  ai1n12: { template: "detector_tracker_stage", mode: "face", caption: "Video Stream Face Counter", camMode: "face_detect" },
  ai1n13: { template: "detector_tracker_stage", mode: "ssd", caption: "MobileNetSSD Detector", camMode: "ssd" },
  ai1n14: { template: "detector_tracker_stage", mode: "ssd", caption: "Video SSD Object Tally", camMode: "ssd" },
  ai1n15: { template: "opencv_studio_stage", mode: "portrait", caption: "Portrait Vision Review", camMode: "face_detect" },
  ai1n16: { template: "detector_tracker_stage", mode: "ssd", caption: "SmartCamera Exam", camMode: "ssd" },

  // AI 1 Hard (Meetings 1-8)
  ai1h01: { template: "logic_switch_gate", mode: "accuracy", caption: "Model Accuracy Scorer" },
  ai1h02: { template: "energy_telemetry", mode: "scale", caption: "Zero-Safe MinMax Scaler" },
  ai1h03: { template: "oop_spawn_pad", mode: "battle", caption: "OOP Character Combat" },
  ai1h04: { template: "oop_spawn_pad", mode: "inherit", caption: "Polymorphic Entity Turn" },
  ai1h05: { template: "pixel_matrix_stage", mode: "tensor", caption: "3D BGR-to-RGB Tensor" },
  ai1h06: { template: "pixel_matrix_stage", mode: "ttt", caption: "Full NumPy Tic-Tac-Toe" },
  ai1h07: { template: "opencv_studio_stage", mode: "augment", caption: "Bounds-Safe Augmenter", camMode: "cartoon" },
  ai1h08: { template: "opencv_studio_stage", mode: "blur", caption: "Pure-NumPy 3x3 Box Blur", camMode: "blur" },
  ai1h09: { template: "opencv_studio_stage", mode: "canny", caption: "Luminosity & Contours", camMode: "canny" },
  ai1h10: { template: "opencv_studio_stage", mode: "cartoon", caption: "Color Quantizer Cartoon", camMode: "cartoon" },
  ai1h11: { template: "detector_tracker_stage", mode: "nms", caption: "IoU & Non-Max Suppression", camMode: "face_detect" },
  ai1h12: { template: "detector_tracker_stage", mode: "face", caption: "VideoFaceMonitor Class", camMode: "face_detect" },
  ai1h13: { template: "detector_tracker_stage", mode: "ssd", caption: "Top-K Per-Class SSD", camMode: "ssd" },
  ai1h14: { template: "detector_tracker_stage", mode: "roi", caption: "Zone Intrusion ROI", camMode: "ssd" },
  ai1h15: { template: "opencv_studio_stage", mode: "cartoon", caption: "Portrait-Focus Cartoon", camMode: "cartoon" },
  ai1h16: { template: "detector_tracker_stage", mode: "ssd", caption: "AIInspector Hard Exam", camMode: "ssd" },

  // AI 2 Normal (Meetings 9-16)
  ai2n01: { template: "detector_tracker_stage", mode: "contour", caption: "Threshold & Contours", camMode: "tracker" },
  ai2n02: { template: "module_math_lab", mode: "sqrt_dist", caption: "Centroid & Euclidean Dist" },
  ai2n03: { template: "detector_tracker_stage", mode: "tracker", caption: "EuclideanDistTracker", camMode: "tracker" },
  ai2n04: { template: "detector_tracker_stage", mode: "tracker", caption: "Tracking ID Markers", camMode: "tracker" },
  ai2n05: { template: "mediapipe_ar_stage", mode: "hand", caption: "MediaPipe Hand Landmark", camMode: "hand_painter" },
  ai2n06: { template: "mediapipe_ar_stage", mode: "hand", caption: "enumerate() Hand Positions", camMode: "hand_painter" },
  ai2n07: { template: "mediapipe_ar_stage", mode: "painter", caption: "Virtual Painter Modes", camMode: "hand_painter" },
  ai2n08: { template: "opencv_studio_stage", mode: "mask", caption: "Video Frame Masking", camMode: "hand_painter" },
  ai2n09: { template: "mediapipe_ar_stage", mode: "pig", caption: "Pig Nose Landmarks", camMode: "face_mesh_pig" },
  ai2n10: { template: "mediapipe_ar_stage", mode: "pig", caption: "Pig Nose Overlay Mask", camMode: "face_mesh_pig" },
  ai2n11: { template: "mediapipe_ar_stage", mode: "face_mesh", caption: "FaceMeshDetector Class", camMode: "face_mesh_dragon" },
  ai2n12: { template: "mediapipe_ar_stage", mode: "dragon", caption: "Dragon Mask Anchor", camMode: "face_mesh_dragon" },
  ai2n13: { template: "mediapipe_ar_stage", mode: "dragon", caption: "Mouth & Eye Openness", camMode: "face_mesh_dragon" },
  ai2n14: { template: "mediapipe_ar_stage", mode: "dragon", caption: "Dragon Fire Masking", camMode: "face_mesh_dragon" },
  ai2n15: { template: "mediapipe_ar_stage", mode: "dragon", caption: "Gesture Filter Switch", camMode: "face_mesh_dragon" },
  ai2n16: { template: "mediapipe_ar_stage", mode: "dragon", caption: "ARFilterStudio Exam", camMode: "face_mesh_dragon" },

  // AI 2 Hard (Meetings 9-16)
  ai2h01: { template: "detector_tracker_stage", mode: "contour", caption: "Motion Diff & Aspect", camMode: "tracker" },
  ai2h02: { template: "module_math_lab", mode: "sqrt_dist", caption: "1-to-1 Centroid Matcher" },
  ai2h03: { template: "detector_tracker_stage", mode: "tracker", caption: "Trail & Expiry Tracker", camMode: "tracker" },
  ai2h04: { template: "detector_tracker_stage", mode: "tracker", caption: "Anti-Double-Count Traffic", camMode: "tracker" },
  ai2h05: { template: "mediapipe_ar_stage", mode: "hand", caption: "HandDetector OOP Class", camMode: "hand_painter" },
  ai2h06: { template: "mediapipe_ar_stage", mode: "hand", caption: "Left/Right 5-Finger Check", camMode: "hand_painter" },
  ai2h07: { template: "mediapipe_ar_stage", mode: "painter", caption: "Stateful VirtualPainter", camMode: "hand_painter" },
  ai2h08: { template: "opencv_studio_stage", mode: "mask", caption: "Alpha-Masked Blend", camMode: "hand_painter" },
  ai2h09: { template: "mediapipe_ar_stage", mode: "face_mesh", caption: "Eye Distance & Tilt", camMode: "face_mesh_pig" },
  ai2h10: { template: "mediapipe_ar_stage", mode: "pig", caption: "Edge-Safe Pig Nose", camMode: "face_mesh_pig" },
  ai2h11: { template: "mediapipe_ar_stage", mode: "face_mesh", caption: "4-Zone Facial Partition", camMode: "face_mesh_dragon" },
  ai2h12: { template: "mediapipe_ar_stage", mode: "dragon", caption: "Multi-Face Dragon Engine", camMode: "face_mesh_dragon" },
  ai2h13: { template: "mediapipe_ar_stage", mode: "dragon", caption: "Scale-Free Mouth & Eye", camMode: "face_mesh_dragon" },
  ai2h14: { template: "mediapipe_ar_stage", mode: "dragon", caption: "Dragon Fire Streak", camMode: "face_mesh_dragon" },
  ai2h15: { template: "detector_tracker_stage", mode: "tracker", caption: "Pinch-Lock Tracker", camMode: "hand_painter" },
  ai2h16: { template: "mediapipe_ar_stage", mode: "dragon", caption: "AIVisionDirector Boss", camMode: "face_mesh_dragon" },
};

function resolveQuestStageSpec(quest) {
  if (!quest) return { template: "gate_marquee", mode: "default", caption: "Stage Ready" };
  const id = String(quest.id || "");
  if (QUEST_STAGE_MAP[id]) return QUEST_STAGE_MAP[id];
  if (id.startsWith("l3")) return { template: "oop_gui_arena", mode: id.slice(0, 3), caption: quest.title || "OOP GUI Arena" };
  const topic = String(quest.topic || "").toLowerCase();
  if (topic.includes("class") || topic.includes("oop")) return { template: "oop_spawn_pad", mode: "class_init", caption: quest.title };
  if (topic.includes("def") || topic.includes("function")) return { template: "function_machine", mode: "param1", caption: quest.title };
  if (topic.includes("nested")) return { template: "matrix_grid_scanner", mode: "lockers", caption: quest.title };
  return { template: "logic_switch_gate", mode: "threshold", caption: quest.title || "Task Stage" };
}

export class TaskStageVisualizer {
  constructor(canvas, labelsContainer, statusEl) {
    this.canvas = canvas;
    this.ctx = canvas.getContext("2d");
    this.ctx.imageSmoothingEnabled = false;
    this.labelsEl = labelsContainer;
    this.statusEl = statusEl;

    this.quest = null;
    this.spec = { template: "gate_marquee", mode: "default", caption: "School Gate" };
    this.rafId = null;
    this.lastTs = 0;
    this._animToken = 0;

    this.phase = "before"; // 'before' | 'running' | 'success' | 'fail'
    this.stepIdx = 0;
    this.stepTotal = 4;
    this.progressP = 0;
    this.cobeX = 36;
    this.cobeExpr = 0;
    this.cobeShake = 0;
    this.gateOpen = 0;
    this.targetGateOpen = 0;
    this.batteryPct = 50;
    this.marqueeText = "";
    this.lastOutput = "";
    this.activeBranch = -1; // 0=top/left, 1=mid, 2=bot/right
    this.activeKey = -1;
    this.shownItems = [];
    this.litCount = 0;
    this.activeMatrixCells = 0;
    this.machineSpin = 0;
    this.wheelAngle = 0;
    this.oopOverlay = null;
    this.aiPayload = {};
    this.camPaused = false;
    this.particles = [];
    this.shockwaves = [];
    this.flyingItems = [];
    this.labels = [];
  }

  setCamPaused(paused) {
    this.camPaused = Boolean(paused);
  }

  getCameraMode() {
    return (this.spec && this.spec.camMode) || null;
  }

  setStatus(kind, text) {
    if (!this.statusEl) return;
    this.statusEl.className = `task-status-bar ${kind}`;
    this.statusEl.textContent = text;
  }

  setQuest(quest) {
    this._animToken += 1;
    this.quest = quest;
    this.spec = resolveQuestStageSpec(quest);
    this.phase = "before";
    this.stepIdx = 0;
    this.stepTotal = 4;
    this.progressP = 0;
    this.cobeX = this.spec.template === "stepping_track" ? 42 : 34;
    this.cobeExpr = 0;
    this.cobeShake = 0;
    this.gateOpen = 0;
    this.targetGateOpen = 0;
    this.batteryPct = this.spec.mode === "drain" ? 90 : this.spec.mode === "charge" ? 20 : 50;
    this.marqueeText = "";
    this.lastOutput = "";
    this.activeBranch = -1;
    this.activeKey = -1;
    this.shownItems = this._defaultItemsForQuest();
    this.litCount = 0;
    this.activeMatrixCells = 0;
    this.machineSpin = 0;
    this.wheelAngle = 0;
    this.oopOverlay = null;
    this.aiPayload = {};
    this.particles = [];
    this.shockwaves = [];
    this.flyingItems = [];

    this._initTemplateLabels();
    this.setStatus("info", "Write Python on the left, then click Run.");
    this.start();
  }

  _defaultItemsForQuest() {
    const id = String((this.quest && this.quest.id) || "");
    if (id === "q05") return [];
    if (id === "q06") return ["bread", "chips", "tea"];
    if (id === "q07") return ["pencil", "eraser", "ruler"];
    if (id === "q08" || id === "h06" || id === "h07" || id === "h08") return ["coin", "coin", "coin", "coin"];
    if (id === "q10") return ["star", "robot", "star", "bolt"];
    if (id === "q13") return ["bread", "milk", "sticker", "book"];
    return [];
  }

  _initTemplateLabels() {
    const tpl = this.spec.template;
    const id = String((this.quest && this.quest.id) || "");
    if (tpl === "gate_marquee") {
      this.labels = [
        { xPct: 50, yPct: 16, text: "Gate: Locked", tone: "neutral" },
        { xPct: 50, yPct: 34, text: 'print("...")', tone: "amber" },
      ];
    } else if (tpl === "wallet_inspect") {
      this.labels = [
        { xPct: 28, yPct: 24, text: 'name = "Cobe"', tone: "cyan" },
        { xPct: 72, yPct: 24, text: "coins = ?", tone: "amber" },
      ];
    } else if (tpl === "bakery_checkout") {
      this.labels = [
        { xPct: 26, yPct: 22, text: "Cash / Price", tone: "amber" },
        { xPct: 50, yPct: 40, text: "Total: ?", tone: "neutral" },
        { xPct: 76, yPct: 22, text: "Order", tone: "pink" },
      ];
    } else if (tpl === "energy_telemetry") {
      this.labels = [
        { xPct: 50, yPct: 18, text: `Battery: ${this.batteryPct}%`, tone: "cyan" },
      ];
    } else if (tpl === "list_conveyor") {
      this.labels = [
        { xPct: 50, yPct: 18, text: this.shownItems.length ? `[ ${this.shownItems.join(", ")} ]` : "[ slot_0, slot_1, slot_2 ]", tone: "neutral" },
      ];
    } else if (tpl === "tuple_vault") {
      this.labels = [
        { xPct: 50, yPct: 18, text: "Vault PIN: ( 4, 8, 2 )", tone: "cyan" },
      ];
    } else if (tpl === "set_filter_funnel") {
      this.labels = [
        { xPct: 50, yPct: 16, text: "Set Filter: Unique Only", tone: "amber" },
      ];
    } else if (tpl === "dict_menu_board") {
      this.labels = [
        { xPct: 50, yPct: 16, text: 'Lookup: menu["onigiri"]', tone: "cyan" },
      ];
    } else if (tpl === "stepping_track") {
      this.labels = [
        { xPct: 50, yPct: 16, text: "Track: Ready", tone: "neutral" },
      ];
    } else if (tpl === "logic_switch_gate") {
      this.labels = [
        { xPct: 50, yPct: 16, text: "Branch Check: ?", tone: "amber" },
      ];
    } else if (tpl === "conveyor_filter_guard") {
      this.labels = [
        { xPct: 50, yPct: 16, text: id.includes("11") || id === "l2n02" ? "Guard: break / continue" : "Conveyor: Waiting", tone: "amber" },
      ];
    } else if (tpl === "matrix_grid_scanner") {
      this.labels = [
        { xPct: 50, yPct: 14, text: "2D LED Matrix Grid", tone: "cyan" },
      ];
    } else if (tpl === "function_machine") {
      this.labels = [
        { xPct: 22, yPct: 24, text: "Input ->", tone: "amber" },
        { xPct: 50, yPct: 16, text: "def fn(...)", tone: "cyan" },
        { xPct: 78, yPct: 24, text: "-> return ?", tone: "neutral" },
      ];
    } else if (tpl === "oop_spawn_pad") {
      this.labels = [
        { xPct: 50, yPct: 14, text: "class Blueprint -> Pad", tone: "cyan" },
      ];
    } else if (tpl === "module_math_lab") {
      this.labels = [
        { xPct: 50, yPct: 14, text: this.spec.caption || "Module Lab", tone: "cyan" },
      ];
    } else if (tpl === "pixel_matrix_stage" || tpl === "opencv_studio_stage" || tpl === "detector_tracker_stage" || tpl === "mediapipe_ar_stage") {
      this.labels = [
        { xPct: 50, yPct: 12, text: this.spec.caption || "AI Vision Lab", tone: "cyan" },
      ];
    } else {
      this.labels = [
        { xPct: 50, yPct: 14, text: this.spec.caption || "OOP GUI Canvas", tone: "cyan" },
      ];
    }
    this._renderDomLabels();
  }

  _renderDomLabels() {
    if (!this.labelsEl) return;
    this.labelsEl.innerHTML = "";
    for (const lbl of this.labels) {
      const span = document.createElement("span");
      span.className = `stage-chip tone-${lbl.tone || "neutral"}`;
      span.style.left = `${lbl.xPct}%`;
      span.style.top = `${lbl.yPct}%`;
      span.textContent = lbl.text;
      this.labelsEl.appendChild(span);
    }
  }

  setRunning() {
    this._animToken += 1;
    this.phase = "running";
    this.cobeExpr = 2;
    this.machineSpin = 1;
    this.setStatus("info", "Running Python code...");
  }

  async _wait(ms, token) {
    await new Promise((r) => setTimeout(r, ms));
    return token === this._animToken;
  }

  async playResult(msg) {
    if (!msg) return;
    const token = ++this._animToken;
    const outLines = String(msg.stdout || "")
      .split("\n")
      .map((s) => s.trim())
      .filter(Boolean);
    const outSummary = outLines.slice(-1)[0] || "OK";
    this.lastOutput = outSummary;

    if (!msg.passed) {
      this.phase = "fail";
      this.cobeExpr = 1;
      this.machineSpin = 0;
      this.setStatus("error", msg.feedback || "Not quite yet - check output and fix your code.");
      this.labels = [
        { xPct: 50, yPct: 16, text: `Check: ${msg.feedback || "Error"}`.slice(0, 38), tone: "pink" },
      ];
      this._renderDomLabels();
      this._burst(140, 92, "#ef4444");
      for (const off of [-3, 3, -2, 2, 0]) {
        this.cobeShake = off;
        if (!(await this._wait(60, token))) return;
      }
      this.cobeShake = 0;
      return;
    }

    this.phase = "running";
    this.cobeExpr = 3;
    this.machineSpin = 1;
    const vd = msg.visual_data || {};
    const tpl = this.spec.template;
    this.setStatus("success", `${msg.feedback} (+${msg.xp_awarded || 0} XP)`);

    if (tpl === "gate_marquee") {
      const targetTxt = outSummary.slice(0, 18);
      for (let i = 1; i <= targetTxt.length; i += Math.max(1, Math.ceil(targetTxt.length / 5))) {
        this.marqueeText = targetTxt.slice(0, i);
        this.labels = [
          { xPct: 50, yPct: 16, text: "Gate: Unlocking...", tone: "amber" },
          { xPct: 50, yPct: 34, text: this.marqueeText, tone: "cyan" },
        ];
        this._renderDomLabels();
        if (!(await this._wait(75, token))) return;
      }
      this.marqueeText = targetTxt;
      this.targetGateOpen = 1;
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 16, text: "Gate: Unlocked!", tone: "green" },
        { xPct: 50, yPct: 34, text: targetTxt, tone: "amber" },
      ];
      this._renderDomLabels();
      this._burst(140, 96, "#4ade80");
    } else if (tpl === "wallet_inspect") {
      this.flyingItems = [{ x: 140, y: 110, tx: 204, ty: 94, item: "coin", p: 0 }];
      this.phase = "success";
      this.labels = [
        { xPct: 28, yPct: 22, text: outLines[0] || "Cobe", tone: "cyan" },
        { xPct: 72, yPct: 22, text: `Coins: ${outSummary}`.slice(0, 20), tone: "green" },
      ];
      this._renderDomLabels();
      this._burst(194, 100, "#facc15");
    } else if (tpl === "bakery_checkout") {
      this.flyingItems = [{ x: 56, y: 112, tx: 142, ty: 98, item: "coin", p: 0 }];
      if (!(await this._wait(180, token))) return;
      this.flyingItems = [{ x: 142, y: 98, tx: 222, ty: 114, item: vd.carrying_item || "melon_bread", p: 0 }];
      this.phase = "success";
      const leftVal = typeof vd.coins === "number" ? vd.coins : outSummary;
      this.labels = [
        { xPct: 24, yPct: 22, text: `Balance: ${leftVal}`.slice(0, 18), tone: "amber" },
        { xPct: 50, yPct: 40, text: `Paid -> ${outSummary}`.slice(0, 22), tone: "green" },
        { xPct: 76, yPct: 22, text: vd.carrying_item ? `+1 ${vd.carrying_item.replaceAll("_", " ")}` : "Order OK!", tone: "pink" },
      ];
      this._renderDomLabels();
      this._burst(142, 98, "#facc15");
    } else if (tpl === "energy_telemetry") {
      const steps = Array.isArray(vd.battery_steps) && vd.battery_steps.length
        ? vd.battery_steps
        : this.spec.mode === "drain"
          ? [70, 50, 30]
          : [100];
      for (const val of steps) {
        this.batteryPct = Number(val);
        this.labels = [
          { xPct: 50, yPct: 18, text: `Power: ${this.batteryPct}%`, tone: this.batteryPct >= 80 ? "green" : "cyan" },
          { xPct: 50, yPct: 36, text: outSummary.slice(0, 26), tone: "amber" },
        ];
        this._renderDomLabels();
        this._burst(140, 96, "#38bdf8");
        if (!(await this._wait(150, token))) return;
      }
      this.phase = "success";
    } else if (tpl === "list_conveyor") {
      const items = vd.bag_items || vd.menu_items || vd.coop_items || vd.items || [];
      this.shownItems = items.slice(0, 4);
      for (let i = 0; i < Math.max(1, this.shownItems.length); i += 1) {
        this.activeKey = i;
        this._burst(88 + i * 32, 108, "#facc15");
        if (!(await this._wait(110, token))) return;
      }
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 18, text: (this.shownItems.length ? `[ ${this.shownItems.join(", ")} ]` : `Result: ${outSummary}`).slice(0, 34), tone: "green" },
      ];
      this._renderDomLabels();
    } else if (tpl === "tuple_vault") {
      for (let i = 0; i < 3; i += 1) {
        this.activeKey = i;
        if (!(await this._wait(110, token))) return;
      }
      this.targetGateOpen = 1;
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 18, text: `Vault PIN[0]: ${outSummary} (Unlocked)`.slice(0, 30), tone: "green" },
      ];
      this._renderDomLabels();
      this._burst(140, 96, "#4ade80");
    } else if (tpl === "set_filter_funnel") {
      this.shownItems = ["star", "robot", "bolt"];
      for (let i = 1; i <= 3; i += 1) {
        this.litCount = i;
        this._burst(140, 114, "#38bdf8");
        if (!(await this._wait(130, token))) return;
      }
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 16, text: `Unique Set Count: ${outSummary}`, tone: "green" },
      ];
      this._renderDomLabels();
    } else if (tpl === "dict_menu_board") {
      this.activeKey = 0;
      this.targetGateOpen = 1;
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 16, text: `menu["onigiri"] -> ${outSummary}`.slice(0, 30), tone: "green" },
      ];
      this._renderDomLabels();
      this._burst(108, 92, "#4ade80");
    } else if (tpl === "stepping_track") {
      const total = Math.min(5, Math.max(1, Number(vd.steps || outLines.length || 4)));
      this.stepTotal = total;
      for (let i = 1; i <= total; i += 1) {
        this.litCount = i;
        this.cobeX = 48 + i * 28;
        const lbl = outLines[i - 1] || `Step ${i}`;
        this.labels = [
          { xPct: 50, yPct: 16, text: `Step ${i}/${total}: ${lbl}`.slice(0, 28), tone: i === total ? "green" : "cyan" },
        ];
        this._renderDomLabels();
        this._burst(this.cobeX, 118, "#38bdf8");
        if (!(await this._wait(140, token))) return;
      }
      this.phase = "success";
    } else if (tpl === "logic_switch_gate") {
      const low = outSummary.toLowerCase();
      if (low.includes("gold") || low.includes("buy") || low.includes("open") || low.includes("go") || low.includes("bonus")) {
        this.activeBranch = 0;
      } else if (low.includes("silver") || low.includes("pass")) {
        this.activeBranch = 1;
      } else {
        this.activeBranch = 2;
      }
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 16, text: `Branch Taken -> ${outSummary}`.slice(0, 30), tone: "green" },
      ];
      this._renderDomLabels();
      this._burst(214, 72 + this.activeBranch * 26, "#4ade80");
    } else if (tpl === "conveyor_filter_guard") {
      for (let i = 1; i <= 4; i += 1) {
        this.litCount = i;
        this.activeKey = i - 1;
        this._burst(78 + (i - 1) * 34, 102, "#facc15");
        if (!(await this._wait(115, token))) return;
      }
      this.targetGateOpen = 1;
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 16, text: `Result: ${outLines.join(", ")}`.slice(0, 34), tone: "green" },
      ];
      this._renderDomLabels();
    } else if (tpl === "matrix_grid_scanner") {
      for (let i = 1; i <= 9; i += 1) {
        this.activeMatrixCells = i;
        if (!(await this._wait(55, token))) return;
      }
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 14, text: `Grid Out: ${outLines.join(" | ")}`.slice(0, 34), tone: "green" },
      ];
      this._renderDomLabels();
      this._burst(140, 88, "#38bdf8");
    } else if (tpl === "function_machine") {
      this.flyingItems = [{ x: 64, y: 54, tx: 136, ty: 88, item: "bolt", p: 0 }];
      if (!(await this._wait(180, token))) return;
      this.flyingItems = [{ x: 144, y: 92, tx: 224, ty: 92, item: "coin", p: 0 }];
      this.phase = "success";
      this.machineSpin = 0;
      this.labels = [
        { xPct: 22, yPct: 24, text: "Args In", tone: "amber" },
        { xPct: 50, yPct: 14, text: "def Executed", tone: "green" },
        { xPct: 78, yPct: 24, text: `return ${outSummary}`.slice(0, 20), tone: "cyan" },
      ];
      this._renderDomLabels();
      this._burst(214, 92, "#4ade80");
    } else if (tpl === "oop_spawn_pad") {
      this.litCount = 1;
      if (!(await this._wait(130, token))) return;
      this.litCount = 2;
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 14, text: `Instance State: ${outSummary}`.slice(0, 32), tone: "green" },
      ];
      this._renderDomLabels();
      this._burst(140, 96, "#38bdf8");
    } else if (tpl === "module_math_lab") {
      for (let i = 1; i <= 4; i += 1) {
        this.wheelAngle += 1.4;
        this.litCount = i;
        if (!(await this._wait(85, token))) return;
      }
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 14, text: `Computed: ${outSummary}`.slice(0, 32), tone: "green" },
      ];
      this._renderDomLabels();
      this._burst(140, 92, "#4ade80");
    } else if (tpl === "pixel_matrix_stage" || tpl === "opencv_studio_stage" || tpl === "detector_tracker_stage" || tpl === "mediapipe_ar_stage") {
      this.aiPayload = vd || {};
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 12, text: `${this.spec.caption}: ${outSummary}`.slice(0, 34), tone: "green" },
      ];
      this._renderDomLabels();
      this._burst(140, 88, "#38bdf8");
    } else {
      this.oopOverlay = vd.oop_overlay || null;
      this.phase = "success";
      this.labels = [
        { xPct: 50, yPct: 14, text: ((this.oopOverlay && this.oopOverlay.banner) || `Output: ${outSummary}`).slice(0, 34), tone: "green" },
      ];
      this._renderDomLabels();
      this._burst(140, 88, "#38bdf8");
    }
  }

  _burst(cx, cy, col) {
    this.shockwaves.push({ x: cx, y: cy, r: 4, alpha: 1, col });
    for (let i = 0; i < 12; i += 1) {
      const ang = (Math.PI * 2 * i) / 12;
      this.particles.push({
        x: cx,
        y: cy,
        vx: Math.cos(ang) * 1.15,
        vy: Math.sin(ang) * 1.15 - 0.55,
        life: 1,
        col,
      });
    }
  }

  start() {
    if (this.rafId !== null) return;
    const tick = (ts) => {
      const dt = this.lastTs ? Math.min(0.05, (ts - this.lastTs) / 1000) : 0.016;
      this.lastTs = ts;
      this._update(dt);
      this._render(ts / 1000);
      this.rafId = requestAnimationFrame(tick);
    };
    this.rafId = requestAnimationFrame(tick);
  }

  stop() {
    this._animToken += 1;
    if (this.rafId !== null) {
      cancelAnimationFrame(this.rafId);
      this.rafId = null;
    }
  }

  _update(dt) {
    this.gateOpen += (this.targetGateOpen - this.gateOpen) * Math.min(1, dt * 6);
    if (this.machineSpin > 0) this.wheelAngle += dt * 4;
    this.flyingItems = this.flyingItems
      .map((fi) => ({ ...fi, p: fi.p + dt * 2.6 }))
      .filter((fi) => fi.p < 1);
    this.particles = this.particles
      .map((p) => ({ ...p, x: p.x + p.vx, y: p.y + p.vy, vy: p.vy + 0.04, life: p.life - 0.025 }))
      .filter((p) => p.life > 0);
    this.shockwaves = this.shockwaves
      .map((sw) => ({ ...sw, r: sw.r + 1.4, alpha: sw.alpha - 0.03 }))
      .filter((sw) => sw.alpha > 0);
  }

  _drawCozyBackdrop(c, t) {
    px(c, 0, 0, STAGE_W, 124, "#8fd3f4");
    px(c, 0, 96, STAGE_W, 28, "#b2e2f7");
    circle(c, 248, 26, 11, "#facc15");
    circle(c, 248, 26, 7, "#fef08a");
    const clX = 48 + Math.round(Math.sin(t * 0.35) * 16);
    circle(c, clX, 24, 7, "#faf6f0");
    circle(c, clX + 8, 26, 5, "#faf6f0");
    circle(c, clX - 7, 27, 5, "#faf6f0");

    px(c, 0, 124, STAGE_W, 44, PAL.grassBase);
    px(c, 0, 124, STAGE_W, 3, PAL.grassDark);
    for (let gx = 12; gx < STAGE_W - 12; gx += 28) {
      px(c, gx, 134, 3, 1, PAL.grassLight);
      px(c, gx + 10, 148, 3, 1, PAL.grassDark);
    }
  }

  _drawTechBackdrop(c, t) {
    px(c, 0, 0, STAGE_W, STAGE_H, "#132238");
    for (let gx = 0; gx < STAGE_W; gx += 16) px(c, gx, 0, 1, STAGE_H, "#1b3150");
    for (let gy = 0; gy < STAGE_H; gy += 16) px(c, 0, gy, STAGE_W, 1, "#1b3150");
    const pulse = Math.floor(t * 3) % 2 === 0;
    px(c, 8, 8, 4, 4, pulse ? "#4ade80" : "#15803d");
  }

  _drawVisionGrid(c, frameData, ox, oy, drawSize) {
    if (!frameData || !Array.isArray(frameData.rgb) || !frameData.w || !frameData.h) return false;
    const cell = Math.max(2, Math.floor(drawSize / Math.max(frameData.w, frameData.h)));
    const startX = ox + Math.floor((drawSize - frameData.w * cell) / 2);
    const startY = oy + Math.floor((drawSize - frameData.h * cell) / 2);
    for (let y = 0; y < frameData.h; y += 1) {
      for (let x = 0; x < frameData.w; x += 1) {
        const rgb = frameData.rgb[y * frameData.w + x] || [0, 0, 0];
        px(c, startX + x * cell, startY + y * cell, cell, cell, `rgb(${rgb[0]},${rgb[1]},${rgb[2]})`);
      }
    }
    return true;
  }

  _render(t) {
    if (this.camPaused) return;
    const c = this.ctx;
    c.imageSmoothingEnabled = false;
    const tpl = this.spec.template;
    const isFail = this.phase === "fail";
    const isOk = this.phase === "success";

    if (tpl === "pixel_matrix_stage" || tpl === "opencv_studio_stage" || tpl === "detector_tracker_stage" || tpl === "mediapipe_ar_stage") {
      this._drawTechBackdrop(c, t);
      const vd = this.aiPayload || {};
      if (tpl === "pixel_matrix_stage") {
        const mat = Array.isArray(vd.matrix) ? vd.matrix : [[1, 0, -1], [0, 1, 0], [0, 0, 0]];
        const rows = mat.length || 3;
        const cols = (mat[0] && mat[0].length) || 3;
        const cw = Math.min(34, Math.floor(126 / cols));
        const ch = Math.min(30, Math.floor(108 / rows));
        const ox = Math.floor((STAGE_W - cols * cw) / 2);
        const oy = 38;
        box(c, ox - 8, oy - 6, cols * cw + 16, rows * ch + 12, "#0f172a", "#38bdf8");
        const winSet = new Set((vd.win_line || []).map(([r, col]) => `${r},${col}`));
        for (let r = 0; r < rows; r += 1) {
          for (let col = 0; col < cols; col += 1) {
            const val = mat[r][col];
            const sx = ox + col * cw;
            const sy = oy + r * ch;
            const isWin = winSet.has(`${r},${col}`);
            const bg = isWin ? "#22c55e" : val === 1 ? "#1d4ed8" : val === -1 ? "#991b1b" : "#1e293b";
            box(c, sx + 2, sy + 2, cw - 4, ch - 4, bg, "#0f172a");
            if (val === 1) {
              px(c, sx + 8, sy + 7, cw - 16, 2, "#fde047");
              px(c, sx + 8, sy + ch - 9, cw - 16, 2, "#fde047");
            } else if (val === -1) {
              circle(c, sx + Math.floor(cw / 2), sy + Math.floor(ch / 2), 6, "#fca5a5");
            } else if (typeof val === "number" && val > 1) {
              px(c, sx + 6, sy + 6, cw - 12, ch - 12, `rgb(${Math.min(255, val)},180,255)`);
            }
          }
        }
      } else if (tpl === "opencv_studio_stage") {
        box(c, 24, 38, 96, 96, "#0f172a", "#38bdf8");
        box(c, 160, 38, 96, 96, "#0f172a", isOk ? "#4ade80" : "#facc15");
        px(c, 128, 84, 24, 4, "#38bdf8");
        const drewBefore = this._drawVisionGrid(c, vd.before_frame, 32, 46, 80);
        const drewAfter = this._drawVisionGrid(c, vd.after_frame, 168, 46, 80);
        if (!drewBefore) {
          px(c, 40, 54, 64, 64, "#3b82f6");
          px(c, 52, 66, 40, 40, "#22c55e");
          px(c, 68, 82, 8, 8, "#facc15");
        }
        if (!drewAfter) {
          const mode = this.spec.mode;
          if (mode === "canny") {
            box(c, 184, 62, 48, 48, "#0f172a", "#38bdf8");
          } else if (mode === "blur") {
            px(c, 176, 54, 64, 64, "#60a5fa");
            px(c, 188, 66, 40, 40, "#4ade80");
          } else {
            px(c, 176, 54, 64, 64, "#2563eb");
            box(c, 188, 66, 40, 40, "#16a34a", "#0f172a");
          }
        }
      } else if (tpl === "detector_tracker_stage") {
        box(c, 26, 36, 228, 114, "#0f172a", "#38bdf8");
        const fw = vd.frame_w || 100;
        const fh = vd.frame_h || 100;
        if (Array.isArray(vd.roi) && vd.roi.length === 4) {
          const [rx1, ry1, rx2, ry2] = vd.roi;
          c.strokeStyle = "#ef4444";
          c.lineWidth = 2;
          c.strokeRect(32 + (rx1 / fw) * 216, 42 + (ry1 / fh) * 102, ((rx2 - rx1) / fw) * 216, ((ry2 - ry1) / fh) * 102);
        }
        const tracks = Array.isArray(vd.tracks) ? vd.tracks : [];
        if (tracks.length) {
          tracks.forEach((tr, idx) => {
            const col = idx % 2 === 0 ? "#4ade80" : "#facc15";
            const [bx, by, bw, bh] = tr.box || [20, 20, 20, 20];
            c.strokeStyle = col;
            c.lineWidth = 2;
            c.strokeRect(32 + (bx / fw) * 216, 42 + (by / fh) * 102, Math.max(14, (bw / fw) * 216), Math.max(14, (bh / fh) * 102));
            c.fillStyle = col;
            c.font = "bold 9px monospace";
            c.fillText(`ID ${tr.id}`, 34 + (bx / fw) * 216, 40 + (by / fh) * 102);
          });
        } else {
          const boxes = Array.isArray(vd.boxes) && vd.boxes.length
            ? vd.boxes
            : [{ x1: 18, y1: 22, x2: 52, y2: 78, label: this.spec.mode === "ssd" ? "person 92%" : "face 95%" }];
          boxes.forEach((b, idx) => {
            const x = 32 + (b.x1 / fw) * 216;
            const y = 42 + (b.y1 / fh) * 102;
            const w = Math.max(18, ((b.x2 - b.x1) / fw) * 216);
            const h = Math.max(18, ((b.y2 - b.y1) / fh) * 102);
            const col = idx % 2 === 0 ? "#4ade80" : "#38bdf8";
            c.strokeStyle = col;
            c.lineWidth = 2;
            c.strokeRect(x, y, w, h);
            c.fillStyle = col;
            c.font = "bold 9px monospace";
            c.fillText(String(b.label || "obj"), x + 2, Math.max(48, y - 3));
          });
        }
      } else {
        box(c, 30, 36, 220, 114, "#0f172a", "#38bdf8");
        const mode = vd.ar_mode || this.spec.mode;
        if (mode === "hand" || mode === "painter") {
          const fingers = Array.isArray(vd.fingers) ? vd.fingers : [0, 1, 1, 0, 0];
          const palmX = 140;
          const palmY = 122;
          const tips = [[104, 96], [122, 62], [140, 56], [158, 66], [174, 80]];
          tips.forEach(([tx, ty], i) => {
            const up = Boolean(fingers[i]);
            const endY = up ? ty : palmY - 12;
            c.strokeStyle = up ? "#4ade80" : "#64748b";
            c.lineWidth = 3;
            c.beginPath();
            c.moveTo(palmX, palmY);
            c.lineTo(tx, endY);
            c.stroke();
            circle(c, tx, endY, 4, up ? "#fde047" : "#94a3b8");
          });
          if (mode === "painter") {
            px(c, 42, 42, 48, 12, "#f472b6");
            px(c, 98, 42, 48, 12, "#38bdf8");
            px(c, 154, 42, 48, 12, "#4ade80");
          }
        } else {
          c.strokeStyle = "#38bdf8";
          c.lineWidth = 2;
          c.strokeRect(102, 48, 76, 88);
          px(c, 116, 72, 14, 6, "#fde047");
          px(c, 150, 72, 14, 6, "#fde047");
          if (mode === "pig") {
            circle(c, 140, 96, 12, "#f9a8d4");
            px(c, 134, 94, 4, 5, "#831843");
            px(c, 142, 94, 4, 5, "#831843");
          } else {
            const open = Boolean(vd.mouth_open) || isOk || Math.sin(t * 3) > 0.2;
            box(c, 122, 108, 36, open ? 14 : 5, open ? "#7f1d1d" : "#475569", "#f87171");
            if (open && mode === "dragon") {
              circle(c, 140, 128, 11, "#f97316");
              circle(c, 140, 132, 6, "#fef08a");
            }
          }
        }
      }
      this._drawFx(c);
      return;
    }

    if (tpl === "matrix_grid_scanner" || tpl === "oop_spawn_pad" || tpl === "module_math_lab" || tpl === "oop_gui_arena") {
      this._drawTechBackdrop(c, t);
      if (tpl === "matrix_grid_scanner") {
        // 4x4 illuminated pixel LED matrix
        box(c, 84, 40, 112, 100, "#0f172a", "#38bdf8");
        for (let r = 0; r < 3; r += 1) {
          for (let col = 0; col < 3; col += 1) {
            const idx = r * 3 + col;
            const lit = idx < this.activeMatrixCells;
            const sx = 98 + col * 30;
            const sy = 52 + r * 28;
            box(c, sx, sy, 22, 20, lit ? "#38bdf8" : "#1e293b", "#0f172a");
            if (lit) px(c, sx + 4, sy + 4, 14, 12, isOk ? "#4ade80" : "#fde047");
          }
        }
      } else if (tpl === "oop_spawn_pad") {
        // Blueprint Holo-table + 2 Spawn Pads
        box(c, 28, 108, 72, 28, "#1e293b", "#38bdf8");
        box(c, 180, 108, 72, 28, "#1e293b", "#38bdf8");
        if (this.litCount >= 1) {
          drawCodeCobe(c, 64, 116, { facing: "right", dir: "right", walkFrame: 0, expr: this.cobeExpr, t });
        }
        if (this.litCount >= 2) {
          drawCodeCobe(c, 216, 116, { facing: "left", dir: "left", walkFrame: 0, expr: 3, t: t + 1.2 });
        }
        if (isOk) {
          px(c, 104, 102, 72, 2, "#4ade80");
        }
      } else if (tpl === "module_math_lab") {
        box(c, 34, 44, 212, 104, "#0f172a", "#38bdf8");
        // Vector line / gauge / gacha wheel
        px(c, 58, 122, 160, 2, "#475569");
        px(c, 58, 56, 2, 66, "#475569");
        if (this.spec.mode === "random_pick") {
          circle(c, 140, 96, 28, "#1e3a8a");
          circle(c, 140, 96, 22, "#38bdf8");
          const pxDot = Math.round(140 + Math.cos(this.wheelAngle) * 16);
          const pyDot = Math.round(96 + Math.sin(this.wheelAngle) * 16);
          c.save();
          c.strokeStyle = "#facc15";
          c.lineWidth = 2;
          c.beginPath();
          c.moveTo(140, 96);
          c.lineTo(pxDot, pyDot);
          c.stroke();
          c.restore();
          circle(c, pxDot, pyDot, 4, "#f472b6");
        } else {
          // Vector triangle & plotted endpoints
          circle(c, 74, 114, 5, "#facc15");
          circle(c, 198, 68, 5, isOk ? "#4ade80" : "#38bdf8");
          px(c, 74, 113, 124, 2, "#38bdf8");
          px(c, 197, 68, 2, 46, "#4ade80");
        }
      } else {
        // oop_gui_arena
        if (this.oopOverlay) {
          const sx = STAGE_W / 480;
          const sy = STAGE_H / 270;
          for (const r of this.oopOverlay.rects || []) {
            const rx = Math.round((r.x || 0) * sx);
            const ry = Math.round((r.y || 0) * sy);
            const rw = Math.max(12, Math.round((r.w || 40) * sx));
            const rh = Math.max(12, Math.round((r.h || 30) * sy));
            c.fillStyle = "rgba(56, 189, 248, 0.24)";
            c.fillRect(rx, ry, rw, rh);
            c.strokeStyle = r.color || "#38bdf8";
            c.lineWidth = 2;
            c.strokeRect(rx, ry, rw, rh);
          }
          for (const clk of this.oopOverlay.clicks || []) {
            const cx = Math.round((clk.x || 0) * sx);
            const cy = Math.round((clk.y || 0) * sy);
            px(c, cx - 4, cy, 9, 1, clk.hit ? "#22c55e" : "#ef4444");
            px(c, cx, cy - 4, 1, 9, clk.hit ? "#22c55e" : "#ef4444");
          }
        } else {
          box(c, 58, 46, 164, 92, "#0f172a", "#38bdf8");
          box(c, 76, 66, 128, 22, "#1e3a8a", "#60a5fa");
          box(c, 102, 98, 76, 22, isFail ? "#ef4444" : "#22c55e", PAL.ink);
        }
      }
      this._drawFx(c);
      return;
    }

    this._drawCozyBackdrop(c, t);

    if (tpl === "gate_marquee") {
      box(c, 114, 70, 10, 56, PAL.wallBrick, PAL.ink);
      box(c, 156, 70, 10, 56, PAL.wallBrick, PAL.ink);
      box(c, 106, 56, 68, 14, "#1e293b", PAL.ink);
      px(c, 108, 58, 64, 10, isFail ? "#7f1d1d" : isOk ? "#14532d" : "#0f172a");
      const leafW = Math.max(3, Math.round(16 * (1 - this.gateOpen)));
      box(c, 124, 74, leafW, 50, "#3b4754", PAL.ink);
      box(c, 156 - leafW, 74, leafW, 50, "#3b4754", PAL.ink);
    } else if (tpl === "wallet_inspect") {
      // Student profile plaque + glass coin jar pedestal
      box(c, 78, 74, 52, 50, "#1e293b", PAL.ink);
      px(c, 81, 77, 46, 44, "#e2e8f0");
      px(c, 85, 83, 16, 16, "#2563eb");
      px(c, 105, 85, 18, 3, PAL.ink);
      px(c, 105, 92, 14, 2, "#64748b");
      box(c, 168, 92, 40, 32, PAL.woodMid, PAL.woodInk);
      box(c, 178, 68, 20, 24, "#bae6fd", PAL.ink);
      drawPixelItem(c, "coin", 183, 76);
    } else if (tpl === "bakery_checkout") {
      box(c, 48, 98, 36, 26, PAL.woodMid, PAL.woodInk);
      box(c, 120, 86, 42, 38, "#334155", PAL.ink);
      px(c, 124, 90, 34, 14, "#0f172a");
      px(c, 126, 94, 24, 4, isFail ? "#ef4444" : "#4ade80");
      box(c, 198, 98, 36, 26, PAL.woodMid, PAL.woodInk);
      drawPixelItem(c, "coin", 61, 104);
      drawPixelItem(c, "melon_bread", 211, 104);
    } else if (tpl === "energy_telemetry") {
      // Wall oscilloscope + diagnostic cable + crystal battery column
      box(c, 58, 92, 46, 32, "#1e293b", PAL.ink);
      px(c, 62, 96, 38, 18, "#0f172a");
      px(c, 66, 104, 28, 2, isFail ? "#ef4444" : "#38bdf8");
      px(c, 104, 108, 24, 2, "#38bdf8");
      box(c, 128, 76, 36, 48, "#1e293b", PAL.ink);
      const fillH = Math.max(2, Math.round((Math.min(100, Math.max(0, this.batteryPct)) / 100) * 38));
      px(c, 132, 120 - fillH, 28, fillH, isFail ? "#ef4444" : this.batteryPct >= 80 ? "#4ade80" : "#38bdf8");
      box(c, 138, 70, 16, 6, "#cbd5e1", PAL.ink);
    } else if (tpl === "list_conveyor") {
      for (let i = 0; i < 4; i += 1) {
        const sx = 76 + i * 32;
        const active = i === this.activeKey;
        box(c, sx, 94, 26, 28, active ? "#facc15" : PAL.woodMid, PAL.woodInk);
        px(c, sx + 2, 96, 22, 24, "#1e293b");
        if (this.shownItems[i]) drawPixelItem(c, this.shownItems[i], sx + 8, 103);
      }
      if (this.activeKey >= 0) {
        const cx = 89 + this.activeKey * 32;
        px(c, cx, 74, 2, 18, "#94a3b8");
        box(c, cx - 4, 88, 10, 4, "#facc15", PAL.ink);
      }
    } else if (tpl === "tuple_vault") {
      box(c, 106, 66, 68, 58, "#334155", PAL.ink);
      px(c, 110, 70, 60, 50, "#475569");
      for (let i = 0; i < 3; i += 1) {
        const dx = 114 + i * 19;
        const hl = this.activeKey === i;
        box(c, dx, 80, 15, 22, hl ? "#38bdf8" : "#0f172a", PAL.ink);
        px(c, dx + 4, 88, 7, 5, isFail ? "#ef4444" : "#facc15");
      }
      if (this.gateOpen > 0.5) drawPixelItem(c, "key", 135, 108);
    } else if (tpl === "set_filter_funnel") {
      box(c, 112, 54, 56, 18, "#64748b", PAL.ink);
      px(c, 122, 72, 36, 10, "#475569");
      px(c, 132, 82, 16, 10, "#334155");
      box(c, 104, 96, 72, 28, PAL.woodMid, PAL.woodInk);
      for (let i = 0; i < Math.min(3, this.litCount); i += 1) {
        drawPixelItem(c, this.shownItems[i] || "star", 114 + i * 20, 104);
      }
    } else if (tpl === "dict_menu_board") {
      box(c, 92, 66, 96, 58, PAL.woodMid, PAL.woodInk);
      for (let i = 0; i < 3; i += 1) {
        const cx = 98 + i * 30;
        const open = this.gateOpen > 0.5 && i === 0;
        box(c, cx, 74, 24, 42, open ? "#0f172a" : "#334155", PAL.ink);
        if (open) drawPixelItem(c, "onigiri", cx + 7, 90);
      }
    } else if (tpl === "stepping_track") {
      for (let i = 0; i < 5; i += 1) {
        const sx = 66 + i * 30;
        const lit = i < this.litCount;
        box(c, sx, 116, 20, 9, lit ? "#38bdf8" : PAL.stoneLight, PAL.ink);
        px(c, sx + 2, 118, 16, 4, lit ? "#fef08a" : PAL.stoneDark);
      }
    } else if (tpl === "logic_switch_gate") {
      // Forked Y-conveyor + sensor lights + 3 destination bins
      box(c, 64, 92, 46, 12, "#475569", PAL.ink);
      px(c, 110, 95, 22, 6, "#facc15");
      for (let b = 0; b < 3; b += 1) {
        const by = 64 + b * 24;
        const chosen = this.activeBranch === b;
        px(c, 132, by + 6, 46, 3, chosen ? "#4ade80" : "#64748b");
        box(c, 178, by, 34, 16, chosen ? "#22c55e" : "#1e293b", PAL.ink);
        if (chosen) px(c, 184, by + 5, 22, 6, "#fef08a");
      }
    } else if (tpl === "conveyor_filter_guard") {
      box(c, 64, 102, 152, 16, "#334155", PAL.ink);
      for (let i = 0; i < 4; i += 1) {
        const cx = 74 + i * 34;
        box(c, cx, 84, 16, 16, this.activeKey === i ? "#facc15" : "#475569", PAL.ink);
      }
      // Red break laser barrier
      px(c, 186, 62, 2, 58, isFail ? "#ef4444" : "#38bdf8");
    } else if (tpl === "function_machine") {
      // Modular Teal def Bot-Assembler chassis
      box(c, 102, 68, 76, 54, PAL.tealMid, PAL.ink);
      px(c, 106, 72, 68, 46, PAL.tealDark);
      // Top parameter funnel + spinning gears + right return chute
      box(c, 126, 54, 28, 14, "#64748b", PAL.ink);
      circle(c, 128, 95, 9, "#facc15");
      circle(c, 152, 95, 7, "#38bdf8");
      const toothA = this.wheelAngle;
      px(c, 128 + Math.round(Math.cos(toothA) * 6), 95 + Math.round(Math.sin(toothA) * 6), 3, 3, PAL.ink);
      px(c, 152 + Math.round(Math.cos(-toothA) * 4), 95 + Math.round(Math.sin(-toothA) * 4), 2, 2, PAL.ink);
      box(c, 178, 86, 26, 16, "#334155", PAL.ink);
      if (isOk) drawPixelItem(c, "coin", 210, 89);
    }

    // Characters: Cobe on left, NPC on right
    drawCodeCobe(c, this.cobeX, 136, {
      facing: "right",
      dir: "right",
      walkFrame: 0,
      expr: this.cobeExpr,
      carryingItem: null,
      shakeOffset: this.cobeShake,
      t,
    });
    const npcMeta = (this.quest && NPC_META[this.quest.npc_id]) || NPC_META.npc_cat_scarf;
    drawCodeNpc(c, { ...npcMeta, x: 244, y: 136 }, t);

    for (const fi of this.flyingItems) {
      const p = Math.min(1, fi.p);
      const fx = fi.x + (fi.tx - fi.x) * p;
      const fy = fi.y - Math.sin(p * Math.PI) * 24;
      drawPixelItem(c, fi.item, fx - 5, fy - 5);
    }

    this._drawFx(c);
  }

  _drawFx(c) {
    for (const sw of this.shockwaves) {
      c.save();
      c.strokeStyle = sw.col || "#38bdf8";
      c.globalAlpha = sw.alpha;
      c.lineWidth = 2;
      c.beginPath();
      c.arc(sw.x, sw.y, sw.r, 0, Math.PI * 2);
      c.stroke();
      c.restore();
    }
    for (const pt of this.particles) {
      c.globalAlpha = Math.max(0, pt.life);
      px(c, pt.x, pt.y, 2, 2, pt.col);
      c.globalAlpha = 1;
    }
  }
}

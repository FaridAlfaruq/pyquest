# PyQuest Level 1 Specification: "Cobe's After-School Quest"

Target audience: Students aged 10–14 learning **100% Pure Python** (Meetings 1–4: Intro & `print()`, Variables, Lists, Data Structures `tuple`/`set`/`dict`, and `for`/`while` Loops).

## Design Principles
1. **100% Pure Python:** Students write standard Python only—no artificial API calls like `cobe.maju()`.
2. **Flexible Variable Names & Personal Values:** Unless a quest specifies a starter list/structure, variable names are free. In Q2–Q3, pocket money and bread prices are also flexible as long as types, arithmetic structure, and non-negative logic hold.
3. **AST + Runtime Anti-Bypass:** Every quest checks both Python syntax structure (`ast`) and execution behavior (`stdout`, `namespace`, or hidden test inputs).
4. **No Double-XP:** Completing an already-solved quest allows replay/experimentation without awarding duplicate XP.
5. **Visual Asset Mapping:** All visual IDs below map to entries in `games/pyquest/assets/processed/manifest.json` (`nearest-neighbor`, `32×32` tiles/icons, `64×64` character frames).

---

## Zona 1 — Gerbang & Halaman Sekolah (Q1–Q4: `print()` & Variables)
- **Scene Assets:** `tile_z1_paving_grid`, `tile_z1_grass_tuft`, `prop_z1_school_gate_closed`, `prop_z1_school_gate_open`, `prop_z1_notice_board`, `prop_z1_trees_pair`, `npc_cat_scarf`, `prop_crystal_pedestal`.

### Q1 — Sapaan Pagi di Gerbang (`print` & `str`)
- **Story:** `npc_cat_scarf` greets Cobe at the school gate. Cobe's AR glasses unlock the gate when he prints a greeting containing `"Cobe"`.
- **Student Task:** Use `print(...)` to output a greeting containing `"Cobe"`.
- **AST Contract:** At least one `ast.Call` to `print`.
- **Runtime Contract:** Non-empty `stdout` containing `"cobe"` (case-insensitive).
- **Visual Feedback:** Gate opens (`school_gate_open`), Cobe plays `wave`, speech bubble shows `stdout`.

### Q2 — Cek Uang Jajan (`str` & `int` Variables)
- **Story:** Before entering school, Cobe records his nickname and today's pocket money (hint suggests `15000`, or the student's own pocket money).
- **Student Task:** Create two variables (free names): one non-empty `str` and one positive `int` (`> 0`), then print both.
- **AST Contract:** At least two `ast.Assign` statements and a `print` call.
- **Runtime Contract:** `namespace` contains at least one non-empty `str` and one `int > 0`; the integer value appears in `stdout`.
- **Visual Feedback:** HUD displays `icon_wallet` and `icon_coin` with the student's pocket money value.

### Q3 — Beli Roti Sebelum Bel (Variable Arithmetic)
- **Story:** Before the bell rings, Cobe buys bread at the gate stall (hint example: pocket money `15000`, bread `4000`, or student's own values).
- **Student Task:** Store pocket money and bread price in variables, subtract using `-`, and `print` the remaining balance.
- **AST Contract:** At least two `ast.Assign` statements and `ast.BinOp` with `ast.Sub` referencing at least one `ast.Name` (blocks hardcoded `print(11000)` or literal-only `15000 - 4000`).
- **Runtime Contract:** Exists a pair `(money, price)` of positive `int` values in `namespace` with `money >= price` whose difference `money - price` appears in `stdout`. If `money < price`, fail gently with a friendly message explaining the money is insufficient.
- **Visual Feedback:** `icon_melon_bread` enters inventory slot; coin HUD updates to remaining balance.

### Q4 — Aktifkan Kristal Gerbang (f-string / Variable Formatting)
- **Story:** The first energy crystal appears on `prop_crystal_pedestal`. Report battery status `100` formatted as `"Energi: 100%"` using a variable.
- **Student Task:** Store `100` in a variable and print `"Energi: 100%"` using an f-string (`JoinedStr`) or string concatenation/conversion referencing that variable.
- **AST Contract:** `ast.Assign` + `print` call containing `ast.Name` (blocks raw literal `print("Energi: 100%")`).
- **Runtime Contract:** `namespace` contains `int == 100`; `stdout.strip()` equals `"Energi: 100%"`.
- **Visual Feedback:** HUD switches `icon_battery_mid` → `icon_battery_full`; Cobe plays `collect`.

---

## Zona 2 — Kantin & Koperasi (Q5–Q8: `list` & List Operations)
- **Scene Assets:** `tile_z2_tile_cream_top`, `tile_z2_checker_top`, `prop_z2_canteen_serving_bar`, `prop_z2_canteen_table_chairs`, `prop_z2_vending_red`, `npc_bunny_ribbon`, `npc_panda_chef`, `npc_raccoon_clerk`.

### Q5 — Isi Tas Sekolah (`list`)
- **Story:** `npc_bunny_ribbon` checks Cobe's school bag before break.
- **Student Task:** Create a `list` containing 3 non-empty string item names (e.g. `["buku", "pensil", "botol"]`) and print it.
- **AST Contract:** Must contain `ast.List`.
- **Runtime Contract:** `namespace` contains a `list` of length `3` where every element is a non-empty `str`; `stdout` is non-empty.
- **Visual Feedback:** Bag HUD displays 3 matching item icons (`icon_notebook_closed`, `icon_pencil`, `icon_water_bottle`, etc.).

### Q6 — Tukar Snack di Kantin (`list` Indexing & Update)
- **Story:** `npc_panda_chef` gives starter list `menu = ["roti", "keripik", "es_teh"]`, but chips sold out! Replace index `1` with `"apel"`.
- **Starter Code:** `menu = ["roti", "keripik", "es_teh"]`
- **AST Contract:** Must contain `ast.Assign` whose target is `ast.Subscript` (blocks rewriting the entire list literal).
- **Runtime Contract:** A `list` of length `3` with index `1 == "apel"`, printed to `stdout`.
- **Visual Feedback:** `icon_snack_chips` swaps to `icon_apple_red` on the canteen counter.

### Q7 — Titipan Koperasi (`.append()` & `.remove()`)
- **Story:** `npc_raccoon_clerk` updates the co-op order list `belanja = ["pensil", "penghapus", "penggaris"]`: add `"buku"` and remove `"penghapus"`.
- **Starter Code:** `belanja = ["pensil", "penghapus", "penggaris"]`
- **AST Contract:** Must contain `ast.Call` to `.append` and `.remove` (`ast.Attribute`).
- **Runtime Contract:** Final list equals `["pensil", "penggaris", "buku"]` and is printed to `stdout`.
- **Visual Feedback:** Co-op counter icons update live; `npc_raccoon_clerk` plays action pose.

### Q8 — Skor Kuis Kantin (`len()` & `sum()`)
- **Story:** Cobe and friends play a quick canteen quiz with scores `[10, 25, 15, 30]`. Print both player count (`len`) and total score (`sum`).
- **Starter Code:** `skor = [10, 25, 15, 30]`
- **AST Contract:** Must contain `ast.Call` to `len` and `sum` (blocks `print(4, 80)`).
- **Runtime Contract:** `stdout` contains `4` and `80`.
- **Visual Feedback:** `icon_coin_stack` & `icon_energy_shield` light up; Cobe plays `collect`.

---

## Zona 3 — Ruang Ekskul & Loker (Q9–Q11: `tuple`, `set`, `dict`)
- **Scene Assets:** `tile_z3_tech_floor_top`, `prop_z3_lockers_4_closed`, `prop_z3_lockers_4_one_open`, `prop_z3_desk_robotics_a`, `npc_fox_cap`.

### Q9 — PIN Loker Robotik (`tuple`)
- **Story:** `npc_fox_cap` guards the robotics locker. Store the immutable PIN `(4, 8, 2)` as a `tuple`, then print its first digit (`4`).
- **AST Contract:** Must contain `ast.Tuple` and `ast.Subscript`.
- **Runtime Contract:** `namespace` contains a `tuple == (4, 8, 2)` (rejects `list`) and `stdout` contains `4`.
- **Visual Feedback:** `prop_z3_lockers_4_closed` swaps to `prop_z3_lockers_4_one_open` + `icon_locker_key`.

### Q10 — Saring Stiker Kembar (`set`)
- **Story:** Deduplicate `stiker = ["bintang", "robot", "bintang", "petir", "robot"]` using a `set`, and print the count of unique stickers (`3`).
- **Starter Code:** `stiker = ["bintang", "robot", "bintang", "petir", "robot"]`
- **AST Contract:** Must contain `ast.Set` or `ast.Call` to `set`.
- **Runtime Contract:** `namespace` contains a `set == {"bintang", "robot", "petir"}` and `stdout` contains `3`.
- **Visual Feedback:** Duplicate icons vanish, leaving `icon_sticker_star`, `icon_sticker_robot`, `icon_sticker_bolt`.

### Q11 — Menu Digital Kantin (`dict`)
- **Story:** Help build a digital price board using a `dict` with at least 3 entries, including `"onigiri": 8000` and `"susu": 5000`, then look up and print `"onigiri"`'s price.
- **AST Contract:** Must contain `ast.Dict` and `ast.Subscript`.
- **Runtime Contract:** `namespace` contains a `dict` with `len >= 3`, `"onigiri": 8000`, `"susu": 5000`; `stdout` contains `8000`.
- **Visual Feedback:** `prop_z2_menu_board_a` displays `icon_onigiri` + price; Cobe plays `collect`.

---

## Zona 4 — Taman & Jalur Pulang (Q12–Q15: `for`, `while`, Boss Level 1)
- **Scene Assets:** `tile_z4_park_path_a`, `tile_z4_wood_bridge`, `prop_z4_street_lamp_tall`, `prop_z4_finish_arch`, all friend NPCs.

### Q12 — Jalan 5 Langkah ke Taman (`for` + `range`)
- **Story:** Each `print()` iteration moves Cobe one tile forward along the park path.
- **Student Task:** Use `for` and `range(...)` to print numbers `1` through `5`, one per line.
- **AST Contract:** Must contain `ast.For` iterating over `range(...)` (blocks 5 manual `print` calls).
- **Runtime Contract:** `stdout` has 5 lines corresponding to `1, 2, 3, 4, 5`.
- **Visual Feedback:** Cobe executes 5 animated `walk` steps across the park tiles.

### Q13 — Cek Oleh-Oleh Satu per Satu (`for` over `list`)
- **Story:** Before crossing `tile_z4_wood_bridge`, iterate through `oleh_oleh = ["roti", "susu", "stiker", "buku"]` and print each item on its own line.
- **Starter Code:** `oleh_oleh = ["roti", "susu", "stiker", "buku"]`
- **AST Contract:** Must contain `ast.For` iterating over `ast.Name` (blocks `print(oleh_oleh)` or hardcoded prints).
- **Hidden Runtime Check:** Re-run code with an injected hidden list (e.g. `["apel", "pensil"]`) to confirm dynamic loop iteration.
- **Visual Feedback:** Cobe crosses the bridge while each item icon pops up per iteration.

### Q14 — Charge Kacamata AR (`while` Loop)
- **Story:** AR battery starts at `20`. Use a `while` loop adding `+20` per iteration until reaching `100`, printing each step (`40`, `60`, `80`, `100`).
- **Starter Code:** `baterai = 20`
- **AST Contract:** Must contain `ast.While` and `ast.AugAssign` or `ast.BinOp` (rejects `for`).
- **Safety Guard:** Iteration cap (e.g., max 200 steps) prevents infinite loops and returns a friendly hint.
- **Runtime Contract:** `stdout` shows strictly increasing steps ending at `100`.
- **Visual Feedback:** Battery icon steps up `icon_battery_low` → `icon_battery_mid` → `icon_battery_full` → `icon_battery_bolt`.

### Q15 — Boss Level 1: Total Poin Gerbang FINISH (`for`/`while` Accumulator)
- **Story:** All friends await at `prop_z4_finish_arch`. Auto-sum is broken—sum `poin = [15, 25, 30, 30]` manually with a loop!
- **Starter Code:** `poin = [15, 25, 30, 30]`
- **AST Contract:** Must contain `ast.For` or `ast.While`; **forbids calling `sum()`**; forbids literal `100` in output/assignment.
- **Hidden Runtime Check:** Re-run with injected hidden list `[10, 20, 5]` and verify output equals `35` in addition to `100` on the starter list.
- **Visual Feedback:** Cobe walks to `finish_arch`, plays `collect` on the final crystal, then triggers `celebrate` alongside all NPC friends.

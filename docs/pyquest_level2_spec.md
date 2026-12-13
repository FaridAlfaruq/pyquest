# PyQuest Level 2 Specification: Conditional Loops, Nested Logic, and Functions

Target curriculum: Students progressing beyond Python basics into **Conditional Loops**, **Nested Conditionals**, **Nested Loops**, **Functions (`def`)**, and **Function Parameters** in **100% Pure Python**.

## Design Principles
1. **Two Modes (`Normal` & `Hard`):** 15 quests in Normal (`l2n01`–`l2n15`) with starter scaffolds and 15 quests in Hard (`l2h01`–`l2h15`) with algorithmic twists and no scaffolds.
2. **Expected Output Always Visible:** Every Level 2 quest (`Normal` and `Hard`) populates `expected_output` so students understand the exact target output format before running code.
3. **Free Function & Variable Names:** For function quests, students can choose any function name; the validator inspects `ast.FunctionDef` and runs isolated multi-argument checks via `call_user_function()`.
4. **Strict Anti-Bypass:**
   - Nested conditional quests require an `ast.If` nested directly inside an `ast.If` (`body` or `orelse`).
   - Nested loop quests require a loop inside another loop's `body` and block shortcuts (`sum()`, `max()`, `sorted()`, `str * int`) where indicated.
   - Function parameter quests execute the extracted `FunctionDef` in an isolated namespace (preventing top-level global leaks) across hidden test cases.

---

## Zone Breakdown (4 Zones × 15 Quests per Mode)

- **Zone 1 — School Gate (`l2n01`–`l2n03` / `l2h01`–`l2h03`):** Conditional Loops (`while`, `for + if + break`, `for + if + continue`).
- **Zone 2 — Canteen & Co-op (`l2n04`–`l2n06` / `l2h04`–`l2h06`):** Nested Conditionals (multi-factor clearance, tiered pricing, multi-constraint validation).
- **Zone 3 — Robotics Club (`l2n07`–`l2n10` / `l2h07`–`l2h10`):** Nested Loops (coordinate pairs, matrix multiplication/patterns, 2D list sums, row maximums, pair comparisons, 2D filtering).
- **Zone 4 — Park & Finish (`l2n11`–`l2n15` / `l2h11`–`l2h15`):** Functions & Parameters (`def`, `print` vs `return`, single/multiple parameters, default parameters, and Level 2 Bosses combining functions with conditional/nested loops).

# PyQuest Level 3 Specification: OOP, Modules, GUI/Canvas OOP & Final Exam

Condenses **Meetings 9–16** into **20 progressive quests** per mode (`Normal` `l3n01`–`l3n20` and `Hard` `l3h01`–`l3h20`) unified by **Object-Oriented Programming (OOP)**.

## Technical Architecture
- **Pyodide Compatibility:** Desktop TKinter (`tkinter` / `.mainloop()`) cannot execute in browser WebAssembly. Meetings 11–14 are taught via pure-Python OOP widget, coordinate, and event classes plus `pyquest_ui.py` (`Widget`, `Label`, `Rect`), paired with a live `oop_overlay` on the `480x270` canvas.
- **Scoped Safe Imports:** Level 3 enables `allowed_imports={"math", "random", "pyquest_ui"}` in `sandbox.py` (while Level 1 and Level 2 keep all imports disabled).
- **Hybrid Naming:**
  - Single-class quests (`Q1–Q4`, `Q7–Q8`, `Q10–Q15 Normal`, `Q10–Q14 Hard`, `Q16–Q17 Normal`) allow **free class and method names** discovered from `ast.ClassDef`.
  - Multi-class / inheritance / composition quests specify exact class and method contracts.

## Zone & Meeting Mapping
- **Zone 1 (Q1–Q5 — Meeting 9):** `class`, `__init__`, `self` methods, multi-instance isolation, parameter methods, inheritance + `super()`.
- **Zone 2 (Q6–Q9 — Meeting 10):** `import math`, `from math import sqrt`, `import random` (tested across deterministic seeds), `from pyquest_ui import Widget / Rect`.
- **Zone 3 (Q10–Q15 — Meetings 11–14):** `Label`, `Button`, `InputBox`, `SpriteBox` `(x, y, w, h)` movement, `480x270` boundary clamping/bouncing, mouse hit-testing `contains(mx, my)` / `Screen.click(mx, my)`.
- **Zone 4 (Q16–Q20 — Meetings 15–16):** Final Exam OOP Capstone (`Bag`/`Inventory`, `StudentReport`/`Leaderboard`, `Player` + `Coin` collision, `Wallet` + `VendingApp`/`ShopApp`, and `MiniGame`/`ArenaGame` Boss).

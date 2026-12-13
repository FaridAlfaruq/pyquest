"""Automated tests for Level 3 quests (Normal l3n01-l3n20 & Hard l3h01-l3h20), OOP anti-bypass, and module sandbox."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from games.pyquest.src.level2_validator import validate_level2_submission  # noqa: E402
from games.pyquest.src.level3_quests import LEVEL3_HARD_QUESTS, LEVEL3_NORMAL_QUESTS  # noqa: E402
from games.pyquest.src.level3_validator import validate_level3_submission  # noqa: E402
from games.pyquest.src.validator import validate_quest_submission  # noqa: E402


@pytest.mark.parametrize(
    ("quest_id", "code"),
    [
        ("l3n01", 'class CustomUnit:\n    def __init__(self, nm, en):\n        self.nm = nm\n        self.en = en\n\nu = CustomUnit("Cobe", 80)\nprint(u.nm, u.en)'),
        ("l3n02", "class Cell:\n    def __init__(self, val):\n        self.val = val\n    def boost(self):\n        self.val += 20\n        return self.val\n\nc = Cell(60)\nprint(c.boost())"),
        ("l3n03", "class Jar:\n    def __init__(self, c):\n        self.c = c\n    def put(self, amt):\n        self.c += amt\n\nj1 = Jar(1000)\nj2 = Jar(500)\nj1.put(200)\nprint(j1.c, j2.c)"),
        ("l3n04", "class CoinBox:\n    def __init__(self, c):\n        self.c = c\n    def pay(self, p):\n        if self.c >= p:\n            self.c -= p\n        return self.c\n\nbox = CoinBox(10000)\nprint(box.pay(3500))"),
        ("l3n05", 'class Bot:\n    def __init__(self, name):\n        self.name = name\n        self.speed = 5\n\nclass TurboBot(Bot):\n    def __init__(self, name):\n        super().__init__(name)\n        self.speed = 15\n\nprint(TurboBot("Cobe").speed)'),
        ("l3n06", "import math\nsnacks = 11\nper_box = 4\nprint(math.ceil(snacks / per_box))"),
        ("l3n07", "from math import sqrt\nclass Vec:\n    def __init__(self, a, b):\n        self.a = a\n        self.b = b\n    def length(self):\n        return sqrt(self.a * self.a + self.b * self.b)\n\nprint(Vec(3, 4).length())"),
        ("l3n08", 'import random\nclass Grabber:\n    def __init__(self, pool):\n        self.pool = pool\n    def grab(self):\n        return random.choice(self.pool)\n\nprint(Grabber(["bread", "milk", "apple"]).grab())'),
        ("l3n09", "from pyquest_ui import Widget\nclass Badge(Widget):\n    def __init__(self, x, y):\n        super().__init__(x, y)\n\nb = Badge(20, 40)\nb.move(10, 5)\nprint((b.x, b.y))"),
        ("l3n10", 'class Tag:\n    def __init__(self, txt):\n        self.txt = txt\n    def change(self, v):\n        self.txt = v\n\nt = Tag("Loading")\nt.change("Ready")\nprint(t.txt)'),
        ("l3n11", 'class TapBtn:\n    def __init__(self, title):\n        self.title = title\n        self.clicks = 0\n    def tap(self):\n        self.clicks += 1\n        return self.clicks\n\nb = TapBtn("Start")\nb.tap()\nprint(b.tap())'),
        ("l3n12", 'class TextField:\n    def __init__(self, val=""):\n        self.val = val\n    def valid(self):\n        return len(self.val.strip()) > 0\n\nprint(TextField("Cobe").valid())'),
        ("l3n13", "class Mover:\n    def __init__(self, x, y, w, h):\n        self.x = x\n        self.y = y\n        self.w = w\n        self.h = h\n    def shift(self, dx, dy):\n        self.x += dx\n        self.y += dy\n        return (self.x, self.y)\n\nprint(Mover(40, 50, 60, 40).shift(30, 20))"),
        ("l3n14", "class SafeSprite:\n    def __init__(self, x, y, w, h):\n        self.x = x\n        self.y = y\n        self.w = w\n        self.h = h\n    def slide(self, dx, dy):\n        self.x = max(0, min(self.x + dx, 480 - self.w))\n        self.y = max(0, min(self.y + dy, 270 - self.h))\n        return (self.x, self.y)\n\nprint(SafeSprite(400, 200, 60, 50).slide(100, 100))"),
        ("l3n15", "class ZoneRect:\n    def __init__(self, x, y, w, h):\n        self.x = x\n        self.y = y\n        self.w = w\n        self.h = h\n    def hit(self, mx, my):\n        return self.x <= mx <= self.x + self.w and self.y <= my <= self.y + self.h\n\nprint(ZoneRect(100, 80, 120, 50).hit(150, 100))"),
        ("l3n16", 'class Pouch:\n    def __init__(self):\n        self.items = []\n    def put(self, it):\n        self.items.append(it)\n    def drop(self, it):\n        if it in self.items:\n            self.items.remove(it)\n    def total(self):\n        return len(self.items)\n\np = Pouch()\np.put("book")\np.put("pen")\np.drop("book")\nprint(p.total())'),
        ("l3n17", 'class Card:\n    def __init__(self, nm, sc):\n        self.nm = nm\n        self.sc = sc\n    def avg(self):\n        return sum(self.sc) / len(self.sc)\n    def letter(self):\n        return "A" if self.avg() >= 80 else "B"\n\nprint(Card("Cobe", [80, 90, 70]).letter())'),
        ("l3n18", "class Coin:\n    def __init__(self, x, y):\n        self.x = x\n        self.y = y\n        self.collected = False\n\nclass Player:\n    def __init__(self, x, y, size=40):\n        self.x = x\n        self.y = y\n        self.size = size\n    def collect(self, coin):\n        if abs(self.x - coin.x) <= self.size and abs(self.y - coin.y) <= self.size:\n            coin.collected = True\n            return True\n        return False\n\nprint(Player(50, 50).collect(Coin(80, 70)))"),
        ("l3n19", 'class Wallet:\n    def __init__(self, coins):\n        self.coins = coins\n    def pay(self, amt):\n        if self.coins >= amt:\n            self.coins -= amt\n            return True\n        return False\n\nclass VendingApp:\n    def __init__(self, wallet, prices):\n        self.wallet = wallet\n        self.prices = prices\n    def buy(self, item):\n        if item in self.prices and self.wallet.pay(self.prices[item]):\n            return "Bought"\n        return "Failed"\n\nprint(VendingApp(Wallet(10000), {"bread": 4000}).buy("bread"))'),
        ("l3n20", "class MiniGame:\n    def __init__(self):\n        self.score = 0\n        self.target = (200, 100, 80, 60)\n    def on_click(self, mx, my):\n        x, y, w, h = self.target\n        if x <= mx <= x + w and y <= my <= y + h:\n            self.score += 10\n            return True\n        return False\n\ng = MiniGame()\ng.on_click(230, 120)\nprint(g.score)"),
    ],
)
def test_level3_normal_valid_solutions(quest_id: str, code: str) -> None:
    res = validate_level3_submission("normal", quest_id, code)
    assert res.passed is True, f"{quest_id} failed unexpectedly: {res.feedback}"
    qmap = {q.id: q for q in LEVEL3_NORMAL_QUESTS}
    assert qmap[quest_id].expected_output
    if quest_id == "l3n08":
        assert res.stdout.strip() in {"bread", "milk", "apple"}
    else:
        assert res.stdout.strip() == qmap[quest_id].expected_output


@pytest.mark.parametrize(
    ("quest_id", "code"),
    [
        ("l3h01", 'class GuardBot:\n    def __init__(self, n, e):\n        self.n = n\n        self.e = max(0, min(100, e))\n\nprint(GuardBot("Cobe", 150).e)'),
        ("l3h02", "class Pack:\n    def __init__(self, e):\n        self.e = e\n    def drain(self, cost):\n        if self.e >= cost:\n            self.e -= cost\n            return True\n        return False\n\np = Pack(50)\np.drain(30)\np.drain(30)\nprint(p.e)"),
        ("l3h03", "class PlayerXP:\n    def __init__(self, xp):\n        self.xp = xp\n    def higher(self, other):\n        return self.xp > other.xp\n\nprint(PlayerXP(90).higher(PlayerXP(75)))"),
        ("l3h04", "class Bank:\n    def __init__(self, coins):\n        self.coins = coins\n    def send(self, other, amt):\n        if amt > 0 and self.coins >= amt:\n            self.coins -= amt\n            other.coins += amt\n            return True\n        return False\n\na = Bank(5000)\nb = Bank(1000)\na.send(b, 2000)\nprint(a.coins, b.coins)"),
        ("l3h05", 'class Hero:\n    def __init__(self, name, power):\n        self.name = name\n        self.power = power\n    def attack(self):\n        return self.power\n\nclass BoostHero(Hero):\n    def __init__(self, name, power, bonus):\n        super().__init__(name, power)\n        self.bonus = bonus\n    def attack(self):\n        return super().attack() + self.bonus\n\nprint(BoostHero("Cobe", 20, 15).attack())'),
        ("l3h06", "import math\nx1, y1 = 10, 20\nx2, y2 = 14, 23\nprint(round(math.hypot(x2 - x1, y2 - y1), 2))"),
        ("l3h07", "from math import sqrt\nclass Pos:\n    def __init__(self, x, y):\n        self.x = x\n        self.y = y\n    def dist(self, other):\n        return round(sqrt((self.x - other.x) ** 2 + (self.y - other.y) ** 2), 2)\n\nprint(Pos(0, 0).dist(Pos(6, 8)))"),
        ("l3h08", 'import random\nclass NoRepeat:\n    def __init__(self, items):\n        self.items = items\n        self.last = None\n    def next_item(self):\n        p = random.choice(self.items)\n        while len(self.items) > 1 and p == self.last:\n            p = random.choice(self.items)\n        self.last = p\n        return p\n\nprint(NoRepeat(["bread", "milk", "apple"]).next_item())'),
        ("l3h09", "from pyquest_ui import Rect\nclass MovingBox(Rect):\n    def step_inside(self, dx, dy):\n        self.move(dx, dy)\n        return self.clamp(480, 270)\n\nprint(MovingBox(430, 220, 40, 40).step_inside(30, 30))"),
        ("l3h10", 'class Meter:\n    def __init__(self, t, lim):\n        self.t = t\n        self.lim = lim\n    def eval(self, v):\n        return f"{self.t}: ALERT" if v > self.lim else f"{self.t}: OK"\n\nprint(Meter("Temp", 80).eval(95))'),
        ("l3h11", 'class Switch:\n    def __init__(self, lbl):\n        self.lbl = lbl\n        self.on = False\n        self.cnt = 0\n    def flip(self):\n        self.on = not self.on\n        self.cnt += 1\n        return self.on\n\ns = Switch("AR")\ns.flip()\ns.flip()\ns.flip()\nprint(s.on, s.cnt)'),
        ("l3h12", 'class PinCheck:\n    def __init__(self, pin=""):\n        self.pin = pin\n    def ok(self):\n        return len(self.pin) == 4 and self.pin.isdigit()\n\nprint(PinCheck("4820").ok())'),
        ("l3h13", "class Walker:\n    def __init__(self, x, y):\n        self.x = x\n        self.y = y\n        self.dist = 0\n    def walk(self, dx, dy):\n        self.x += dx\n        self.y += dy\n        self.dist += abs(dx) + abs(dy)\n\nw = Walker(0, 0)\nw.walk(10, 5)\nw.walk(-4, 6)\nprint(w.dist)"),
        ("l3h14", "class Bouncer:\n    def __init__(self, x, y, w, h, vx, vy):\n        self.x = x\n        self.y = y\n        self.w = w\n        self.h = h\n        self.vx = vx\n        self.vy = vy\n    def tick(self):\n        self.x += self.vx\n        self.y += self.vy\n        if self.x < 0 or self.x > 480 - self.w:\n            self.x = max(0, min(self.x, 480 - self.w))\n            self.vx = -self.vx\n        if self.y < 0 or self.y > 270 - self.h:\n            self.y = max(0, min(self.y, 270 - self.h))\n            self.vy = -self.vy\n\nb = Bouncer(430, 100, 40, 40, 20, 0)\nb.tick()\nprint((b.x, b.vx))"),
        ("l3h15", 'class Button:\n    def __init__(self, name, x, y, w, h):\n        self.name = name\n        self.x = x\n        self.y = y\n        self.w = w\n        self.h = h\n    def contains(self, mx, my):\n        return self.x <= mx <= self.x + self.w and self.y <= my <= self.y + self.h\n\nclass Screen:\n    def __init__(self):\n        self.btns = []\n    def add_button(self, b):\n        self.btns.append(b)\n    def click(self, mx, my):\n        for b in self.btns:\n            if b.contains(mx, my):\n                return b.name\n        return "None"\n\ns = Screen()\ns.add_button(Button("Play", 100, 80, 120, 50))\ns.add_button(Button("Quit", 250, 80, 120, 50))\nprint(s.click(120, 90))'),
        ("l3h16", 'class Inventory:\n    def __init__(self, cap):\n        self.cap = cap\n        self.items = []\n    def add(self, item):\n        if item not in self.items and len(self.items) < self.cap:\n            self.items.append(item)\n            return True\n        return False\n    def count(self):\n        return len(self.items)\n\ninv = Inventory(2)\ninv.add("key")\ninv.add("key")\ninv.add("map")\ninv.add("gem")\nprint(inv.count())'),
        ("l3h17", 'class Student:\n    def __init__(self, name, scores):\n        self.name = name\n        self.scores = scores\n    def average(self):\n        return sum(self.scores) / len(self.scores)\n\nclass Leaderboard:\n    def __init__(self):\n        self.all = []\n    def add(self, s):\n        self.all.append(s)\n    def top_name(self):\n        best = self.all[0]\n        for s in self.all:\n            if s.average() > best.average():\n                best = s\n        return best.name\n\nlb = Leaderboard()\nlb.add(Student("Bunny", [70, 80]))\nlb.add(Student("Cobe", [90, 95]))\nprint(lb.top_name())'),
        ("l3h18", "class Coin:\n    def __init__(self, x, y, value):\n        self.x = x\n        self.y = y\n        self.value = value\n        self.collected = False\n\nclass Player:\n    def __init__(self, x, y, size=40):\n        self.x = x\n        self.y = y\n        self.size = size\n        self.score = 0\n    def collect_all(self, coins):\n        for c in coins:\n            if not c.collected and abs(self.x - c.x) <= self.size and abs(self.y - c.y) <= self.size:\n                c.collected = True\n                self.score += c.value\n\np = Player(50, 50)\np.collect_all([Coin(70, 60, 10), Coin(200, 200, 50), Coin(40, 80, 20)])\nprint(p.score)"),
        ("l3h19", 'class Wallet:\n    def __init__(self, coins):\n        self.coins = coins\n    def pay(self, amt):\n        if self.coins >= amt:\n            self.coins -= amt\n            return True\n        return False\n\nclass ShopApp:\n    def __init__(self, wallet, stock):\n        self.wallet = wallet\n        self.stock = stock\n    def buy(self, item):\n        if item in self.stock and self.stock[item][1] > 0:\n            if self.wallet.pay(self.stock[item][0]):\n                self.stock[item][1] -= 1\n                return "OK"\n        return "Fail"\n\napp = ShopApp(Wallet(10000), {"bread": [4000, 1], "milk": [5000, 0]})\nprint(app.buy("bread"))'),
        ("l3h20", "class ArenaGame:\n    def __init__(self, px, py):\n        self.px = px\n        self.py = py\n        self.score = 0\n        self.boxes = [(180, 90, 60, 60), (300, 120, 50, 50)]\n    def move_player(self, dx, dy):\n        self.px = max(0, min(self.px + dx, 440))\n        self.py = max(0, min(self.py + dy, 230))\n    def on_click(self, mx, my):\n        for i, (x, y, w, h) in enumerate(self.boxes):\n            if x <= mx <= x + w and y <= my <= y + h:\n                self.boxes.pop(i)\n                self.score += 10\n                break\n        return self.score\n\ng = ArenaGame(50, 100)\ng.on_click(200, 110)\nprint(g.on_click(200, 110))"),
    ],
)
def test_level3_hard_valid_solutions(quest_id: str, code: str) -> None:
    res = validate_level3_submission("hard", quest_id, code)
    assert res.passed is True, f"{quest_id} failed unexpectedly: {res.feedback}"
    qmap = {q.id: q for q in LEVEL3_HARD_QUESTS}
    assert qmap[quest_id].expected_output
    if quest_id == "l3h08":
        assert res.stdout.strip() in {"bread", "milk", "apple"}
    else:
        assert res.stdout.strip() == qmap[quest_id].expected_output


def test_level3_sandbox_security_syntax_and_recursion() -> None:
    for bad_import in ("import os\nprint(1)", "import sys\nprint(1)", "import tkinter\nprint(1)", "from math import *\nprint(1)"):
        blocked = validate_level3_submission("normal", "l3n06", bad_import)
        assert blocked.passed is False
        assert blocked.error_type == "SecurityError"

    # Level 1 & Level 2 remain strictly import-disabled.
    l1_imp = validate_quest_submission("q01", "import math\nprint('Cobe')")
    assert l1_imp.passed is False
    assert l1_imp.error_type == "SecurityError"
    l2_imp = validate_level2_submission("normal", "l2n01", "import math\nprint(70)")
    assert l2_imp.passed is False
    assert l2_imp.error_type == "SecurityError"

    # SyntaxError preserves error_line
    syn = validate_level3_submission("normal", "l3n01", "class Bot:\n    def __init__(self, n\n        pass")
    assert syn.passed is False
    assert syn.error_type == "SyntaxError"
    assert syn.error_line == 2

    # Infinite recursion inside OOP method triggers RecursionLimitError
    rec = validate_level3_submission("normal", "l3n02", "class B:\n    def __init__(self, e):\n        self.e = e\n    def f(self):\n        return self.f()\nB(1).f()")
    assert rec.passed is False
    assert rec.error_type == "RecursionLimitError"


@pytest.mark.parametrize(
    ("mode", "quest_id", "cheating_code"),
    [
        # Procedural print without a class
        ("normal", "l3n01", 'print("Cobe 80")'),
        # Missing super().__init__ on inheritance quest
        ("normal", "l3n05", 'class Bot:\n    def __init__(self, name):\n        self.name = name\n        self.speed = 5\nclass TurboBot(Bot):\n    def __init__(self, name):\n        self.name = name\n        self.speed = 15\nprint(TurboBot("Cobe").speed)'),
        # Hardcoded random output
        ("normal", "l3n08", 'import random\nclass P:\n    def __init__(self, items):\n        self.items = items\n    def pick(self):\n        _ = random.choice\n        return "bread"\nprint(P(["bread"]).pick())'),
        # Hardcoded True on mouse hit-test
        ("normal", "l3n15", "class B:\n    def __init__(self, x, y, w, h):\n        pass\n    def contains(self, mx, my):\n        return True\nprint(B(100, 80, 120, 50).contains(150, 100))"),
        # No-repeat random draw that repeats consecutively
        ("hard", "l3h08", 'import random\nclass P:\n    def __init__(self, items):\n        self.items = items\n    def draw(self):\n        return random.choice(self.items)\nprint(P(["bread", "milk", "apple"]).draw())'),
        # Using max() in Leaderboard
        ("hard", "l3h17", 'class Student:\n    def __init__(self, n, s):\n        self.name = n\n        self.s = s\n    def average(self):\n        return sum(self.s) / len(self.s)\nclass Leaderboard:\n    def __init__(self):\n        self.all = []\n    def add(self, x):\n        self.all.append(x)\n    def top_name(self):\n        return max(self.all, key=lambda x: x.average()).name\nlb = Leaderboard()\nlb.add(Student("Cobe", [90]))\nprint(lb.top_name())'),
        # ArenaGame allowing double-scoring on same box
        ("hard", "l3h20", "class ArenaGame:\n    def __init__(self, px, py):\n        self.px = px\n        self.py = py\n        self.score = 0\n        self.boxes = [(180, 90, 60, 60)]\n    def move_player(self, dx, dy):\n        pass\n    def on_click(self, mx, my):\n        self.score += 10\n        return self.score\nprint(ArenaGame(0, 0).on_click(200, 110))"),
    ],
)
def test_level3_anti_bypass_rejects_cheating(mode: str, quest_id: str, cheating_code: str) -> None:
    res = validate_level3_submission(mode, quest_id, cheating_code)
    assert res.passed is False, f"{quest_id} ({mode}) allowed bypass: {cheating_code}"

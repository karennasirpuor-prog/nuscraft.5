"""Offline survival, inventory, crafting and equipment rules."""
from __future__ import annotations

ITEMS = {
    "grass": {"name":"چمن","stack":64}, "dirt":{"name":"خاک","stack":64},
    "stone":{"name":"سنگ","stack":64}, "wood":{"name":"چوب","stack":64},
    "leaves":{"name":"برگ","stack":64}, "sand":{"name":"شن","stack":64},
    "brick":{"name":"آجر","stack":64}, "planks":{"name":"تخته چوب","stack":64},
    "stick":{"name":"چوب‌دستی","stack":64}, "coal":{"name":"زغال","stack":64},
    "coal_ore":{"name":"سنگ زغال","stack":64}, "iron_ore":{"name":"سنگ آهن","stack":64},
    "gold_ore":{"name":"سنگ طلا","stack":64}, "diamond_ore":{"name":"سنگ الماس","stack":64},
    "iron_ingot":{"name":"شمش آهن","stack":64}, "gold_ingot":{"name":"شمش طلا","stack":64},
    "bread":{"name":"نان","stack":16,"food":5}, "apple":{"name":"سیب","stack":16,"food":4},
    "raw_meat":{"name":"گوشت خام","stack":16,"food":2}, "cooked_meat":{"name":"گوشت پخته","stack":16,"food":8},
    "leather":{"name":"چرم","stack":64}, "furnace":{"name":"کوره","stack":16}, "torch":{"name":"مشعل","stack":64},
}
for material, speed, tier in (("wooden",2,1),("stone",4,2),("iron",6,3),("gold",7,3),("diamond",9,4)):
    ITEMS[f"{material}_pickaxe"]={"name":f"کلنگ {material}","stack":1,"tool":"pickaxe","speed":speed,"tier":tier}
    ITEMS[f"{material}_axe"]={"name":f"تبر {material}","stack":1,"tool":"axe","speed":speed}
for material, damage in (("wooden",4),("stone",6),("iron",8),("gold",7),("diamond",12)):
    ITEMS[f"{material}_sword"]={"name":f"شمشیر {material}","stack":1,"tool":"sword","damage":damage}
for material, values in {
    "leather":(1,3,2,1), "iron":(2,6,5,2), "diamond":(3,8,6,3)
}.items():
    for slot, value in zip(("helmet","chest","legs","boots"), values):
        ITEMS[f"{material}_{slot}"]={"name":f"{material} {slot}","stack":1,"armor":value,"slot":slot}

RECIPES = [
    ("planks",4,{"wood":1}), ("stick",4,{"planks":2}),
    ("wooden_pickaxe",1,{"planks":3,"stick":2}), ("wooden_axe",1,{"planks":3,"stick":2}),
    ("wooden_sword",1,{"planks":2,"stick":1}),
    ("stone_pickaxe",1,{"stone":3,"stick":2}), ("stone_axe",1,{"stone":3,"stick":2}),
    ("stone_sword",1,{"stone":2,"stick":1}),
    ("iron_pickaxe",1,{"iron_ingot":3,"stick":2}), ("iron_axe",1,{"iron_ingot":3,"stick":2}),
    ("iron_sword",1,{"iron_ingot":2,"stick":1}),
    ("gold_pickaxe",1,{"gold_ingot":3,"stick":2}), ("gold_axe",1,{"gold_ingot":3,"stick":2}),
    ("gold_sword",1,{"gold_ingot":2,"stick":1}),
    ("diamond_pickaxe",1,{"diamond_ore":3,"stick":2}), ("diamond_axe",1,{"diamond_ore":3,"stick":2}),
    ("diamond_sword",1,{"diamond_ore":2,"stick":1}),
    ("iron_ingot",1,{"iron_ore":1,"coal":1}), ("gold_ingot",1,{"gold_ore":1,"coal":1}),
    ("furnace",1,{"stone":8}), ("torch",4,{"coal":1,"stick":1}),
    ("bread",1,{"wheat":3}), ("leather_helmet",1,{"leather":5}),
    ("leather_chest",1,{"leather":8}), ("leather_legs",1,{"leather":7}),
    ("leather_boots",1,{"leather":4}), ("iron_helmet",1,{"iron_ingot":5}),
    ("iron_chest",1,{"iron_ingot":8}), ("iron_legs",1,{"iron_ingot":7}),
    ("iron_boots",1,{"iron_ingot":4}), ("diamond_helmet",1,{"diamond_ore":5}),
    ("diamond_chest",1,{"diamond_ore":8}), ("diamond_legs",1,{"diamond_ore":7}),
    ("diamond_boots",1,{"diamond_ore":4}),
]


class Survival:
    def __init__(self, data: dict | None = None):
        self.inventory = {name:0 for name in ITEMS}
        self.inventory.update({"grass":12,"dirt":8,"wood":4})
        self.selected = "grass"
        self.health, self.hunger, self.level, self.xp = 20.0, 20.0, 0, 0
        self.equipped: dict[str,str] = {}
        self.clock = 0.0
        if data:
            self.restore(data)

    @property
    def armor(self) -> int:
        return sum(ITEMS.get(item,{}).get("armor",0) for item in self.equipped.values())

    def give(self, item: str, amount: int = 1) -> None:
        if item in self.inventory:
            self.inventory[item] = max(0, self.inventory[item] + amount)

    def spend(self, costs: dict[str,int]) -> bool:
        if any(self.inventory.get(k,0) < v for k,v in costs.items()):
            return False
        for key, amount in costs.items():
            self.inventory[key] -= amount
        return True

    def craft(self, index: int) -> str:
        if not 0 <= index < len(RECIPES):
            return "دستور ساخت نامعتبر است"
        item, amount, costs = RECIPES[index]
        if not self.spend(costs):
            return "مواد اولیه کافی نیست"
        self.give(item, amount)
        return "ساخته شد: " + ITEMS[item]["name"]

    def eat_selected(self) -> str:
        item = ITEMS.get(self.selected,{})
        food = item.get("food",0)
        if not food or self.inventory.get(self.selected,0) < 1:
            return "غذای قابل خوردن انتخاب نشده است"
        self.give(self.selected,-1)
        self.hunger = min(20,self.hunger+food)
        return "غذا خوردی"

    def equip_selected(self) -> str:
        item = ITEMS.get(self.selected,{})
        slot = item.get("slot")
        if not slot or self.inventory.get(self.selected,0) < 1:
            return "یک تکه زره انتخاب کن"
        old = self.equipped.get(slot)
        if old:
            self.give(old,1)
        self.give(self.selected,-1)
        self.equipped[slot] = self.selected
        return "زره پوشیده شد"

    def damage(self, amount: float) -> None:
        self.health = max(0,self.health-max(0,amount-self.armor*.04))

    def tick(self, dt: float) -> None:
        self.clock += dt
        if self.clock >= 1:
            elapsed, self.clock = self.clock, 0
            self.hunger = max(0,self.hunger-elapsed*.025)
            if self.hunger <= 0:
                self.health = max(0,self.health-elapsed*.12)

    def can_mine(self, block: str) -> bool:
        tool = ITEMS.get(self.selected,{})
        if block in ("stone","coal_ore"):
            return tool.get("tool") == "pickaxe" and tool.get("tier",0) >= 1
        if block == "iron_ore":
            return tool.get("tool") == "pickaxe" and tool.get("tier",0) >= 2
        if block in ("gold_ore","diamond_ore"):
            return tool.get("tool") == "pickaxe" and tool.get("tier",0) >= 3
        return True

    def mining_speed(self, block: str) -> float:
        tool = ITEMS.get(self.selected,{})
        if tool.get("tool") == "pickaxe" and block in ("stone","coal_ore","iron_ore","gold_ore","diamond_ore"):
            return float(tool.get("speed",1))
        if tool.get("tool") == "axe" and block in ("wood","leaves"):
            return float(tool.get("speed",1))
        return 1.0

    def attack_power(self) -> float:
        item = ITEMS.get(self.selected,{})
        return float(item.get("damage",1)) if item.get("tool") == "sword" else 1.0

    def to_dict(self) -> dict:
        return {"inventory":self.inventory,"selected":self.selected,"health":self.health,
                "hunger":self.hunger,"level":self.level,"xp":self.xp,"equipped":self.equipped}

    def restore(self, data: dict) -> None:
        self.inventory.update({k:int(v) for k,v in data.get("inventory",{}).items() if k in ITEMS})
        self.selected = data.get("selected","grass") if data.get("selected","grass") in ITEMS else "grass"
        self.health = max(0,min(20,float(data.get("health",20))))
        self.hunger = max(0,min(20,float(data.get("hunger",20))))
        self.level = int(data.get("level",0))
        self.xp = int(data.get("xp",0))
        self.equipped = {k:v for k,v in data.get("equipped",{}).items()
                         if k in ("helmet","chest","legs","boots") and v in ITEMS}

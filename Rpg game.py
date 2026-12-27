import random

from weapons import CLASSES, RARITIES, STARTERS, WEAPONS

MAX_STAMINA = 50
STAMINA_REGEN = 8  # restored at the end of every turn
MANA_REGEN = 5
CRIT_CHANCE = 0.20  # strength weapons, +50% damage
DOUBLE_HIT_CHANCE = 0.20  # dexterity weapons


class Character:
    def __init__(self, health):
        self.health = health

    @staticmethod
    def attack(target, damage: int):
        target.take_dmg(damage)

    def take_dmg(self, damage: int):
        self.health = max(0, self.health - damage)

    @property
    def is_alive(self):
        return self.health > 0


class Inventory:
    SIZE = 30
    ROW_LENGTH = 6

    def __init__(self):
        self.slots = [None] * self.SIZE

    def add(self, item):
        """Put an item in the first free slot. Returns the slot index, or None if full."""
        if None not in self.slots:
            return None
        index = self.slots.index(None)
        self.slots[index] = item
        return index

    def show(self):
        for start in range(0, self.SIZE, self.ROW_LENGTH):
            row = self.slots[start:start + self.ROW_LENGTH]
            print(" ".join(f"[ {item} ]" if item else "[  ]" for item in row))

    def find_slot(self, text):
        """Turn a slot number or item name into an index, or None (with a message)."""
        if text.isdecimal():
            index = int(text) - 1
            if 0 <= index < self.SIZE:
                return index
            print("Slot is out of bounds of inventory, please try again.")
            return None

        for index, item in enumerate(self.slots):
            if item and item.lower() == text.lower():
                return index
        print("That item is not in your inventory.")
        return None

    def add_item(self):  # for testing only for devs
        name = input("Enter what to add: ").strip()
        if not name:
            print("Item name cannot be empty.")
            return
        index = self.add(name)
        print("Inventory is full." if index is None else f"Added '{name}' to slot {index + 1}.")

    def pick_item(self, prompt):
        """Ask for a slot or name. Returns the index of a filled slot, or None."""
        index = self.find_slot(input(prompt).strip())
        if index is not None and self.slots[index] is None:
            print("That slot is empty.")
            return None
        return index

    def sell_item(self, player):
        index = self.pick_item("Enter slot number or item name to sell it: ")
        if index is None:
            return
        item = self.slots[index]
        if item == player.weapon and self.slots.count(item) == 1:
            print("You can't sell the weapon you're using.")
            return
        price = WEAPONS[item]["cost"] // 2 if item in WEAPONS else 0
        self.slots[index] = None
        player.coins += price
        print(f"Sold '{item}' for {price} coins.")

    def equip_item(self, player):
        index = self.pick_item("Enter slot number or item name to equip it: ")
        if index is None:
            return
        item = self.slots[index]
        if item not in WEAPONS:
            print("That isn't a weapon.")
            return
        player.weapon = item
        print(f"Equipped {item}.")

    def move_item(self):
        source = self.pick_item("Enter slot number or item name to move it: ")
        if source is None:
            return

        destination_text = input("Enter slot number to move it to: ").strip()
        if not destination_text.isdecimal():
            print("Destination must be a number.")
            return
        destination = self.find_slot(destination_text)
        if destination is None:
            return

        self.slots[source], self.slots[destination] = self.slots[destination], self.slots[source]
        print("Item moved.")


class Player(Character):
    def __init__(self):
        self.stats = {"vigor": 0, "mana": 8, "strength": 8, "dexterity": 8}
        self.username = None
        self.coins = 0
        self.inventory = Inventory()
        self.weapon = None
        super().__init__(self.max_health)
        self.stamina = MAX_STAMINA
        self.mana = self.max_mana

    # properties, so upgrading a stat updates these automatically
    @property
    def max_health(self):
        return 50 + self.stats["vigor"] * 2

    @property
    def max_mana(self):
        return 30 + self.stats["mana"] * 5

    def choose_starter(self):
        while self.weapon is None:
            choice = input("Choose your starting weapon:\n"
                           "1. Wand (magic)\n2. Axe (strength)\n3. Stick (dexterity)\n>> ").strip().title()
            name = STARTERS.get(choice, choice)
            if name in STARTERS.values():
                self.weapon = name
                self.inventory.add(name)
                self.stats[CLASSES[WEAPONS[name]["class"]]["stat"]] = 12
                print(f"You took the {name}.")
            else:
                print("Invalid choice, try again.")

    def weapon_damage(self):
        """Damage before crits and difficulty; halved if your stat is too low."""
        weapon = WEAPONS[self.weapon]
        group = CLASSES[weapon["class"]]
        base, required = RARITIES[weapon["rarity"]]
        damage = base * group["damage"]
        if self.stats[group["stat"]] < required:
            damage *= 0.5
        return round(damage)

    def use_weapon(self, enemy, difficulty_percent):
        """Attack once. Returns False if there isn't enough stamina or mana."""
        group_name = WEAPONS[self.weapon]["class"]
        group = CLASSES[group_name]
        if self.stamina < group["stamina"] or self.mana < group["mana"]:
            print("Not enough stamina or mana! Rest to recover.")
            return False
        self.stamina -= group["stamina"]
        self.mana -= group["mana"]

        hits = 1
        if group_name == "Dexterity" and random.random() < DOUBLE_HIT_CHANCE:
            hits = 2
            print("Double hit!")

        for _ in range(hits):
            if not enemy.is_alive:
                break
            damage = self.weapon_damage()
            if group_name == "Strength" and random.random() < CRIT_CHANCE:
                damage = round(damage * 1.5)
                print("Critical hit!")
            damage = scale(damage, difficulty_percent)
            self.attack(enemy, damage)
            print(f"Your {self.weapon} hits the {enemy.name} for {damage} damage.")
        return True

    def restore(self):
        self.stamina = min(MAX_STAMINA, self.stamina + STAMINA_REGEN)
        self.mana = min(self.max_mana, self.mana + MANA_REGEN)


class Enemy(Character):
    TEMPLATES = {
        "goblin": {"name": "Goblin", "health": (25, 30), "dmg": 6, "reward": (5, 40)},
        "skeleton": {"name": "Skeleton", "health": (35, 45), "dmg": 8, "reward": (20, 70)},
        "wolf": {"name": "Dire Wolf", "health": (20, 35), "dmg": 10, "reward": (60, 120)},
        "golem": {"name": "Stone Golem", "health": (65, 80), "dmg": 12, "reward": (70, 250)},
        "drake": {"name": "Ash Drake", "health": (90, 120), "dmg": 18, "reward": (100, 500)},
    }
    SPAWN_RATES = [35, 25, 20, 12, 8]  # same order as TEMPLATES

    def __init__(self, name, health, dmg, reward):
        super().__init__(health)
        self.name = name
        self.dmg = dmg
        self.reward = reward

    @classmethod
    def spawn(cls, modifiers):
        """Create one random enemy, scaled by the difficulty."""
        key = random.choices(list(cls.TEMPLATES), weights=cls.SPAWN_RATES, k=1)[0]
        template = cls.TEMPLATES[key]
        return cls(
            name=template["name"],
            health=scale(random.randint(*template["health"]), modifiers["enemy_hp"]),
            dmg=scale(template["dmg"], modifiers["enemy_dmg"]),
            reward=scale(random.randint(*template["reward"]), modifiers["reward"]),
        )


DIFFICULTY_ALIASES = {
    "1": "baby", "baby": "baby", "baby mode": "baby",
    "2": "normal", "normal": "normal",
    "3": "hard", "hard": "hard",
    "4": "nightmare", "nightmare": "nightmare",
}

# percentage changes
DIFFICULTIES = {
    "baby": {"enemy_hp": -50, "enemy_dmg": -50, "reward": -30, "player_dmg": -40, "player_hp": -40},
    "normal": {"enemy_hp": 0, "enemy_dmg": 0, "reward": 0, "player_dmg": 0, "player_hp": 0},
    "hard": {"enemy_hp": 35, "enemy_dmg": 30, "reward": 40, "player_dmg": -10, "player_hp": -10},
    "nightmare": {"enemy_hp": 75, "enemy_dmg": 65, "reward": 100, "player_dmg": -20, "player_hp": -20},
}


def scale(value, percent):
    """Apply a percentage change, never going below 1."""
    return max(1, round(value * (100 + percent) / 100))


def choose_difficulty():
    while True:
        choice = input("Choose a difficulty:\n"
                       "1. Baby mode\n"
                       "2. Normal\n"
                       "3. Hard\n"
                       "4. Nightmare\n"
                       "5. Back\n"
                       ">> ").strip().lower()
        if choice in ("5", "back"):
            return None
        if choice in DIFFICULTY_ALIASES:
            return DIFFICULTIES[DIFFICULTY_ALIASES[choice]]
        print("Error, can't find the option, make sure to type it correctly!")


def fight_enemies(player):
    modifiers = choose_difficulty()
    if modifiers is None:
        return

    enemy = Enemy.spawn(modifiers)
    max_health = scale(player.max_health, modifiers["player_hp"])
    # start every fight fully restored
    player.health, player.stamina, player.mana = max_health, MAX_STAMINA, player.max_mana

    print(f"\nA {enemy.name} appears! HP: {enemy.health}, damage: {enemy.dmg}")

    while True:
        print(f"\n{player.username}: {player.health}/{max_health} HP | "
              f"Stamina {player.stamina}/{MAX_STAMINA} | Mana {player.mana}/{player.max_mana}\n"
              f"{enemy.name}: {enemy.health} HP")
        action = input(f"1. Attack with {player.weapon}\n2. Rest\n3. Run away\n>> ").strip().lower()

        if action in ("3", "run", "run away"):
            print("You ran away.")
            return
        if action in ("1", "attack"):
            if not player.use_weapon(enemy, modifiers["player_dmg"]):
                continue
        elif action in ("2", "rest"):
            print("You catch your breath.")
            player.restore()  # resting gives a second round of recovery
        else:
            print("Invalid choice, try again.")
            continue

        if not enemy.is_alive:
            player.coins += enemy.reward
            print(f"You won! +{enemy.reward} coins (total: {player.coins})")
            return

        enemy.attack(player, enemy.dmg)
        print(f"The {enemy.name} hits you for {enemy.dmg} damage.")
        if not player.is_alive:
            print("You were defeated...")
            return
        player.restore()


def buy_weapon(player):
    group = {"1": "Magic", "2": "Strength", "3": "Dexterity"}.get(
        input("1. Magic\n2. Strength\n3. Dexterity\n>> ").strip())
    if group is None:
        print("Invalid choice.")
        return
    names = [name for name, weapon in WEAPONS.items() if weapon["class"] == group]
    for number, name in enumerate(names, 1):
        weapon = WEAPONS[name]
        required = RARITIES[weapon["rarity"]][1]
        print(f"{number}. {name} ({weapon['rarity']} {weapon['type']}) - "
              f"{weapon['cost']} coins, needs {required} {CLASSES[group]['stat']}")

    choice = input(f"You have {player.coins} coins. Number to buy (Enter to go back): ").strip()
    if not choice:
        return
    if not (choice.isdecimal() and 1 <= int(choice) <= len(names)):
        print("Invalid choice.")
        return
    name = names[int(choice) - 1]
    cost = WEAPONS[name]["cost"]
    if player.coins < cost:
        print("Not enough coins.")
    elif player.inventory.add(name) is None:
        print("Inventory is full.")
    else:
        player.coins -= cost
        print(f"Bought {name}. Equip it from your inventory.")


def upgrade_station(player):
    stats = list(player.stats)
    while True:
        print(f"\nCoins: {player.coins}")
        for number, stat in enumerate(stats, 1):
            value = player.stats[stat]
            print(f"{number}. {stat.title()} {value} -> {value + 1} ({upgrade_cost(value)} coins)")
        choice = input("Number to upgrade (Enter to go back): ").strip()
        if not choice:
            return
        if not (choice.isdecimal() and 1 <= int(choice) <= len(stats)):
            print("Invalid choice.")
            continue
        stat = stats[int(choice) - 1]
        cost = upgrade_cost(player.stats[stat])
        if player.coins < cost:
            print("Not enough coins.")
        else:
            player.coins -= cost
            player.stats[stat] += 1
            print(f"{stat.title()} is now {player.stats[stat]}.")


def upgrade_cost(value):
    return 10 + value * 2


def open_inventory(player):
    inventory = player.inventory
    actions = {
        "1": lambda: inventory.equip_item(player),
        "2": lambda: inventory.sell_item(player),
        "3": inventory.move_item,
        "add": inventory.add_item,  # hidden dev command
    }

    while True:
        print(f"\nEquipped: {player.weapon} | Coins: {player.coins}")
        inventory.show()
        choice = input("1. Equip weapon\n2. Sell item\n3. Move item\n4. Back\n>> ").strip().lower()

        if choice in ("4", "back"):
            return
        if choice in actions:
            actions[choice]()
        else:
            print("Error, can't find the option, make sure to type it correctly!")


MAIN_MENU = {
    "1": fight_enemies,
    "2": upgrade_station,
    "3": open_inventory,
    "4": buy_weapon,
}


def main():
    player = Player()
    while not player.username:
        player.username = input("Enter username before you start the game: ").strip()
    player.choose_starter()

    while True:
        choice = input("\n1. Fight enemies\n"
                       "2. Upgrade station\n"
                       "3. Inventory\n"
                       "4. Weapon shop\n"
                       "5. Close program\n"
                       ">> ").strip().lower()

        if choice in ("5", "close", "close program"):
            print("Closing program...")
            return
        if choice in MAIN_MENU:
            MAIN_MENU[choice](player)
        else:
            print("Error, can't find the option, make sure to type it correctly!")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nClosing program...")

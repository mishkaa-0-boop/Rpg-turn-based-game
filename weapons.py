"""All weapon data, sorted by class (Magic, Strength, Dexterity)."""

# What each class does in a fight
CLASSES = {
    "Magic":     {"stat": "mana",      "stamina": 5,  "mana": 10, "damage": 1.1},
    "Strength":  {"stat": "strength",  "stamina": 15, "mana": 0,  "damage": 1.3},
    "Dexterity": {"stat": "dexterity", "stamina": 8,  "mana": 0,  "damage": 0.75},
}

# rarity: (base damage, required stat)
RARITIES = {
    "Common": (12, 12), "Uncommon": (18, 16), "Rare": (27, 22), "Epic": (40, 30),
    "Legendary": (60, 40), "Mythical": (90, 52), "Exotic": (135, 65),
}

STARTERS = {"1": "Wand", "2": "Axe", "3": "Stick"}

# (name, type, rarity, cost)
_BY_CLASS = {
    "Magic": [
        ("Wand", "Wand", "Common", 20),
        ("Oakwood Staff", "Staff", "Common", 30),
        ("Voidcaller", "Staff", "Epic", 1000),
        ("Arcane Echo", "Staff", "Epic", 1800),
        ("Phoenix Requiem", "Staff", "Legendary", 4500),
        ("Genesis", "Staff", "Mythical", 12500),
        ("Astral Dominion", "Staff", "Exotic", 35000),
    ],
    "Strength": [
        ("Axe", "Axe", "Common", 20),
        ("Ironbreaker", "Axe", "Common", 40),
        ("Bonecrusher", "Mace", "Common", 50),
        ("Copper Reaper", "Scythe", "Common", 55),
        ("Mooncleaver", "Greatsword", "Uncommon", 175),
        ("Emberstrike", "Mace", "Uncommon", 200),
        ("Grimhowl", "Battleaxe", "Uncommon", 220),
        ("Crystalbane", "Warhammer", "Rare", 500),
        ("Soulrender", "Scythe", "Rare", 550),
        ("Runebreaker", "Warhammer", "Rare", 600),
        ("Dragon's Wrath", "Greatsword", "Epic", 1200),
        ("Kingslayer", "Battleaxe", "Epic", 1750),
        ("Dreadmaw", "Greatsword", "Epic", 2000),
        ("Celestial Edge", "Longsword", "Legendary", 3000),
        ("Worldbreaker", "Warhammer", "Legendary", 3500),
        ("Eternity's Grasp", "Gauntlets", "Legendary", 4000),
        ("Godslayer", "Greatsword", "Legendary", 5000),
        ("Abysswalker", "Scythe", "Legendary", 5500),
        ("Apocalypse", "Scythe", "Mythical", 10000),
        ("The Last Dawn", "Longsword", "Mythical", 18000),
        ("World Eater", "Greatsword", "Mythical", 20000),
        ("Reality Splitter", "Greatsword", "Mythical", 25000),
        ("The Unmaking", "Scythe", "Exotic", 50000),
        ("Infinity's Ruin", "Greatsword", "Exotic", 75000),
    ],
    "Dexterity": [
        ("Stick", "Stick", "Common", 20),
        ("Rustfang", "Sword", "Common", 25),
        ("Ashenfang", "Sword", "Common", 35),
        ("Hunter's Edge", "Dagger", "Common", 45),
        ("Briarthorn", "Spear", "Common", 60),
        ("Frostbite", "Sword", "Uncommon", 120),
        ("Silverneedle", "Dagger", "Uncommon", 140),
        ("Stormpiercer", "Spear", "Uncommon", 150),
        ("Shadowfang", "Dagger", "Uncommon", 180),
        ("Windpiercer", "Bow", "Uncommon", 190),
        ("Venomspike", "Dagger", "Rare", 350),
        ("Thunderbrand", "Sword", "Rare", 400),
        ("Bloodmoon Blade", "Katana", "Rare", 450),
        ("Nightfall", "Katana", "Rare", 500),
        ("Wildfire", "Dual Daggers", "Rare", 700),
        ("Starfall", "Bow", "Epic", 1350),
        ("Netherfang", "Dual Daggers", "Epic", 1500),
        ("Leviathan's Fang", "Trident", "Epic", 2400),
        ("Heaven's Judgment", "Spear", "Legendary", 4500),
        ("Sunpiercer", "Bow", "Legendary", 6000),
        ("Oblivion's End", "Katana", "Mythical", 15000),
        ("Chronos Edge", "Katana", "Mythical", 15000),
    ],
}

WEAPONS = {
    name: {"class": group, "type": kind, "rarity": rarity, "cost": cost}
    for group, items in _BY_CLASS.items()
    for name, kind, rarity, cost in items
}

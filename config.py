SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
FPS = 60

GRID_SIZE = 60
GRID_COLS = 18
GRID_ROWS = 9
GRID_OFFSET_X = 50
GRID_OFFSET_Y = 80

PATH_ROWS = [2, 4, 6]
PATH_COLOR = (139, 90, 43)
GRID_COLOR = (34, 139, 34)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_BLUE = (20, 20, 60)
GOLD = (255, 215, 0)
LIGHT_GREEN = (144, 238, 144)
PINK = (255, 192, 203)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)

TOWER_TYPES = {
    "resource": {
        "name": "能源站",
        "name_en": "Energy",
        "cost": 100,
        "color": GOLD,
        "production_rate": 15,
        "production_interval": 3000,
        "description": "每3秒+15资源",
        "description_short": "+15/3秒",
        "icon": "⚡"
    },
    "ranged": {
        "name": "激光炮",
        "name_en": "Laser",
        "cost": 150,
        "color": CYAN,
        "damage": 25,
        "range": 180,
        "cooldown": 1000,
        "description": "远程伤害25",
        "description_short": "伤害25",
        "icon": "🛡️"
    },
    "melee": {
        "name": "护盾兵",
        "name_en": "Shield",
        "cost": 80,
        "color": GREEN,
        "damage": 30,
        "range": 60,
        "cooldown": 800,
        "max_health": 200,
        "description": "阻挡近战",
        "description_short": "阻挡",
        "icon": "💪"
    },
    "aoe": {
        "name": "电磁炮",
        "name_en": "EM Cannon",
        "cost": 250,
        "color": PURPLE,
        "damage": 40,
        "range": 150,
        "aoe_radius": 80,
        "cooldown": 2000,
        "description": "范围伤害40",
        "description_short": "范围40",
        "icon": "💥"
    }
}

ENEMY_TYPES = {
    "normal": {
        "name": "侦察兵",
        "name_en": "Scout",
        "health": 100,
        "speed": 1.5,
        "reward": 20,
        "color": RED,
        "shield": 0
    },
    "fast": {
        "name": "突击者",
        "name_en": "Rusher",
        "health": 60,
        "speed": 3.0,
        "reward": 15,
        "color": ORANGE,
        "shield": 0
    },
    "tank": {
        "name": "重装兵",
        "name_en": "Tank",
        "health": 300,
        "speed": 0.8,
        "reward": 40,
        "color": GRAY,
        "shield": 0
    },
    "shield": {
        "name": "护盾兵",
        "name_en": "Shielded",
        "health": 150,
        "speed": 1.2,
        "reward": 35,
        "color": BLUE,
        "shield": 100
    }
}

LEVEL_CONFIG = {
    1: {
        "name": "新手训练场",
        "name_en": "Training",
        "starting_resources": 300,
        "lives": 20,
        "waves": [
            {"enemies": [("normal", 3)], "delay": 5000},
            {"enemies": [("normal", 5)], "delay": 8000},
            {"enemies": [("normal", 4), ("fast", 2)], "delay": 6000},
        ]
    },
    2: {
        "name": "前哨阵地",
        "name_en": "Outpost",
        "starting_resources": 350,
        "lives": 15,
        "waves": [
            {"enemies": [("normal", 4)], "delay": 4000},
            {"enemies": [("fast", 5)], "delay": 6000},
            {"enemies": [("normal", 3), ("tank", 1)], "delay": 5000},
            {"enemies": [("fast", 4), ("normal", 3)], "delay": 5000},
        ]
    },
    3: {
        "name": "星际堡垒",
        "name_en": "Fortress",
        "starting_resources": 400,
        "lives": 10,
        "waves": [
            {"enemies": [("normal", 5)], "delay": 3000},
            {"enemies": [("shield", 2), ("normal", 3)], "delay": 4000},
            {"enemies": [("fast", 6), ("tank", 1)], "delay": 5000},
            {"enemies": [("tank", 2), ("shield", 2)], "delay": 4000},
            {"enemies": [("normal", 4), ("fast", 4), ("tank", 1)], "delay": 3000},
        ]
    }
}

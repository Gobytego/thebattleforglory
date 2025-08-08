import random
import os
import time
import sys
import json # Import json for saving/loading

# Import platform-specific input modules
if os.name == 'nt': # Windows
    import msvcrt
else: # Unix-like (Linux, macOS)
    import tty
    import termios

# --- Game Constants ---
# These will be set dynamically based on game length choice
MAX_DUNGEON_LEVELS = 0 # Placeholder, will be overridden by user choice
FINAL_DUNGEON_LEVEL = 0 # Will be MAX_DUNGEON_LEVELS, set dynamically after choice

MAX_CHARACTER_LEVEL = 10
MAP_WIDTH = 20
MAP_HEIGHT = 10
NUM_WALLS_PER_LEVEL = 15 # New constant for the number of random walls

# ANSI escape codes for colors
COLORS = {
    "RED": "\033[91m",
    "GREEN": "\033[92m",
    "YELLOW": "\033[93m",
    "BLUE": "\033[94m",
    "MAGENTA": "\033[95m",
    "CYAN": "\033[96m",
    "WHITE": "\033[97m", # Added white
    "BLACK": "\033[30m", # Added black (might not show well on dark terminals)
    "DARK_BROWN": "\033[38;5;94m", # Specific ANSI code for dark brown
    "DARK_GREY": "\033[90m", # New color for Lich Lord
    "STONE_GREY": "\033[38;5;244m", # New color for Golem King
    "RESET": "\033[0m"
}
MONSTER_COLORS = ["RED", "GREEN", "YELLOW", "BLUE", "MAGENTA", "CYAN", "WHITE"] # Added white for monsters
DRAGON_COLORS = ["Green", "Blue", "Red", "Silver", "Gold", "Black"]

# ASCII Art for rewards
ORB_ASCII = """
      .---.
     /     \\
    |  .-.  |
    | |   | |
    |  `-'  |
     \     /
      `---`
"""

TREASURE_ASCII = """
     .-'''''-.
    /_________\\
   |___________|
   |  .-. .-.  |
   |  | | | |  |
   |  `-' `-'  |
   |___________|
    \\_________ /
     `-------`
"""

GAME_OVER_ASCII = """
   _______
  /       \\
 |  X   X  |
 |    V    |
 |  -----  |
  \_______/
   GAME OVER
   YOU FAILED
"""

DRAGON_BOSS_ASCII = """
                 /\\
                /  \\
               / /\\ \\
              / /  \\ \\
             | |    | |
             | | O O| |
             | |  V | |
             | |____| |
             |________|
             /        \\
            /__________\\
"""

WIZARD_BOSS_ASCII = """
        .-'''''-.
       /         \\
      |___________|
      |  .-. .-.  |
      |  | | | |  |
      |  `-' `-'  |
      |___________|
       \\_________ /
        `-------`
"""

LICH_LORD_ASCII = """
        _   _
       / \\ / \\
      |  o o  |
      |   -   |
      |_______|
     /         \\
    |           |
    |___________|
     \\_.-._.-._/
        |   |
        |---|
        |   |
        `---`
"""

GOLEM_KING_ASCII = """
      .--.--.
     /  /  \\  \\
    |  |    |  |
    |  |----|  |
    |  |    |  |
     \\  \\  /  /
      `--`--`
      /      \\
     |________|
     |        |
     |________|
"""

SOUL_GEM_ASCII = """
     .--.
    /    \\
   |  ()  |
   |      |
    \\____/
    / /\\ \\
   / /  \\ \\
  | |    | |
  `-'    `-'
"""

HEART_OF_MOUNTAIN_ASCII = """
      /\\
     /  \\
    |----|
    | /\\ |
    |/  \\|
    |----|
     \\  /
      \\/
"""

# --- Game Entities ---
class Entity:
    def __init__(self, name, hp, attack, defense, symbol):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.attack = attack
        self.defense = defense
        self.symbol = symbol
        self.x = 0
        self.y = 0

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp < 0:
            self.hp = 0

    def heal(self, amount):
        self.hp += amount
        if self.hp > self.max_hp:
            self.hp = self.max_hp

    def to_dict(self):
        return {
            "class": self.__class__.__name__, # Store class name for reconstruction
            "name": self.name,
            "max_hp": self.max_hp,
            "hp": self.hp,
            "attack": self.attack,
            "defense": self.defense,
            "symbol": self.symbol,
            "x": self.x,
            "y": self.y
        }

class Player(Entity):
    def __init__(self):
        super().__init__("Hero", 100, 10, 5, '@')
        self.level = 1
        self.experience = 0
        self.experience_to_next_level = 100
        self.inventory = {"Potion": 1} # Start with one potion

    def gain_experience(self, amount):
        self.experience += amount
        message(f"You gained {amount} experience points!")
        while self.experience >= self.experience_to_next_level and self.level < MAX_CHARACTER_LEVEL:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.max_hp += 20
        self.hp = self.max_hp # Fully heal on level up
        self.attack += 3
        self.defense += 1
        self.experience -= self.experience_to_next_level
        self.experience_to_next_level = int(self.experience_to_next_level * 1.5)
        message(f"*** You leveled up to Level {self.level}! ***")
        message(f"HP: {player.hp}, Attack: {player.attack}, Defense: {player.defense}")

    def use_potion(self):
        if self.inventory["Potion"] > 0:
            heal_amount = random.randint(20, 40)
            self.heal(heal_amount)
            self.inventory["Potion"] -= 1
            message(f"You used a Potion and healed {heal_amount} HP. You have {self.inventory['Potion']} Potion(s) left.")
            # Track potion usage
            game_records["potions_used"] += 1
            return True
        else:
            message("You don't have any Potions!")
            return False

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "level": self.level,
            "experience": self.experience,
            "experience_to_next_level": self.experience_to_next_level,
            "inventory": self.inventory
        })
        return data

    @classmethod
    def from_dict(cls, data):
        player = cls()
        player.name = data["name"]
        player.max_hp = data["max_hp"]
        player.hp = data["hp"]
        player.attack = data["attack"]
        player.defense = data["defense"]
        player.symbol = data["symbol"]
        player.x = data["x"]
        player.y = data["y"]
        player.level = data["level"]
        player.experience = data["experience"]
        player.experience_to_next_level = data["experience_to_next_level"]
        player.inventory = data["inventory"]
        return player


class Monster(Entity):
    def __init__(self, name, hp, attack, defense, xp_value, symbol, color_code):
        super().__init__(name, hp, attack, defense, symbol)
        self.xp_value = xp_value
        self.color_code = color_code # Store the ANSI color code

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "xp_value": self.xp_value,
            "color_code": self.color_code
        })
        return data

    @classmethod
    def from_dict(cls, data):
        # This generic monster from_dict will be used, Dragon and MasterWizard will override
        monster = cls(data["name"], data["max_hp"], data["attack"], data["defense"],
                      data["xp_value"], data["symbol"], data["color_code"])
        monster.hp = data["hp"]
        monster.x = data["x"]
        monster.y = data["y"]
        return monster

class Dragon(Monster):
    def __init__(self, color_name, hp, attack, defense, xp_value, symbol, color_code):
        super().__init__(f"{color_name} Dragon", hp, attack, defense, xp_value, symbol, color_code)
        self.color_name = color_name # Store color name for reconstruction

    def to_dict(self):
        data = super().to_dict()
        data["color_name"] = self.color_name
        return data

    @classmethod
    def from_dict(cls, data):
        dragon = cls(data["color_name"], data["max_hp"], data["attack"], data["defense"],
                     data["xp_value"], data["symbol"], data["color_code"])
        dragon.hp = data["hp"]
        dragon.x = data["x"]
        dragon.y = data["y"]
        return dragon

class MasterWizard(Monster):
    def __init__(self, name, hp, attack, defense, xp_value, symbol, color_code):
        super().__init__(name, hp, attack, defense, xp_value, symbol, color_code)

    @classmethod
    def from_dict(cls, data):
        wizard = cls(data["name"], data["max_hp"], data["attack"], data["defense"],
                     data["xp_value"], data["symbol"], data["color_code"])
        wizard.hp = data["hp"]
        wizard.x = data["x"]
        wizard.y = data["y"]
        return wizard

class LichLord(Monster):
    def __init__(self, name, hp, attack, defense, xp_value, symbol, color_code):
        super().__init__(name, hp, attack, defense, xp_value, symbol, color_code)

    @classmethod
    def from_dict(cls, data):
        lich = cls(data["name"], data["max_hp"], data["attack"], data["defense"],
                   data["xp_value"], data["symbol"], data["color_code"])
        lich.hp = data["hp"]
        lich.x = data["x"]
        lich.y = data["y"]
        return lich

class GolemKing(Monster):
    def __init__(self, name, hp, attack, defense, xp_value, symbol, color_code):
        super().__init__(name, hp, attack, defense, xp_value, symbol, color_code)

    @classmethod
    def from_dict(cls, data):
        golem = cls(data["name"], data["max_hp"], data["attack"], data["defense"],
                    data["xp_value"], data["symbol"], data["color_code"])
        golem.hp = data["hp"]
        golem.x = data["x"]
        golem.y = data["y"]
        return golem


# --- Game State ---
player = Player()
current_dungeon_level = 1
game_map = []
monsters_on_level = [] # Moved to global for easier access in monster turns
messages = []
game_won = False # New flag to track win condition
stairs_location = None # New global variable to store stairs (x, y) coordinates
final_boss_defeated_type = None # Stores "Dragon" or "Wizard" on win
game_type = "regular" # Stores "short", "regular", or "long"

# Game records for statistics
game_records = {
    "monsters_defeated": {},
    "bosses_defeated": {},
    "potions_collected": 0,
    "potions_used": 0,
    "levels_completed": 0,
    "games_played": 0,
    "games_won": 0,
    "games_lost": 0,
    "highest_player_level": 1
}

# --- Helper Functions ---
def clear_screen():
    # For Windows
    if os.name == 'nt':
        _ = os.system('cls')
    # For macOS and Linux
    else:
        _ = os.system('clear')

def message(text):
    messages.append(text)
    if len(messages) > 5: # Keep last 5 messages
        messages.pop(0)

def generate_dungeon_level():
    global game_map, monsters_on_level, stairs_location, game_type, FINAL_DUNGEON_LEVEL
    game_map = [['.' for _ in range(MAP_WIDTH)] for _ in range(MAP_HEIGHT)] # Re-initialize for each new level
    stairs_location = None # Reset stairs location for new level

    # Place random walls
    for _ in range(NUM_WALLS_PER_LEVEL):
        wall_x, wall_y = random.randint(0, MAP_WIDTH - 1), random.randint(0, MAP_HEIGHT - 1)
        # Ensure wall doesn't spawn on player's initial spot (though player is placed after walls)
        # or on a spot already occupied by another wall.
        while game_map[wall_y][wall_x] == '#':
            wall_x, wall_y = random.randint(0, MAP_WIDTH - 1), random.randint(0, MAP_HEIGHT - 1)
        game_map[wall_y][wall_x] = '#'


    # Place player
    player.x = random.randint(0, MAP_WIDTH - 1)
    player.y = random.randint(0, MAP_HEIGHT - 1)
    # Ensure player doesn't spawn on a wall
    while game_map[player.y][player.x] == '#':
        player.x = random.randint(0, MAP_WIDTH - 1)
        player.y = random.randint(0, MAP_HEIGHT - 1)


    monsters_on_level = []

    # Handle final boss level
    if current_dungeon_level == FINAL_DUNGEON_LEVEL:
        clear_screen()
        # All final bosses are now random, regardless of game type
        ALL_FINAL_BOSS_TYPES = [MasterWizard, LichLord, GolemKing] # Exclude Dragon if it's an intermediate boss
        if game_type != "long": # For short/regular, Dragon can be a final boss
            ALL_FINAL_BOSS_TYPES.append(Dragon)
        
        ChosenBossClass = random.choice(ALL_FINAL_BOSS_TYPES)

        if ChosenBossClass == Dragon:
            dragon_color_name = random.choice(DRAGON_COLORS)
            boss = Dragon(dragon_color_name, 250, 25, 15, 500, 'D', COLORS["RED"])
            print(COLORS["RED"] + DRAGON_BOSS_ASCII + COLORS["RESET"])
            print(COLORS["RED"] + f"A colossal {dragon_color_name} Dragon stirs from its slumber, blocking your path!" + COLORS["RESET"])
            message(f"A fearsome {dragon_color_name} Dragon guards the final chamber!")
        elif ChosenBossClass == MasterWizard:
            boss = MasterWizard("Master Wizard", 200, 20, 10, 400, 'W', COLORS["MAGENTA"])
            print(COLORS["MAGENTA"] + WIZARD_BOSS_ASCII + COLORS["RESET"])
            print(COLORS["MAGENTA"] + "An ancient evil stirs... The Master Wizard prepares for battle!" + COLORS["RESET"])
            message("The powerful Master Wizard stands in your way!")
        elif ChosenBossClass == LichLord:
            boss = LichLord("Lich Lord", 280, 28, 18, 700, 'L', COLORS["DARK_GREY"])
            print(COLORS["DARK_GREY"] + LICH_LORD_ASCII + COLORS["RESET"])
            print(COLORS["DARK_GREY"] + "A skeletal Lich Lord rises from the shadows, his eyes burning with arcane power!" + COLORS["RESET"])
            message("The terrifying Lich Lord blocks your escape!")
        elif ChosenBossClass == GolemKing:
            boss = GolemKing("Golem King", 350, 22, 25, 800, 'G', COLORS["STONE_GREY"])
            print(COLORS["STONE_GREY"] + GOLEM_KING_ASCII + COLORS["RESET"])
            print(COLORS["STONE_GREY"] + "The earth trembles as the colossal Golem King awakens, a mountain of stone and fury!" + COLORS["RESET"])
            message("The formidable Golem King stands as the final guardian!")
        time.sleep(3) # Pause to let the player see the boss reveal

        boss_x, boss_y = player.x, player.y
        # Ensure boss doesn't spawn on player or a wall
        while (boss_x == player.x and boss_y == player.y) or game_map[boss_y][boss_x] == '#':
            boss_x = random.randint(0, MAP_WIDTH - 1)
            boss_y = random.randint(0, MAP_HEIGHT - 1)
        boss.x = boss_x
        boss.y = boss_y
        monsters_on_level.append(boss) # Added this line to make the boss appear on the map
        message(f"The {boss.name} has appeared at ({boss.x}, {boss.y})!")


    # Handle intermediate boss for "long" game (Dragon on Level 5)
    elif game_type == "long" and current_dungeon_level == 5:
        clear_screen()
        dragon_color_name = random.choice(DRAGON_COLORS)
        # Intermediate Dragon stats: slightly less than final dragon, but still strong
        boss = Dragon(dragon_color_name, 200, 20, 10, 300, 'D', COLORS["RED"])
        print(COLORS["RED"] + DRAGON_BOSS_ASCII + COLORS["RESET"])
        print(COLORS["RED"] + f"The ground trembles as a {dragon_color_name} Dragon descends upon you!" + COLORS["RESET"])
        message(f"A mighty {dragon_color_name} Dragon blocks your path!")
        time.sleep(3) # Pause to let the player see the boss reveal

        boss_x, boss_y = player.x, player.y
        while (boss_x == player.x and boss_y == player.y) or game_map[boss_y][boss_x] == '#':
            boss_x = random.randint(0, MAP_WIDTH - 1)
            boss_y = random.randint(0, MAP_HEIGHT - 1)
        boss.x = boss_x
        boss.y = boss_y
        monsters_on_level.append(boss)
        message(f"The {boss.name} has appeared at ({boss.x}, {boss.y})!")


    else: # Regular dungeon levels
        # Define a list of possible monster types with their symbols
        MONSTER_TYPES = [
            ("Goblin", 'g'),
            ("Orc", 'o'),
            ("Slime", 's'),
            ("Skeleton", 'k'),
            ("Zombie", 'z'),
            ("Spider", 'p'),
            ("Bat", 'b')
            
        ]

        # Place monsters
        num_monsters = random.randint(current_dungeon_level + 1, current_dungeon_level + 3) # Increased monster count
        for _ in range(num_monsters):
            monster_name_base, monster_symbol = random.choice(MONSTER_TYPES)

            # Randomize stats based on current dungeon level
            hp_base = 20 + current_dungeon_level * 10
            attack_base = 5 + current_dungeon_level * 2
            defense_base = 1 + current_dungeon_level * 0.5
            xp_base = 20 + current_dungeon_level * 10

            hp = random.randint(hp_base - 5, hp_base + 10)
            attack = random.randint(attack_base - 1, attack_base + 2)
            defense = random.randint(int(defense_base), int(defense_base + 1))
            xp_value = random.randint(xp_base - 10, xp_base + 20)

            # Choose a random color for the monster
            monster_color_name = random.choice(MONSTER_COLORS)
            monster_color_code = COLORS[monster_color_name]

            monster = Monster(monster_name_base, hp, attack, defense, xp_value, monster_symbol, monster_color_code)

            mon_x, mon_y = player.x, player.y
            # Ensure monster doesn't spawn on player, other monsters, or a wall
            while ((mon_x == player.x and mon_y == player.y) or
                   any(m.x == mon_x and m.y == mon_y for m in monsters_on_level) or
                   game_map[mon_y][mon_x] == '#'):
                mon_x = random.randint(0, MAP_WIDTH - 1)
                mon_y = random.randint(0, MAP_HEIGHT - 1)
            monster.x = mon_x
            monster.y = mon_y
            monsters_on_level.append(monster)
    return monsters_on_level

def draw_game():
    clear_screen()
    print("--- The Battle for Glory ---")
    # Display "Final Dungeon" when on the boss level
    if current_dungeon_level == FINAL_DUNGEON_LEVEL:
        print("Dungeon Level: FINAL DUNGEON!")
    elif game_type == "long" and current_dungeon_level == 5:
        print("Dungeon Level: DRAGON'S LAIR (Level 5)")
    else:
        print(f"Dungeon Level: {current_dungeon_level}/{MAX_DUNGEON_LEVELS}")
    print("-" * (MAP_WIDTH * 2 + 5))


    # Draw map
    for y in range(MAP_HEIGHT):
        row_display = []
        for x in range(MAP_WIDTH):
            # Prioritize drawing order: Player > Monster > Stairs > Wall > Map content (empty)
            if player.x == x and player.y == y:
                row_display.append(player.symbol)
            else:
                found_entity = False
                for monster in monsters_on_level:
                    if monster.is_alive() and monster.x == x and monster.y == y:
                        # Apply color to monster symbol
                        row_display.append(f"{monster.color_code}{monster.symbol}{COLORS['RESET']}")
                        found_entity = True
                        break
                if not found_entity and stairs_location is not None and stairs_location[0] == x and stairs_location[1] == y:
                    # Make stairs yellow
                    row_display.append(f"{COLORS['YELLOW']}>{COLORS['RESET']}")
                elif not found_entity and game_map[y][x] == '#':
                    # Make walls dark brown
                    row_display.append(f"{COLORS['DARK_BROWN']}#{COLORS['RESET']}")
                elif not found_entity:
                    row_display.append(game_map[y][x]) # Fallback to map content (empty)
        print(" ".join(row_display))

    print("-" * (MAP_WIDTH * 2 + 5))

    # Player Stats
    print("\n--- Player Stats ---")
    print(f"Name: {player.name} (Level {player.level}/{MAX_CHARACTER_LEVEL})")
    print(f"HP: {player.hp}/{player.max_hp}")
    print(f"Attack: {player.attack}")
    print(f"Defense: {player.defense}")
    print(f"Experience: {player.experience}/{player.experience_to_next_level}")
    print(f"Potions: {player.inventory.get('Potion', 0)}")

    # Messages
    print("\n--- Messages ---")
    for msg in messages:
        print(msg)
    print("-" * (MAP_WIDTH * 2 + 5))

def get_player_action():
    """Reads a single character input."""
    # Updated prompt: Removed 's to save, l to load'
    print("\nWhat do you do? (w/a/s/d to move, u for use item, Ctrl+X to save & exit, r for records)")
    char = ''
    if os.name == 'nt':
        char = msvcrt.getch().decode('utf-8').lower()
    else:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            char = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    
    # Check for Ctrl+X (ASCII ETX is \x03, ASCII EOT is \x04, ASCII CAN is \x18)
    if char == '\x18': # Ctrl+X
        return 'quit_save'
    return char

def handle_movement(dx, dy):
    global current_dungeon_level, monsters_on_level, stairs_location, game_won

    new_x, new_y = player.x + dx, player.y + dy

    if not (0 <= new_x < MAP_WIDTH and 0 <= new_y < MAP_HEIGHT):
        message("You hit a wall!")
        return False

    # Check if the new position is a wall
    if game_map[new_y][new_x] == '#':
        message("You hit a wall!")
        return False

    # Check for stairs at the new position FIRST
    if stairs_location is not None and new_x == stairs_location[0] and new_y == stairs_location[1]:
        if not any(m.is_alive() for m in monsters_on_level):
            if current_dungeon_level == MAX_DUNGEON_LEVELS:
                current_dungeon_level = FINAL_DUNGEON_LEVEL
                message(f"You feel a powerful presence as you descend into the final chamber!")
            else:
                current_dungeon_level += 1
                message(f"You descend to Dungeon Level {current_dungeon_level}!")
                game_records["levels_completed"] += 1 # Track levels completed

            monsters_on_level = generate_dungeon_level()
            player.inventory["Potion"] = player.inventory.get("Potion", 0) + 1
            game_records["potions_collected"] += 1 # Track potions collected
            message("You found a Potion!")
            apply_stat_boost()
            time.sleep(1)
            return True

        else:
            message("You must defeat all monsters before descending!")
            pass  # The code will now continue to the next check

    # Check for monster at the new position
    for monster in monsters_on_level:
        if monster.is_alive() and monster.x == new_x and monster.y == new_y:
            message(f"You encountered a {monster.name}!")
            combat(player, monster)
            return True

    # Move if empty space
    if game_map[new_y][new_x] == '.':
        player.x = new_x
        player.y = new_y
        message("You moved.")
        return True
    else:
        # This else block should ideally not be reached if walls are handled first
        # and monsters are handled, but keeping it as a fallback.
        message("You can't move there.")
        return False

def combat(attacker, defender):
    global game_won, final_boss_defeated_type, current_dungeon_level, monsters_on_level, game_type, FINAL_DUNGEON_LEVEL
    message(f"{attacker.name} attacks {defender.name}!")
    damage = max(0, attacker.attack - defender.defense)
    defender.take_damage(damage)
    message(f"{defender.name} takes {damage} damage. HP: {defender.hp}/{defender.max_hp}")

    if not defender.is_alive():
        message(f"{defender.name} was defeated!")
        if isinstance(defender, Monster):
            player.gain_experience(defender.xp_value)
            
            # Track defeated monsters/bosses
            if isinstance(defender, (Dragon, MasterWizard, LichLord, GolemKing)):
                game_records["bosses_defeated"][defender.name] = game_records["bosses_defeated"].get(defender.name, 0) + 1
            else:
                game_records["monsters_defeated"][defender.name] = game_records["monsters_defeated"].get(defender.name, 0) + 1


            # Check if the defeated monster is the final boss
            if current_dungeon_level == FINAL_DUNGEON_LEVEL:
                game_won = True
                if isinstance(defender, Dragon):
                    final_boss_defeated_type = "Dragon"
                elif isinstance(defender, MasterWizard):
                    final_boss_defeated_type = "Wizard"
                elif isinstance(defender, LichLord):
                    final_boss_defeated_type = "LichLord"
                elif isinstance(defender, GolemKing):
                    final_boss_defeated_type = "GolemKing"
            # Check if the defeated monster is the intermediate boss for "long" game
            elif game_type == "long" and current_dungeon_level == 5 and isinstance(defender, Dragon):
                message("You defeated the Dragon! The path forward opens!")
                current_dungeon_level += 1 # Advance to the next level (Level 6)
                monsters_on_level = generate_dungeon_level() # Generate new level
                player.inventory["Potion"] = player.inventory.get("Potion", 0) + 1
                game_records["potions_collected"] += 1 # Track potions collected
                message("You found a Potion!")
                apply_stat_boost()
                time.sleep(2)
        return True # Defender defeated
    return False # Combat continues

def handle_monster_turns():
    global monsters_on_level
    alive_monsters = [m for m in monsters_on_level if m.is_alive()]
    for monster in alive_monsters:
        # Simple monster AI: if adjacent to player, attack. Otherwise, try to move towards player.
        if abs(monster.x - player.x) <= 1 and abs(monster.y - player.y) <= 1:
            combat(monster, player)
            if not player.is_alive():
                return # Player died, stop monster turns
        else:
            # Determine direction towards player
            dx = 0
            if monster.x < player.x:
                dx = 1
            elif monster.x > player.x:
                dx = -1

            dy = 0
            if monster.y < player.y:
                dy = 1
            elif monster.y > player.y:
                dy = -1

            new_mon_x, new_mon_y = monster.x + dx, monster.y + dy

            # Check if new position is valid and not occupied by another monster, player, or a wall
            is_occupied = False
            # Check for other monsters
            for other_monster in alive_monsters:
                if other_monster != monster and other_monster.x == new_mon_x and other_monster.y == new_mon_y:
                    is_occupied = True
                    break
            # Check for player (monsters won't move onto player, they'll attack if adjacent)
            if new_mon_x == player.x and new_mon_y == player.y:
                is_occupied = True
            # Check for walls
            if 0 <= new_mon_y < MAP_HEIGHT and 0 <= new_mon_x < MAP_WIDTH and game_map[new_mon_y][new_mon_x] == '#':
                is_occupied = True


            # Check if new position is a wall, stairs, or other non-empty cell (monsters can't move through these)
            if (0 <= new_mon_x < MAP_WIDTH and 0 <= new_mon_y < MAP_HEIGHT and game_map[new_mon_y][new_mon_x] == '#') or \
               (stairs_location is not None and new_mon_x == stairs_location[0] and new_mon_y == stairs_location[1]):
                is_occupied = True # Treat non-empty cells as occupied for movement purposes

            if 0 <= new_mon_x < MAP_WIDTH and 0 <= new_mon_y < MAP_HEIGHT and not is_occupied:
                monster.x = new_mon_x
                monster.y = new_mon_y
                message(f"{monster.name} moves.")
            # else: monster is blocked or already adjacent to player (handled by attack logic)

def place_stairs_if_cleared():
    """Places stairs on the map if all monsters are defeated and stairs are not yet placed."""
    global stairs_location, current_dungeon_level, MAX_DUNGEON_LEVELS, game_type
    # Don't place stairs on the intermediate boss level for "long" game, as transition is automatic
    is_intermediate_boss_level_long_game = (game_type == "long" and current_dungeon_level == 5)

    if not any(m.is_alive() for m in monsters_on_level) and \
       current_dungeon_level < MAX_DUNGEON_LEVELS and \
       stairs_location is None and \
       not is_intermediate_boss_level_long_game:
        # Find a random empty spot for stairs
        stairs_x, stairs_y = -1, -1
        while True:
            stairs_x = random.randint(0, MAP_WIDTH - 1)
            stairs_y = random.randint(0, MAP_HEIGHT - 1)
            # Ensure stairs are not on player or any remaining monster or a wall
            if not (stairs_x == player.x and stairs_y == player.y) and \
               not any(m.is_alive() and m.x == stairs_x and m.y == stairs_y for m in monsters_on_level) and \
               game_map[stairs_y][stairs_x] == '.': # Ensure it's an empty spot
                stairs_location = (stairs_x, stairs_y)
                message(f"The stairs down (>) has appeared at ({stairs_x}, {stairs_y})!")
                break

def apply_stat_boost():
    """Applies a random stat boost to the player."""
    boost_type = random.choice(["hp", "attack"])
    if boost_type == "hp":
        boost_amount = random.randint(10, 25)
        player.max_hp += boost_amount
        player.hp = player.max_hp # Also heal to new max HP
        message(f"You found a Stat Boost Potion! Your Max HP increased by {boost_amount}!")
    else: # attack
        boost_amount = random.randint(1, 3)
        player.attack += boost_amount
        message(f"You found a Stat Boost Potion! Your Attack increased by {boost_amount}!")
    time.sleep(1) # Pause to let player read the boost message

# --- Save/Load Functions ---
SAVE_FILE = "rpglite_save.json"

def save_game():
    global player, current_dungeon_level, monsters_on_level, stairs_location, game_won, final_boss_defeated_type, game_type, MAX_DUNGEON_LEVELS, FINAL_DUNGEON_LEVEL, game_map, game_records

    game_state = {
        "player": player.to_dict(),
        "current_dungeon_level": current_dungeon_level,
        "monsters_on_level": [m.to_dict() for m in monsters_on_level],
        "stairs_location": stairs_location,
        "game_won": game_won,
        "final_boss_defeated_type": final_boss_defeated_type,
        "game_type": game_type,
        "MAX_DUNGEON_LEVELS": MAX_DUNGEON_LEVELS,
        "FINAL_DUNGEON_LEVEL": FINAL_DUNGEON_LEVEL,
        "messages": messages, # Save current messages
        "game_map": game_map, # Save the game map
        "game_records": game_records # Save game records
    }

    try:
        with open(SAVE_FILE, 'w') as f:
            json.dump(game_state, f, indent=4)
        message("Game saved successfully!")
        return True
    except Exception as e:
        message(f"Error saving game: {e}")
        return False

def load_game():
    global player, current_dungeon_level, monsters_on_level, stairs_location, game_won, final_boss_defeated_type, game_type, MAX_DUNGEON_LEVELS, FINAL_DUNGEON_LEVEL, messages, game_map, game_records

    if not os.path.exists(SAVE_FILE):
        print("No saved game found.")
        return False

    try:
        with open(SAVE_FILE, 'r') as f:
            game_state = json.load(f)

        # Reconstruct Player
        player_data = game_state["player"]
        player.name = player_data["name"]
        player.max_hp = player_data["max_hp"]
        player.hp = player_data["hp"]
        player.attack = player.attack
        player.defense = player.defense
        player.symbol = player_data["symbol"]
        player.x = player_data["x"]
        player.y = player_data["y"]
        player.level = player_data["level"]
        player.experience = player_data["experience"]
        player.experience_to_next_level = player_data["experience_to_next_level"]
        player.inventory = player_data["inventory"]

        # Reconstruct Monsters
        monsters_on_level = []
        for m_data in game_state["monsters_on_level"]:
            monster_class_name = m_data.get("class", "Monster") # Default to Monster if class not found (for old saves)
            if monster_class_name == "Dragon":
                monster = Dragon.from_dict(m_data)
            elif monster_class_name == "MasterWizard":
                monster = MasterWizard.from_dict(m_data)
            elif monster_class_name == "LichLord": # Added for LichLord
                monster = LichLord.from_dict(m_data)
            elif monster_class_name == "GolemKing": # Added for GolemKing
                monster = GolemKing.from_dict(m_data)
            else: # Default to generic Monster
                monster = Monster.from_dict(m_data)
            monsters_on_level.append(monster)

        # Restore other global variables
        current_dungeon_level = game_state["current_dungeon_level"]
        stairs_location = game_state["stairs_location"]
        game_won = game_state["game_won"]
        final_boss_defeated_type = game_state["final_boss_defeated_type"]
        game_type = game_state["game_type"]
        MAX_DUNGEON_LEVELS = game_state["MAX_DUNGEON_LEVELS"]
        FINAL_DUNGEON_LEVEL = game_state["FINAL_DUNGEON_LEVEL"]
        messages.clear() # Clear existing messages
        messages.extend(game_state.get("messages", [])) # Restore saved messages
        game_map = game_state["game_map"] # Restore the game map
        # Safely load game_records, providing a default if not found (for compatibility with older saves)
        # Ensure new keys are initialized if not present in the loaded save
        loaded_records = game_state.get("game_records", {})
        game_records.update({
            "monsters_defeated": loaded_records.get("monsters_defeated", {}),
            "bosses_defeated": loaded_records.get("bosses_defeated", {}),
            "potions_collected": loaded_records.get("potions_collected", 0),
            "potions_used": loaded_records.get("potions_used", 0),
            "levels_completed": loaded_records.get("levels_completed", 0),
            "games_played": loaded_records.get("games_played", 0),
            "games_won": loaded_records.get("games_won", 0),
            "games_lost": loaded_records.get("games_lost", 0),
            "highest_player_level": loaded_records.get("highest_player_level", 1)
        })

        message("Game loaded successfully!")
        return True
    except Exception as e:
        print(f"Error loading game: {e}")
        return False

# --- Records Screen Functions ---
def display_records():
    clear_screen()
    print("--- Your Heroic Records ---")
    print("-" * (MAP_WIDTH * 2 + 5))

    print("\n** Enemies Defeated **")
    if not game_records["monsters_defeated"]:
        print("  No monsters defeated yet!")
    else:
        for monster_name, count in game_records["monsters_defeated"].items():
            print(f"  {monster_name}: {count}")

    print("\n** Bosses Vanquished **")
    if not game_records["bosses_defeated"]:
        print("  No bosses defeated yet!")
    else:
        for boss_name, count in game_records["bosses_defeated"].items():
            print(f"  {boss_name}: {count}")

    print("\n** Items & Progress **")
    print(f"  Potions Collected: {game_records['potions_collected']}")
    print(f"  Potions Used: {game_records['potions_used']}")
    print(f"  Dungeon Levels Completed: {game_records['levels_completed']}")
    print(f"  Games Played: {game_records['games_played']}")
    print(f"  Games Won: {game_records['games_won']}")
    print(f"  Games Lost (Deaths): {game_records['games_lost']}")
    print(f"  Highest Player Level: {game_records['highest_player_level']}")


    print("\n" + "-" * (MAP_WIDTH * 2 + 5))
    print(" (m) to Main Menu | (c) to Clear Records")
    
    while True:
        record_action = get_player_action().strip().lower()
        if record_action == 'm':
            break # Exit records screen
        elif record_action == 'c':
            confirm_clear_records()
            # After confirming or denying clear, redisplay records before breaking
            display_records() # Call display_records again to refresh the view
            break # Exit records screen after attempting to clear
        else:
            print("Invalid choice. Press 'm' to return or 'c' to clear records.")
            time.sleep(0.5) # Small pause

def confirm_clear_records():
    clear_screen()
    print("--- Clear Records ---")
    print("-" * (MAP_WIDTH * 2 + 5))
    print("\nAre you sure you want to clear ALL your records?")
    print("This action cannot be undone. (y/n)")
    
    while True:
        confirmation = get_player_action().strip().lower()
        if confirmation == 'y':
            reset_records()
            print("\nRecords cleared successfully!")
            time.sleep(1.5)
            break
        elif confirmation == 'n':
            print("\nRecords not cleared. Returning to records screen.")
            time.sleep(1.5)
            break
        else:
            print("Invalid input. Please enter 'y' or 'n'.")
            time.sleep(0.5)

def reset_records():
    global game_records
    game_records = {
        "monsters_defeated": {},
        "bosses_defeated": {},
        "potions_collected": 0,
        "potions_used": 0,
        "levels_completed": 0,
        "games_played": 0,
        "games_won": 0,
        "games_lost": 0,
        "highest_player_level": 1
    }

# --- Main Game Loop ---
def game():
    global current_dungeon_level, monsters_on_level, game_won, final_boss_defeated_type, MAX_DUNGEON_LEVELS, FINAL_DUNGEON_LEVEL, game_type, game_map, game_records

    # ASCII art for the title screen
    TITLE_ART = """
==================================
     The Battle for Glory!
==================================
"""
    # Attempt to load records at the very start of the game execution
    # This ensures records are loaded even before the main menu loop starts
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, 'r') as f:
                loaded_state = json.load(f)
                loaded_records = loaded_state.get("game_records", {})
                game_records.update({
                    "monsters_defeated": loaded_records.get("monsters_defeated", {}),
                    "bosses_defeated": loaded_records.get("bosses_defeated", {}),
                    "potions_collected": loaded_records.get("potions_collected", 0),
                    "potions_used": loaded_records.get("potions_used", 0),
                    "levels_completed": loaded_records.get("levels_completed", 0),
                    "games_played": loaded_records.get("games_played", 0),
                    "games_won": loaded_records.get("games_won", 0),
                    "games_lost": loaded_records.get("games_lost", 0),
                    "highest_player_level": loaded_records.get("highest_player_level", 1)
                })
        except Exception as e:
            print(f"Error loading initial game records: {e}")
            # If loading fails, records will remain at their default values
            pass

    # Print initial welcome and game mode choices directly to the console.
    while True: # Loop for main menu
        clear_screen()
        print(TITLE_ART)
        print("Welcome to The Battle for Glory!")
        print("Would you like to") 
        print("(n)ew game")
        print("(l)oad game")
        print("view (r)ecords?")
        print("-" * (MAP_WIDTH * 2 + 5)) # Add a separator for better readability


        # Loop for new game or load game choice
        choice = get_player_action().strip().lower()
        if choice == 'n':
            clear_screen() # Clear screen for the next menu
            print(TITLE_ART) # Display title art again
            print("\nHow long would you like to play?")
            print("Choose: (s)hort (3 levels + boss), (r)egular (5 levels + boss), (l)ong (10 levels + 2 bosses)")
            print("-" * (MAP_WIDTH * 2 + 5)) # Separator
            while True: # Inner loop for game length choice
                game_length_choice = get_player_action().strip().lower()
                if game_length_choice == 's':
                    MAX_DUNGEON_LEVELS = 3
                    game_type = "short"
                    break
                elif game_length_choice == 'r':
                    MAX_DUNGEON_LEVELS = 5
                    game_type = "regular"
                    break
                elif game_length_choice == 'l':
                    MAX_DUNGEON_LEVELS = 10
                    game_type = "long"
                    break
                else:
                    print("Invalid choice. Please enter 's', 'r', or 'l'.")
            print(f"You chose a {game_type} game!")
            time.sleep(1)
            
            # --- New Game Setup (Moved here) ---
            player.__init__() # Re-initialize player stats
            current_dungeon_level = 1
            game_won = False
            final_boss_defeated_type = None
            monsters_on_level = generate_dungeon_level() # Generate first dungeon level AFTER MAX_DUNGEON_LEVELS is set
            player.inventory["Potion"] = player.inventory.get("Potion", 0) + 1
            game_records["potions_collected"] += 1 # Track potions collected at start
            message("You found a Potion!")
            message(f"Entering Dungeon Level {current_dungeon_level}...")
            
            game_records["games_played"] += 1 # Increment games played for this new game
            
            time.sleep(1)
            break # Exit main menu loop to start game
        elif choice == 'l':
            if load_game():
                print("Game loaded!")
                time.sleep(1)
                break # Exit main menu loop if game loaded successfully
            else:
                print("Returning to main menu...")
                time.sleep(1)
                continue # Go back to main menu prompt
        elif choice == 'r':
            display_records()
            continue # Go back to main menu prompt after viewing records
        elif choice == 'quit_save': # Handle Ctrl+X at main menu
            print("Exiting game...")
            save_game() # Save records before exiting
            sys.exit() # Exit the program
        else:
            print("Invalid choice. Please enter 'n' for new game, 'l' for load game, or 'r' for records.")
            time.sleep(1)

    # Set FINAL_DUNGEON_LEVEL after MAX_DUNGEON_LEVELS is determined by user choice or loaded game
    FINAL_DUNGEON_LEVEL = MAX_DUNGEON_LEVELS # Boss is on the MAX_DUNGEON_LEVEL itself


    message(f"Reach Dungeon Level {MAX_DUNGEON_LEVELS} to face the final challenge!")


    while player.is_alive() and not game_won: # Loop continues as long as player is alive and game not won
        draw_game()

        # Check for win condition (final boss defeated)
        if current_dungeon_level == FINAL_DUNGEON_LEVEL and not any(m.is_alive() for m in monsters_on_level):
            game_won = True
            break # Exit the game loop immediately

        # Store current level before player action to detect level changes (e.g., intermediate boss defeat)
        level_at_start_of_turn = current_dungeon_level

        action_char = get_player_action() # Get a single character input

        action_taken = False
        if action_char == 'w':
            action_taken = handle_movement(0, -1)
        elif action_char == 's': # 's' is now exclusively for moving down
            action_taken = handle_movement(0, 1)
        elif action_char == 'a':
            action_taken = handle_movement(-1, 0)
        elif action_char == 'd':
            action_taken = handle_movement(1, 0)
        elif action_char == 'u':
            action_taken = player.use_potion()
        elif action_char == 'quit_save': # Handle Ctrl+X (save and exit)
            message("Saving game and exiting...")
            save_game()
            sys.exit() # Exit the program
        else:
            message(f"Invalid action '{action_char}'. Try again.")
            action_taken = False

        # After each individual player action (if valid), monsters take their turn
        if action_taken:
            # If the current dungeon level changed during the player's action (e.g., intermediate boss defeated),
            # skip monster turns for this iteration and redraw the new level.
            if current_dungeon_level != level_at_start_of_turn:
                continue # Go to the next loop iteration to redraw the new level

            # Only handle monster turns and stairs placement if player is still alive and game not won.
            if player.is_alive() and not game_won:
                handle_monster_turns()
                place_stairs_if_cleared() # Check if stairs should appear after monster turns

                if not player.is_alive(): # Check if player died during monster turns
                    break # Player died, end game loop

    draw_game() # Final draw after loop ends

    # Update win/loss and highest level records
    if game_won: # Check the new game_won flag for victory
        game_records["games_won"] += 1
        print("\n" + COLORS["GREEN"] + "*** VICTORY! ***" + COLORS["RESET"])
        print("\n" + COLORS["GREEN"] + "The dungeon trembles, and a blinding light engulfs you!" + COLORS["RESET"])
        if final_boss_defeated_type == "Dragon":
            print("\nYou have vanquished the mighty Dragon, its hoard now yours to claim!")
            print(TREASURE_ASCII)
            print("The kingdom rejoices in your name, for you have brought untold riches and peace!")
        elif final_boss_defeated_type == "Wizard":
            print("\nYou have defeated the Malevolent Master Wizard, and the ancient magic orb is finally safe!")
            print(ORB_ASCII)
            print("The land is freed from his dark influence, and balance is restored!")
        elif final_boss_defeated_type == "LichLord":
            print("\nYou have banished the Lich Lord back to the abyss, and his dark magic fades!")
            print(SOUL_GEM_ASCII) # New item for Lich Lord
            print("The lands are safe from his spectral grasp, and the living can rest easy!")
        elif final_boss_defeated_type == "GolemKing":
            print("\nYou have shattered the Golem King, and his stony reign is over!")
            print(HEART_OF_MOUNTAIN_ASCII) # New item for Golem King
            print("The earth breathes a sigh of relief, and its treasures are now accessible!")
        print("\n" + COLORS["GREEN"] + "Your legend will be sung for generations!" + COLORS["RESET"])
    else:
        game_records["games_lost"] += 1
        print("\n" + COLORS["RED"] + GAME_OVER_ASCII + COLORS["RESET"])
        print("\n" + COLORS["RED"] + "Your journey ends here. The darkness consumes all." + COLORS["RESET"])
        print(COLORS["RED"] + "The dungeon claims another victim, and your quest fades into forgotten history." + COLORS["RESET"])
        print("\n" + COLORS["RED"] + "Better luck in the next life, hero..." + COLORS["RESET"])
    
    game_records["highest_player_level"] = max(game_records["highest_player_level"], player.level)
    print("\nThanks for playing!")

    # Save records before returning to main menu
    save_game()

    print("\nReturning to main menu in 3 seconds...")
    time.sleep(3)
    game() # Call game() again to return to the main menu

if __name__ == "__main__":
    game()

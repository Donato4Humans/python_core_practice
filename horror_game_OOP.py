from datetime import datetime
from  typing import List, Dict
import random

# logger
def log_action(func):
    def wrapper(*args, **kwargs):
        info = f"\n[LOG {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ACTION: {func.__name__}\n ARGS: {args} \n KWARGS: {kwargs}"
        print(info)
        with open("log.txt", "a", encoding="utf-8") as file:
            file.write(info)

        result = func(*args, **kwargs)
        return result
    return wrapper

# Castle room CLASS
class Room:
    def __init__(self, room_id: int, name: str, description: str, connections: List[int], contains_key: bool = False):
        self.room_id = room_id
        self.name = name
        self.description = description
        self.connections = connections
        self.__contains_key = contains_key

    # def get_name(self) -> str:
    #     return self.name
    # def get_description(self) -> str:
    #     return self.description
    # def get_connections(self) -> List[int]:
    #     return self.connections

    @property
    def exits(self) -> Dict[str, int]:
        directions = ["North", "East", "South", "West"]
        return {directions[i]: self.connections[i] for i in range(4) if self.connections[i] >= 0}

    def has_key(self) -> bool:
        return self.__contains_key

    def remove_key(self) -> bool:
        if self.__contains_key:
            self.__contains_key = False
            return True
        return False

    def __str__(self):
        return f"[{self.room_id}] {self.name}"
    def __repr__(self):
        return f"Room({self.room_id}, '{self.name}'"


class Player:
    def __init__(self, start_room: int = 0):
        self.current_room = start_room
        self.keys = 0

    @property
    def has_enough_keys(self) -> bool:
        return self.keys >= 2


class Ghost:
    def __init__(self, start_room: int = 2):
        self.current_room = start_room

    def move(self, castle: List[Room]):
        possible = [i for i in castle[self.current_room].connections if i >= 0]
        if possible:
            self.current_room = random.choice(possible)


# MAIN GAME CLASS
class HauntedCastleGame:
    def __init__(self):
        self.castle: List[Room] = self._generate_castle()
        self.player: Player = Player()
        self.ghost: Ghost = Ghost()
        self.game_over: bool = False
        self.won: bool = False

    def _generate_castle(self) -> List[Room]:
#         simple proc generation
        rooms: List[Room] = [
    Room(0,
         "Hallway",
         "long, with sinister portraits on the walls",
         [-1, 1, 3, -1],),
    Room(1,
         "Study",
         "illuminated by a beam of light coming through a cracked window",
         [-1, 2, -1, 0]),
    Room(2,
         "Library",
         "littered with books scattered across the floor",
         [-1, -1, -1, 1],
         True),
    Room(3,
         "Kitchen",
         "covered in mold, a musty smell hangs in the air",
         [0, 4, 5, -1],
         True),
    Room(4,
         "Cellar",
         "dark and looks like cave",
         [-1, -1, 6, 3]),
    Room(5,
         "Courtyard",
         "small, three gargoyle statues stand out in it",
         [3, 6, -1, -1]),
    Room(6,
         "Garden",
         "overgrown, drowning in tangled rose blooms and blackberry bushes. In the thicket, something metallic and massive with two openings, resembling a gate, is visible.",
         [4, -1, -1, 5])
        ]
        return rooms

    @log_action
    def show_room(self):
        room = self.castle[self.player.current_room]
        print(f"\nYou are now in {room.name}.")
        print(f"It is {room.description}.")
        print(f"From here you can go: \n" + " or ".join(room.exits.keys()))
        if room.has_key():
            print("\n-> You see something shiny on the floor!")
        if room.room_id == 6:
            print("\n-> Looks like gates or something...")

    def show_mini_map(self):
        """Accurate ASCII mini-map"""
        print("\n" + "="*60)
        print("                    HAUNTED CASTLE MAP")
        print("="*60)

        map_template = [
            "                 [2] Library",
            "                       |",
            "                 [1] Study",
            "                       |",
            "               [0] Hallway —— [3] Kitchen",
            "                                     |",
            "                        [5] Courtyard  [4] Cellar",
            "                                |          |",
            "                               [6] Garden ————",
        ]

        # Current positions
        pos = {i: " " for i in range(7)}
        pos[self.player.current_room] = "P"
        pos[self.ghost.current_room] = "G"

        # Mark rooms with keys
        for room in self.castle:
            if room.has_key():
                if pos[room.room_id] == " ":
                    pos[room.room_id] = "*"
                else:
                    pos[room.room_id] += "*"

        # Replace numbers with markers
        for line in map_template:
            for room_id, marker in pos.items():
                line = line.replace(f"[{room_id}]", f"[{marker:^3}]")
            print(line)

        print("="*60)
        print(f"Player (P) → {self.castle[self.player.current_room].name}")
        print(f"Ghost  (G) → {self.castle[self.ghost.current_room].name}")
        print(f"Keys collected: {self.player.keys}/2")
        print("="*60)

    @log_action
    def process_command(self, command: str):
        room = self.castle[self.player.current_room]
        exits = room.exits

        match command.upper():
            case "N" | "NORTH" if "North" in exits:
                self.player.current_room = exits["North"]
            case "E" | "EAST" if "East" in exits:
                self.player.current_room = exits["East"]
            case "S" | "SOUTH" if "South" in exits:
                self.player.current_room = exits["South"]
            case "W" | "WEST" if "West" in exits:
                self.player.current_room = exits["West"]
            case "KEY" | "PICK" | "TAKE":
                if room.has_key():
                    room.remove_key()
                    self.player.keys += 1
                    print(f"You picked up a key! Total keys: {self.player.keys}")
            case "OPEN" | "GATE" | "GATES":
                if self.player.has_enough_keys and self.player.current_room == 6:
                    self.won = True
                    print("\nYou insert the keys into the gates and slowly open it...")
                else:
                    print("\nYou don`t have enough keys to open the gates...")
            case _:
                print("\nInvalid command!")

    def run(self):
        print("You wake up with a pain in the back of your head. "
              "\nYou cough, struggling to breathe in the dusty, dry air. "
              "\nIt seems you're awake and trapped in some abandoned medieval castle. "
              "\nIt's time to take a closer look and figure out how to escape.")

        while not self.won and not self.game_over:
            self.show_mini_map()
            self.show_room()
            print(f"Keys: {self.player.keys}/2 | Ghost is somewhere...")

            cmd = input("\nEnter command (Go N/E/S/W, Take key, Open gates): ").strip()
            self.process_command(cmd)

            self.ghost.move(self.castle)
            if self.ghost.current_room == self.player.current_room:
                print("\nA terrible ghost has appeared in the room! You've been caught!")
                self.game_over = True

        if self.won:
            print("\n🎉 Congratulations! You escaped from the creepy castle alive!")
        else:
            print("\nGame Over...")

if __name__ == "__main__":
    game = HauntedCastleGame()
    game.run()

# MAIN GAME MAP LAYOUT TODO: MAKE LATER AUTO GENERATE FUNCTION FOR MAP

# castle: List[Room] = [
#     Room("Hallway",
#          "long, with sinister portraits on the walls",
#          [-1, 1, 3, -1],),
#     Room("Study",
#          "illuminated by a beam of light coming through a cracked window",
#          [-1, 2, -1, 0]),
#     Room("Library",
#          "littered with books scattered across the floor",
#          [-1, -1, -1, 1],
#          True),
#     Room("Kitchen",
#          "covered in mold, a musty smell hangs in the air",
#          [0, 4, 5, -1],
#          True),
#     Room("Cellar",
#          "dark and looks like cave",
#          [-1, -1, 6, 3]),
#     Room("Courtyard",
#          "small, three gargoyle statues stand out in it",
#          [3, 6, -1, -1]),
#     Room("Garden",
#          "overgrown, drowning in tangled rose blooms and blackberry bushes. In the thicket, something metallic and massive with two openings, resembling a gate, is visible.",
#          [4, -1, -1, 5])
# ]

# GAME STATE VARIABLES

# ghost_room: int = 2
# current_room: int = 0
# keys_collected: int = 0
# game_won: bool = False
#
# # MAIN GAME LOOP
# print("You wake up with a pain in the back of your head. "
#       "\nYou cough, struggling to breathe in the dusty, dry air. "
#       "\nIt seems you're awake and trapped in some abandoned medieval castle. "
#       "\nIt's time to take a closer look and figure out how to escape.")
#
# while not game_won:
#     room = castle[current_room]
#
#     # Show room description
#     print(f"\nYou are now in {room.get_name()}.")
#     print(f"It is {room.get_description()}.")
#     print(f"From here you can go:")
#
#     # Form valid commands
#     valid_commands: List[str] = []
#     neighbours: List[int] = room.get_connections()
#
#     if neighbours[0] >= 0: valid_commands.append("North")
#     if neighbours[1] >= 0: valid_commands.append("East")
#     if neighbours[2] >= 0: valid_commands.append("South")
#     if neighbours[3] >= 0: valid_commands.append("West")
#     if room.has_key():
#         print("\nLooks like something shiny lays on floor.")
#         valid_commands.append("Take Key")
#     if current_room == 6: valid_commands.append("Open Gates")
#
#     # Show options
#     for command in valid_commands:
#         print(f"- {command}")
#
#     # Get user command
#     command: str = ""
#     while command not in valid_commands:
#         command = input("\nWhat would you like to do? >> ").strip().title()
#         print(f"- {command}")
#
#     #Proccessing movement
#     match command:
#         case "North":
#             current_room = neighbours[0]
#         case "East":
#             current_room = neighbours[1]
#         case "South":
#             current_room = neighbours[2]
#         case "West":
#             current_room = neighbours[3]
#     # Get key
#         case "Take Key":
#             if room.remove_key():
#                 keys_collected += 1
#                 print(f"You picked up a key! Total keys: {keys_collected}")
#     # Attempting to open gate
#         case "Open Gates":
#             if keys_collected >= 2:
#                 print("\nYou insert the keys into the gates and slowly open it...")
#                 game_won = True
#                 break
#             else:
#                 print("\nYou don`t have enough keys to open the gates...")
#
#     # GHOST RANDOM MOVEMENT
#     ghost_neighbours: List[int] = [i for i in castle[ghost_room].get_connections() if i >= 0]
#     if ghost_neighbours:
#         ghost_room = random.choice(ghost_neighbours)
#
#     # Check if ghost captured player
#     if ghost_room == current_room:
#         print("\nA terrible ghost has appeared in the room! You've been caught!")
#         game_won = False
#         current_room = 0
#         ghost_room = 2
#
# #     DEBUG GHOST
#     print(f"\nGHOST IS HERE: {castle[ghost_room].get_name()}")
#
# print("\nCongratulations! You escaped from the creepy castle alive!")
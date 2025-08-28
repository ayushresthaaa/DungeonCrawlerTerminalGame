from rich.console import Console
"""
Legend:

#   → Wall (not walkable)
.   → Floor (walkable)
P   → Player
H   → Health potion
S   → Shield
D   → Sword
M   → Monster goblin
N   → Monster orc
R   → Monster skeleton
O   → Monster ogre
$   → Gold / upgrade
T   → Trap
^   → Stairs / special tile
>   → Exit / goal
[]  → Treasure chest
"""


class Dungeon: 
    def __init__(self): 
        self.map = [
            list("#########################"),
            list("#P....H.......$.......T.#"),
            list("#.....###...........###.#"),
            list("#...O.....N....H...S..[]#"),
            list("#.....###.....###.......#"),
            list("#.......$....D......R..#"),
            list("###.########.#########.##"),
            list("#...#.......#.......#...#"),
            list("#...#.###...#...###.#...#"),
            list("#...#...H...#...R...#...#"),
            list("#...#####...#...#####...#"),
            list("#...#.......^.......#...#"),
            list("#...#...O.......$...#...#"),
            list("#...###.....H.....###...#"),
            list("#......................>#"),
            list("#########################")
        ]
        self.console = Console()

    def print_map(self): 
        for row in self.map: 
            self.console.print(" ".join(row))
    
    def get_tile(self, x, y): 
        return self.map[y][x]
    
    def set_tile(self, x, y, value): 
        self.map[y][x] = value

    def is_walkable(self, x, y): 
        return self.map[y][x] not in ["#"]
    
    def update_map(self,player, new_x, new_y): 
        """Update the coordinates in the map"""
        if self.is_walkable( new_x, new_y): 
            self.set_tile(player.x, player.y, ".")
            player.x, player.y = new_x, new_y
            self.set_tile(player.x, player.y, "P")
            return True
        return False
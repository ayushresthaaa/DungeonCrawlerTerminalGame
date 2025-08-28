from rich.console import Console
from rich.live import Live
from rich.table import Table
from time import sleep
from enemy import Enemy

console = Console()
class Player:
    #initialize player with the values given 
    def __init__(self, x:int, y:int):
        self.x = x
        self.y = y
        self.hp = 100
        self.attack = 5
        self.defense = 2
        self.gold = 0
        self.inventory = []
        self.equipped = {} #the item equipped like sword and shields 

    def move(self, dx:int, dy:int, dungeon, logs) :
        new_x = self.x + dx
        new_y = self.y +dy 

        if dungeon.is_walkable(new_x, new_y):
            temp_x, temp_y = self.x, self.y
            self.x, self.y = new_x, new_y 
            enemy = self.interact(dungeon, logs)
            self.x, self.y = temp_x, temp_y

            dungeon.update_map(self, new_x, new_y)
            return enemy
        else:
            logs.append("[red]Cannot move there! Wall in the way.[/red]")
            return None

    #this part is redundant because the interact is automatically interacting with items and traps 
    # def pick_up(self, dungeon, logs): 
    #     tile = dungeon.get_tile(self.x, self.y)

    #     if tile in ["H", "S", "D", "$"]:  # items the player can pick
    #         self.inventory.append(tile)
    #         logs.append(f"[bold green]Picked up {tile}![/bold green]")
    #         dungeon.set_tile(self.x, self.y, ".")  # remove item from map

    #     else: 
    #         logs.append("[yellow]Nothing to pick up here.[/yellow]")

    #drop items in the surrounding 
    def drop_item(self, item: str, dungeon, logs):
        if item not in self.inventory:
            logs.append(f"[red]You don’t have {item}![/red]")
            return

        # unequip if equipped
        if self.equipped.get(item, False):
            self.equipped[item] = False
            logs.append(f"[cyan]{item} was unequipped before dropping.[/cyan]")

        # map item names back to symbols
        item_symbol = {"sword": "D", "shield": "S"}.get(item, item)

        directions = [(0, 0), (0, -1), (1, 0), (0, 1), (-1, 0),
                    (1, -1), (1, 1), (-1, -1), (-1, 1)]

        for dx, dy in directions:
            new_x = self.x + dx
            new_y = self.y + dy
            if dungeon.is_walkable(new_x, new_y) and dungeon.get_tile(new_x, new_y) == ".":
                dungeon.set_tile(new_x, new_y, item_symbol)
                self.inventory.remove(item)
                self.equipped.pop(item, None)
                logs.append(f"[bold red]Dropped {item} [/bold red]")
                return

        logs.append("[yellow]Cannot drop here! No surrounding walkable tile available.[/yellow]")

    #to equip the items from the inventory 

    def equip_items (self, item:str, logs): 
        if item not in self.inventory: 
            logs.append(f"[red]You don’t have {item}![/red]")
            return
        
        #toggle equip or unequip 
        currently_equipped = self.equipped.get(item, False)
        self.equipped[item] = not currently_equipped
        status = "equipped" if self.equipped[item] else "unequipped"

        #adjusting stats as per equipment and unequipment 

        if item == "sword": 
            self.attack += 5 if self.equipped[item] else -5
        elif item == "shield": 
            self.defense += 3 if self.equipped[item] else -3 
        logs.append(f"[cyan]{item} is now {status}.[/cyan]")


    #to interact with the dungeon items
    def interact(self, dungeon, logs): 
        tile = dungeon.get_tile(self.x, self.y)
        message  = None 
        item_names = {"S": "shield", "D": "sword"}
        if tile == "H":
            if self.hp < 100:
                healed = min(20, 100 - self.hp)  # make sure HP doesn't exceed 100
                self.hp += healed
                message = f"[green]You drank a health potion! +{healed} HP[/green]"
            else:
                message = "[yellow]Your health is full! Potion has no effect.[/yellow]"
            dungeon.set_tile(self.x, self.y, ".")
        elif tile == "$": 
            self.gold += 10
            message = "[yellow]You collected 10 gold![/yellow]"
            dungeon.set_tile(self.x, self.y, ".")
        elif tile == "T":
            self.hp -= 15
            message = "[red]You stepped on a trap! -15 HP[/red]"
        elif tile == ">":
            message = "[bold cyan]You reached the exit![/bold cyan]"    
            return "exit"

        #this is for enemy/goblin
        elif tile in ["M", "N", "R", "O"]:
            enemy_map = {
                "M": Enemy("Goblin", 30, 4, 1, 5),
                "N": Enemy("Orc", 50, 6, 2, 10),
                "R": Enemy("Skeleton", 40, 5, 2, 8),
                "O": Enemy("Ogre", 80, 8, 3, 15)
            }
            enemy = enemy_map[tile]
            # logs.append(f"[red]A wild {enemy.name} appears![/red]")
            return enemy


                
        elif tile in item_names: 
            self.inventory.append(item_names[tile])
            self.equipped[item_names[tile]] = False
            message = f"[cyan]You picked up a {item_names[tile]}![/cyan]"
            dungeon.set_tile(self.x, self.y, ".")
        if message:   
            logs.append(message)
    #stats disply
    def stats(self, logs):
        inv_text = ", ".join(
        f"{item}{' (Equipped)' if self.equipped.get(item) else ''}" 
        for item in self.inventory
    )
        logs.append(f"[bold]HP:[/bold] {self.hp} | [bold]Attack:[/bold] {self.attack} | "
                f"[bold]Defense:[/bold] {self.defense} | [bold]Gold:[/bold] {self.gold} | "
                f"[bold]Inventory:[/bold] {inv_text}")

import readchar
import questionary
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.columns import Columns
from dungeon import Dungeon
from player import Player
import os
import sys
from time import sleep
console = Console()
dungeon = Dungeon()
player = Player(1, 1)
logs = ["Welcome to the Dungeon!"]
dungeon.update_map(player, player.x, player.y)
gameover = False
inventory_open = False  # Flag to toggle inventory

def check_death():
    global gameover
    if player.hp <= 0:
        logs.append("[bold red]You have died! Game Over.[/bold red]")
        live.update(render_game())
        sleep(2)
        gameover = True
        live.stop()
        sys.exit(0)


def clear_console():

    if os.name == 'nt':
        os.system('cls')
 
    else:
        os.system('clear')


# def render_game():
#     """Render the dungeon map + logs + stats in columns."""
#     # Dungeon map + recent logs
#     # clear_console() causes flickering
#     map_text = "\n".join(" ".join(row) for row in dungeon.map)
#     log_text = "\n".join(logs[-3:])
#     left_panel = Panel(f"{map_text}\n\n{log_text}", title="Dungeon Game")

#     # Stats panel
#     stats_text = (
#         f"HP: {player.hp}\n"
#         f"Attack: {player.attack}\n"
#         f"Defense: {player.defense}\n"
#         f"Gold: {player.gold}\n"
#         f"Inventory:\n" +
#         "\n".join(f"{item}{' (Equipped)' if player.equipped.get(item) else ''}" 
#                   for item in player.inventory)
#     )
#     right_panel = Panel(stats_text, title="Stats", width=30)

#     return Columns([left_panel, right_panel])
VISIBILITY_RADIUS = 3  # How far the player can see

def render_game():
    """Render the dungeon map + logs + stats in columns with fog of war."""
    map_rows = []

    for y, row in enumerate(dungeon.map):
        row_str = ""
        for x, tile in enumerate(row):
            # Check if tile is within visibility radius
            if abs(player.x - x) <= VISIBILITY_RADIUS and abs(player.y - y) <= VISIBILITY_RADIUS:
                row_str += tile + " "
            else:
                row_str += "· "  # hidden/fog symbol
        map_rows.append(row_str)

    map_text = "\n".join(map_rows)
    log_text = "\n".join(logs[-3:])  # show last 3 logs
    left_panel = Panel(f"{map_text}\n\n{log_text}", title="Dungeon Game")

    # Stats panel
    stats_text = (
    
        f"WASD for up/left/down/right\n"
        f"Arrow keys for combat\n"
        f"I for inventory \n"
        f"--------------------------\n"
        f"HP: {player.hp}\n"
        f"Attack: {player.attack}\n"
        f"Defense: {player.defense}\n"
        f"Gold: {player.gold}\n"
        f"Inventory:\n" +
        "\n".join(f"{item}{' (Equipped)' if player.equipped.get(item) else ''}" 
                  for item in player.inventory)
    )
    right_panel = Panel(stats_text, title="Controls n Stats", width=30)

    return Columns([left_panel, right_panel])

with Live(render_game(), console=console, refresh_per_second=10) as live:
    while not gameover:
        key = readchar.readkey()

    
        if key == "i":
            inventory_open = True

            # Temporarily stop live updating while menu is open
            # live.update(render_game())
            live.stop()
            while inventory_open:
                if not player.inventory:
                    questionary.text(
                        "Your inventory is empty. Press Enter to continue."
                    ).ask()
                    inventory_open = False
                    break

                choice = questionary.select(
                    "Select an item to interact with:",
                    choices=player.inventory + ["Close Inventory"]
                ).ask()

                if choice == "Close Inventory":
                    inventory_open = False
                    break

                while True:  # Actions for selected item
                    action = questionary.select(
                        f"What do you want to do with {choice}?",
                        choices=["Equip/Unequip", "Drop", "Back"]
                    ).ask()

                    if action == "Equip/Unequip":
                        player.equip_items(choice, logs)
                        status = "equipped" if player.equipped.get(choice) else "unequipped"
                        console.print(f"[cyan]{choice.capitalize()} is now {status}![/cyan]")

                    elif action == "Drop":
                        player.drop_item(choice, dungeon, logs)
                        console.print(f"[red]{choice.capitalize()} was dropped![/red]")
                        break  # back to inventory menu
                    elif action == "Back":
                        break  # back to inventory menu

            # Restart live and refresh display
            # clear_console()
            clear_console()
            live.start()
            live.update(render_game())
          # back to main loop

        if key == "w":
            enemy =  player.move(0, -1, dungeon, logs)
            check_death()
            if enemy == "exit":
                logs.append("[bold cyan]You reached the exit! You win![/bold cyan]")  # append to logs
                live.update(render_game())  # show updated logs
                sleep(2)
                live.stop()
                sys.exit(0)


        elif key == "s":
            enemy = player.move(0, 1, dungeon, logs)
            check_death()
            if enemy == "exit":
                logs.append("[bold cyan]You reached the exit! You win![/bold cyan]")  # append to logs
                live.update(render_game())  # show updated logs
                sleep(2)
                live.stop()
                sys.exit(0)
        elif key == "a":
            enemy = player.move(-1, 0, dungeon, logs)
            check_death()
            if enemy == "exit":
                logs.append("[bold cyan]You reached the exit! You win![/bold cyan]")  # append to logs
                live.update(render_game())  # show updated logs
                sleep(2)
                live.stop()
                sys.exit(0)
        elif key == "d":
            check_death()
            enemy = player.move(1, 0, dungeon, logs)
            if enemy == "exit":
                logs.append("[bold cyan]You reached the exit! You win![/bold cyan]")  # append to logs
                live.update(render_game())  # show updated logs
                sleep(2)
                live.stop()
                sys.exit(0)
        elif key == "q":
            logs.append("Quitting...")
            live.update(render_game())
            break
        else: 
            enemy = None 
        if enemy and enemy!="exit":
            logs.append(f"[red]A wild {enemy.name} appears![/red]")
            live.update(render_game())  # immediately refresh to show the message
            sleep(0.5)
            from combat import Combat

            combat = Combat(player, enemy)

            while not combat.is_combat_over(): 

                # Player turn
                combat.player_turn()
                while combat.combat_logs.head: 
                    clear_console()
                    logs.append(combat.combat_logs.pop_front())
                    live.update(render_game())
                    sleep(0.05)

                if combat.is_combat_over(): 
                    break 
                    
                # Enemy turn
                combat.enemy_turn()
                while combat.combat_logs.head:
                    clear_console()
                    logs.append(combat.combat_logs.pop_front())
                    live.update(render_game())
                    sleep(0.05)
                check_death()
            enemy = None 
            clear_console()
            live.update(render_game())
          # back to main loop

        # Update live display
        live.update(render_game())

        # Check for exit

        #no need for this code because it was handled thru the interact function 
        # also the update map was updating map before having it checked 

        # if dungeon.get_tile(player.x, player.y) == ">":
        #     logs.append("[bold cyan]You reached the exit! You win![/bold cyan]")
        #     live.update(render_game())
        #     sleep(2)
        #     gameover = True
        #     live.stop()  # stops live rendering
        #     import sys
        #     sys.exit()
        #      #if things dont work 

from collections import deque
from linkedList import LinkedList
from player import Player
from enemy import Enemy
import questionary

class Combat:
    def __init__(self, player: Player, enemy: Enemy):
        self.player = player
        self.enemy = enemy
        self.combat_logs = LinkedList()  # separate logs for combat
        self.undo_stack = deque()

    def player_turn(self):
        """Player chooses an action."""
        if not self.enemy.is_alive():
            return    
        print("\n" * 2)
        choices = [f"Attack {self.enemy.name} (HP: {self.enemy.hp})", "Defend", "Undo last action"]
        action = questionary.select("Choose your action:", choices=choices).ask()

        if action.startswith("Attack"):
            damage = max(0, self.player.attack - self.enemy.defense)
            self.enemy.take_damage(damage)
            self.combat_logs.append(f"[green]You attack {self.enemy.name} for {damage} damage![/green]")
            self.undo_stack.append(("player_attack", damage))

            if not self.enemy.is_alive():
                loot_msg = self.enemy.drop_loot(self.player)
                self.combat_logs.append(f"[bold red]{self.enemy.name} is defeated! {loot_msg}[/bold red]")

        elif action == "Defend":
            self.player.defending = True
            self.combat_logs.append("[cyan]You brace yourself! Next attack will deal less damage.[/cyan]")
            self.undo_stack.append(("player_defend",))

        elif action == "Undo last action":
            self.undo_last()

    def enemy_turn(self):
        """Enemy attacks the player."""
        if not self.enemy.is_alive():
            return
        damage = max(0, self.enemy.attack - self.player.defense)

        if getattr(self.player, "defending", False):
            reduced = damage // 2
            self.player.hp -= reduced
            self.player.defending = False
            self.combat_logs.append(f"[yellow]{self.enemy.name} attacks, but you defend! Damage reduced to {reduced}.[/yellow]")
            self.undo_stack.append(("enemy_attack", reduced))
        else:
            self.player.hp -= damage
            self.combat_logs.append(f"[red]{self.enemy.name} attacks you for {damage} damage![/red]")
            self.undo_stack.append(("enemy_attack", damage))

    def undo_last(self):
        """Undo the last action."""
        if not self.undo_stack:
            self.combat_logs.append("[magenta]Nothing to undo![/magenta]")
            return
        entry = self.undo_stack.pop()
        if entry[0] == "player_attack":
            _, damage = entry
            self.enemy.hp += damage
            self.combat_logs.append(f"[green]Undo: Restored {damage} HP to {self.enemy.name}.[/green]")
        elif entry[0] == "player_defend":
            self.player.defending = False
            self.combat_logs.append("[cyan]Undo: You are no longer defending.[/cyan]")
        elif entry[0] == "enemy_attack":
            _, damage = entry
            self.player.hp += damage
            self.combat_logs.append(f"[red]Undo: Restored {damage} HP to player.[/red]")

    def is_combat_over(self):
        """Return True if combat has ended."""
        if self.player.hp <= 0:
            self.combat_logs.append("[bold red]You were defeated![/bold red]")
            return True
        elif not self.enemy.is_alive():
            self.combat_logs.append(f"[bold green]{self.enemy.name} defeated![/bold green]")
            return True
        return False

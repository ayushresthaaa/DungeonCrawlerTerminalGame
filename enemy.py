class Enemy: 
    def __init__(self, name, hp, attack, defense, gold=0):
        """
        Enemy constructor.

        Args:
            name (str): Enemy name.
            hp (int): Hit points.
            attack (int): Attack value.
            defense (int): Defense value.
            gold (int, optional): Gold dropped on defeat. Defaults to 0.
        """
        self.name = name
        self.hp = hp
        self.attack = attack
        self.defense = defense
        self.gold = gold  # amount of gold dropped

    def is_alive(self) -> bool:
        """Check if enemy is still alive."""
        return self.hp > 0
    
    def take_damage(self, damage: int):
        """Reduce HP when attacked."""
        self.hp -= damage
        if self.hp < 0:
            self.hp = 0

    def attack_player(self, player):
        """Enemy attacks the player."""
        damage = max(0, self.attack - player.defense)
        player.hp -= damage
        if player.hp < 0:
            player.hp = 0
        return damage
    
    def drop_loot(self, player):
        """Give gold to player after death."""
        player.gold += self.gold
        return f"{self.name} dropped {self.gold} gold!"

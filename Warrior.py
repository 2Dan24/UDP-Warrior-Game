class Warrior:
    user_class = "Warrior"
    warrior_lives = 2
    sword = -1
    shield = -1
    healing_potion = -1
    slaying_potion = -1
    avatar = " "

    # Default constructor for a Warrior
    def __init__(self, warrior_lives = 2, sword = -1, shield = -1, healing_potion = -1, slaying_potion = -1,
                 avatar = ''):
        self.warrior_lives = warrior_lives
        self.sword = sword
        self.shield = shield
        self.healing_potion = healing_potion
        self.slaying_potion = slaying_potion
        self.avatar = avatar

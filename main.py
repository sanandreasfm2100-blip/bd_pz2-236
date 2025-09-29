import random
from abc import ABC, abstractmethod
from typing import List


class BoundedStat:
    def __init__(self, min_val=0, max_val=1000):
        self.min_val = min_val
        self.max_val = max_val

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner):
        return instance.__dict__.get(self.name, 0)

    def __set__(self, instance, value):
        value = max(self.min_val, min(value, self.max_val))
        instance.__dict__[self.name] = value


class Human:
    hp = BoundedStat(0, 1000)
    mp = BoundedStat(0, 500)
    strength = BoundedStat(1, 100)
    agility = BoundedStat(1, 100)
    intelligence = BoundedStat(1, 100)

    def __init__(self, name: str, level: int = 1):
        self.name = name
        self.level = level
        self.hp = 100 + (level - 1) * 20
        self.mp = 50 + (level - 1) * 10
        self.strength = 10
        self.agility = 10
        self.intelligence = 10
        self.effects = []

    @property
    def is_alive(self):
        return self.hp > 0

    def add_effect(self, effect):
        self.effects.append(effect)
        print(f"{self.name} получает эффект: {effect.name}")

    def process_effects(self):
        for effect in self.effects[:]:
            effect.apply(self)
            effect.duration -= 1
            if effect.duration <= 0:
                self.effects.remove(effect)
                effect.remove(self)


class Effect:
    def __init__(self, name, duration):
        self.name = name
        self.duration = duration

    def apply(self, target):
        pass

    def remove(self, target):
        pass


class PoisonEffect(Effect):
    def __init__(self, damage=5, duration=3):
        super().__init__("Яд", duration)
        self.damage = damage

    def apply(self, target):
        target.hp -= self.damage
        print(f"{target.name} получает {self.damage} урона от яда")


class RegenerationEffect(Effect):
    def __init__(self, heal=5, duration=3):
        super().__init__("Регенерация", duration)
        self.heal = heal

    def apply(self, target):
        target.hp = min(target.hp + self.heal, 100 + (target.level - 1) * 20)
        print(f"{target.name} восстанавливает {self.heal} HP")


class Character(Human, ABC):
    def __init__(self, name, level=1):
        super().__init__(name, level)
        self.skills_cooldown = {}

    @abstractmethod
    def basic_attack(self, target):
        pass

    @abstractmethod
    def use_skill(self, target):
        pass

    def update_cooldowns(self):
        for skill in list(self.skills_cooldown.keys()):
            self.skills_cooldown[skill] -= 1
            if self.skills_cooldown[skill] <= 0:
                del self.skills_cooldown[skill]


class Warrior(Character):
    def __init__(self, name, level=1):
        super().__init__(name, level)
        self.strength = 20 + (level - 1) * 3
        self.agility = 15 + (level - 1) * 2
        self.intelligence = 5 + (level - 1) * 1
        self.hp = 100 + (level - 1) * 20
        self.mp = 50 + (level - 1) * 10

    def basic_attack(self, target):
        damage = self.strength + random.randint(1, 5)
        target.hp -= damage
        print(f"⚔️ {self.name} атакует {target.name} и наносит {damage} урона")
        return damage

    def use_skill(self, target):
        if "Силовой удар" in self.skills_cooldown:
            print("❌ Навык в восстановлении")
            return 0

        if self.mp < 20:
            print("❌ Недостаточно маны")
            return 0

        self.mp -= 20
        damage = self.strength * 2 + random.randint(5, 10)
        target.hp -= damage
        self.skills_cooldown["Силовой удар"] = 3
        print(f"💥 {self.name} использует СИЛОВОЙ УДАР на {target.name} и наносит {damage} урона")
        return damage


class Mage(Character):
    def __init__(self, name, level=1):
        super().__init__(name, level)
        self.strength = 5 + (level - 1) * 1
        self.agility = 10 + (level - 1) * 2
        self.intelligence = 25 + (level - 1) * 4
        self.hp = 100 + (level - 1) * 20
        self.mp = 50 + (level - 1) * 10

    def basic_attack(self, target):
        damage = self.intelligence // 2 + random.randint(1, 3)
        target.hp -= damage
        print(f"🔮 {self.name} атакует {target.name} магией и наносит {damage} урона")
        return damage

    def use_skill(self, target):
        if "Огненный шар" in self.skills_cooldown:
            print("❌ Навык в восстановлении")
            return 0

        if self.mp < 30:
            print("❌ Недостаточно маны")
            return 0

        self.mp -= 30
        damage = self.intelligence + random.randint(10, 15)
        target.hp -= damage
        target.add_effect(PoisonEffect(5, 3))
        self.skills_cooldown["Огненный шар"] = 4
        print(f"🔥 {self.name} использует ОГНЕННЫЙ ШАР на {target.name} и наносит {damage} урона + яд")
        return damage


class Healer(Character):
    def __init__(self, name, level=1):
        super().__init__(name, level)
        self.strength = 8 + (level - 1) * 1
        self.agility = 12 + (level - 1) * 2
        self.intelligence = 20 + (level - 1) * 3
        self.hp = 100 + (level - 1) * 20
        self.mp = 50 + (level - 1) * 10

    def basic_attack(self, target):
        damage = self.intelligence // 3 + random.randint(1, 3)
        target.hp -= damage
        print(f"✨ {self.name} атакует {target.name} и наносит {damage} урона")
        return damage

    def use_skill(self, target):
        if "Исцеление" in self.skills_cooldown:
            print("❌ Навык в восстановлении")
            return 0

        if self.mp < 25:
            print("❌ Недостаточно маны")
            return 0

        self.mp -= 25
        heal = self.intelligence + random.randint(10, 15)
        target.hp += heal
        target.add_effect(RegenerationEffect(5, 2))
        self.skills_cooldown["Исцеление"] = 3
        print(f"💚 {self.name} исцеляет {target.name} на {heal} HP + регенерация")
        return heal


class BossStrategy(ABC):
    @abstractmethod
    def execute(self, boss, targets):
        pass


class AggressiveStrategy(BossStrategy):
    def execute(self, boss, targets):
        alive_targets = [t for t in targets if t.is_alive]
        if not alive_targets:
            return 0
        target = random.choice(alive_targets)
        damage = boss.strength + random.randint(10, 20)
        target.hp -= damage
        print(f"👹 Босс яростно атакует {target.name} и наносит {damage} урона")
        return damage


class AOEStrategy(BossStrategy):
    def execute(self, boss, targets):
        alive_targets = [t for t in targets if t.is_alive]
        if not alive_targets:
            return 0
        damage = boss.intelligence + random.randint(5, 15)
        for target in alive_targets:
            target.hp -= damage
        print(f"🌪️ Босс использует областьную атаку и наносит {damage} урона всем")
        return damage


class Boss(Human):
    def __init__(self, name, level=5):
        super().__init__(name, level)
        self.hp = 300
        self.mp = 200
        self.strength = 30
        self.agility = 15
        self.intelligence = 25
        self.strategies = {
            'aggressive': AggressiveStrategy(),
            'aoe': AOEStrategy()
        }

    @property
    def phase(self):
        if self.hp > 200:
            return 1
        elif self.hp > 100:
            return 2
        else:
            return 3

    def choose_strategy(self):
        if self.phase == 1:
            return 'aggressive'
        elif self.phase == 2:
            return random.choice(['aggressive', 'aoe'])
        else:
            return 'aoe'

    def take_turn(self, targets):
        strategy = self.strategies[self.choose_strategy()]
        return strategy.execute(self, targets)


class TurnOrder:
    def __init__(self, participants):
        self.participants = sorted(
            [p for p in participants if p.is_alive],
            key=lambda x: x.agility,
            reverse=True
        )
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if not self.participants:
            raise StopIteration

        if self.index >= len(self.participants):
            self.index = 0
            raise StopIteration

        participant = self.participants[self.index]
        self.index += 1
        return participant


class Battle:
    def __init__(self, party, boss):
        self.party = party
        self.boss = boss
        self.round = 0

    def check_victory(self):
        if not self.boss.is_alive:
            return "🎉 ПОБЕДА! Босс повержен!"
        if all(not char.is_alive for char in self.party):
            return "💀 ПОРАЖЕНИЕ! Все персонажи пали!"
        return None

    def show_status(self):
        print(f"\n{'=' * 50}")
        print("СТАТУС БОЯ:")
        for char in self.party:
            print(f"  {char.name}: HP {char.hp}/100 MP {char.mp}/50")
        print(f"  {self.boss.name}: HP {self.boss.hp}/300")
        print(f"{'=' * 50}")

    def run_round(self):
        self.round += 1
        print(f"\n🎯 РАУНД {self.round}")

        # Обработка эффектов
        for char in self.party + [self.boss]:
            char.process_effects()

        # Ходы по порядку инициативы
        for actor in TurnOrder(self.party + [self.boss]):
            if not self.check_victory():
                if actor in self.party:
                    self._player_turn(actor)
                else:
                    self._boss_turn()

            result = self.check_victory()
            if result:
                print(f"\n{result}")
                return result

        return None

    def _player_turn(self, player):
        print(f"\n🎮 Ход {player.name} (HP: {player.hp}, MP: {player.mp})")

        while True:
            print("\nВыберите действие:")
            print("1. Базовая атака")
            print("2. Использовать навык")
            print("3. Пропустить ход")

            choice = input("Ваш выбор (1-3): ").strip()

            if choice == "1":
                player.basic_attack(self.boss)
                break
            elif choice == "2":
                player.use_skill(self.boss)
                break
            elif choice == "3":
                print(f"{player.name} пропускает ход")
                break
            else:
                print("❌ Неверный выбор, попробуйте снова")

        player.update_cooldowns()

    def _boss_turn(self):
        print(f"\n👹 Ход босса {self.boss.name} (HP: {self.boss.hp})")
        self.boss.take_turn(self.party)


def create_character():
    print("\n🎭 СОЗДАНИЕ ПЕРСОНАЖА")

    while True:
        name = input("Введите имя персонажа: ").strip()
        if name:
            break
        print("❌ Имя не может быть пустым")

    print("\nВыберите класс:")
    print("1. Воин - высокая сила, прочная защита")
    print("2. Маг - мощные заклинания, наложение эффектов")
    print("3. Лекарь - исцеление, поддержка союзников")

    while True:
        class_choice = input("Ваш выбор (1-3): ").strip()

        if class_choice == "1":
            return Warrior(name)
        elif class_choice == "2":
            return Mage(name)
        elif class_choice == "3":
            return Healer(name)
        else:
            print("❌ Неверный выбор, попробуйте снова")


def main():
    print("=== МИНИ-ИГРА 'ПАТИ ПРОТИВ БОССА' ===")

    # Создание пати
    party = []
    print("\nСоздайте свою пати (3 персонажа):")

    for i in range(3):
        print(f"\nПерсонаж {i + 1}:")
        character = create_character()
        party.append(character)
        print(f"✅ Создан {character.name} - {character.__class__.__name__}")

    # Создание босса
    boss = Boss("Саурон")

    # Создание битвы
    battle = Battle(party, boss)

    print("\n⚔️ НАЧИНАЕТСЯ БИТВА ПРОТИВ САУРОНА!")

    # Игровой цикл
    while True:
        battle.show_status()
        result = battle.run_round()
        if result:
            break

        input("\n⏎ Нажмите Enter для следующего раунда...")


if __name__ == "__main__":
    main()
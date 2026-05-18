# gen.py
import csv
import random
import os

GENRES = ['Sci-Fi', 'Drama', 'Comedy', 'Horror', 'Action', 'Romance', 'Thriller', 'Fantasy',
          'Documentary', 'Animation', 'Mystery', 'Adventure', 'Crime', 'War', 'Musical',
          'Western', 'Noir', 'Superhero', 'Disaster', 'Spy', 'Heist', 'Biography', 'Sports']

# ============ ОГРОМНЫЕ СПИСКИ СЛОВ ============

ADJECTIVES = [
    'Silent', 'Dark', 'Golden', 'Lost', 'Hidden', 'Final', 'Eternal', 'Frozen',
    'Burning', 'Flying', 'Falling', 'Rising', 'Broken', 'Wild', 'Lonely', 'Crimson',
    'Velvet', 'Iron', 'Crystal', 'Midnight', 'Silver', 'Scarlet', 'Jade', 'Obsidian',
    'Electric', 'Neon', 'Urban', 'Rusty', 'Wandering', 'Whispering', 'Dancing',
    'Screaming', 'Laughing', 'Crying', 'Sleeping', 'Waiting', 'Running', 'Hiding',
    'Sapphire', 'Emerald', 'Ruby', 'Diamond', 'Platinum', 'Titanium', 'Cosmic',
    'Mystic', 'Ancient', 'Forgotten', 'Secret', 'Forbidden', 'Dangerous', 'Beautiful',
    'Terrible', 'Magnificent', 'Glorious', 'Tragic', 'Furious', 'Gentle', 'Brave',
    'Fearless', 'Brutal', 'Savage', 'Innocent', 'Guilty', 'Wicked', 'Blessed', 'Cursed',
    'Luminous', 'Radiant', 'Shimmering', 'Glowing', 'Fading', 'Blazing', 'Frozen',
    'Twisted', 'Shattered', 'Endless', 'Infinite', 'Ultimate', 'Supreme', 'Absolute',
    'Thundering', 'Deafening', 'Silent', 'Ghostly', 'Phantom', 'Shadow', 'Misty', 'Foggy',
    'Stormy', 'Rainy', 'Sunny', 'Windy', 'Icy', 'Blazing', 'Tropical', 'Arctic',
    'Desperate', 'Hopeful', 'Hopeless', 'Faithful', 'Reckless', 'Careful', 'Restless',
    'Digital', 'Virtual', 'Atomic', 'Nuclear', 'Quantum', 'Cyber', 'Mechanical'
]

NOUNS = [
    'Galaxy', 'Summer', 'Winter', 'Dream', 'Shadow', 'Storm', 'River', 'Mountain',
    'Forest', 'Ocean', 'Desert', 'City', 'Star', 'Moon', 'Sun', 'Thunder',
    'Lightning', 'Horizon', 'Paradise', 'Abyss', 'Canyon', 'Meadow', 'Island',
    'Temple', 'Castle', 'Garden', 'Tower', 'Bridge', 'Valley', 'Cave', 'Port',
    'Street', 'Alley', 'Boulevard', 'Square', 'Market', 'Harbor', 'Station',
    'Legend', 'Myth', 'Fable', 'Tale', 'Story', 'Saga', 'Chronicle', 'Odyssey',
    'Kingdom', 'Empire', 'Republic', 'Nation', 'World', 'Universe', 'Dimension',
    'Reality', 'Illusion', 'Memory', 'Vision', 'Mission', 'Journey', 'Quest',
    'Adventure', 'Expedition', 'Voyage', 'Flight', 'Escape', 'Pursuit', 'Hunt',
    'Battle', 'War', 'Conflict', 'Revolution', 'Rebellion', 'Uprising', 'Siege',
    'Warrior', 'Soldier', 'Fighter', 'Hero', 'Villain', 'Stranger', 'Traveler',
    'Pioneer', 'Explorer', 'Settler', 'Refugee', 'Prisoner', 'Fugitive', 'Outlaw',
    'Detective', 'Agent', 'Spy', 'Assassin', 'Hunter', 'Guardian', 'Protector',
    'Monster', 'Creature', 'Beast', 'Demon', 'Angel', 'Ghost', 'Spirit', 'Dragon',
    'Phoenix', 'Serpent', 'Wolf', 'Eagle', 'Lion', 'Tiger', 'Bear', 'Shark'
]

VERBS = [
    'Returns', 'Falls', 'Rises', 'Begins', 'Ends', 'Awakens', 'Burns', 'Freezes',
    'Vanishes', 'Appears', 'Fights', 'Surrenders', 'Escapes', 'Arrives', 'Departs',
    'Remembers', 'Forgets', 'Survives', 'Sacrifices', 'Conquers', 'Defends',
    'Attacks', 'Retreats', 'Advances', 'Strikes', 'Crashes', 'Explodes', 'Collapses',
    'Transforms', 'Evolves', 'Revolves', 'Descends', 'Ascends', 'Dives', 'Soars',
    'Shatters', 'Crumbles', 'Melts', 'Freezes', 'Ignites', 'Extinguishes',
    'Whispers', 'Screams', 'Echoes', 'Resonates', 'Fades', 'Shines', 'Glows',
    'Reveals', 'Conceals', 'Opens', 'Closes', 'Unfolds', 'Withers', 'Blooms',
    'Marches', 'Wanders', 'Stumbles', 'Crawls', 'Leaps', 'Sprints'
]

COOL_WORDS = [
    'Zenith', 'Nexus', 'Odyssey', 'Eclipse', 'Infinity', 'Legacy', 'Genesis',
    'Requiem', 'Mirage', 'Phantom', 'Vortex', 'Horizon', 'Avalanche', 'Tsunami',
    'Cascade', 'Paradox', 'Spectrum', 'Matrix', 'Omega', 'Alpha', 'Apex', 'Nova',
    'Pinnacle', 'Epoch', 'Catalyst', 'Enigma', 'Cipher', 'Labyrinth', 'Relic',
    'Artifact', 'Singularity', 'Aftermath', 'Harbinger', 'Sentinel', 'Vanguard',
    'Citadel', 'Bastion', 'Sanctuary', 'Asylum', 'Purgatory', 'Limbo', 'Nirvana',
    'Armageddon', 'Ragnarok', 'Valhalla', 'Atlantis', 'Babylon', 'Camelot', 'Asgard'
]

PLACES = [
    'New York', 'London', 'Paris', 'Tokyo', 'Berlin', 'Moscow', 'Rome', 'Cairo',
    'Beijing', 'Sydney', 'Chicago', 'Miami', 'Vegas', 'Havana', 'Casablanca',
    'Shanghai', 'Dubai', 'Mumbai', 'Rio', 'Hawaii', 'Alaska', 'Siberia',
    'Amazon', 'Sahara', 'Antarctic', 'Everest', 'Bermuda', 'Transylvania', 'Babylon'
]

NUM_ROWS = 28_000_000  # ~1.1 ГБ

def random_title(i):
    """Генерирует максимально разнообразное название фильма"""
    style = random.randint(1, 10)
    
    if style == 1:
        # Прилагательное + Существительное
        return f"{random.choice(ADJECTIVES)} {random.choice(NOUNS)}"
    elif style == 2:
        # The + Прилагательное + Существительное
        return f"The {random.choice(ADJECTIVES)} {random.choice(NOUNS)}"
    elif style == 3:
        # Существительное + глагол
        return f"{random.choice(NOUNS)} {random.choice(VERBS)}"
    elif style == 4:
        # The + Существительное + of + Место
        return f"The {random.choice(NOUNS)} of {random.choice(PLACES)}"
    elif style == 5:
        # Прилагательное + Существительное + номер (сиквел)
        return f"{random.choice(ADJECTIVES)} {random.choice(NOUNS)} {random.randint(2, 9)}"
    elif style == 6:
        # Короткое крутое слово
        return random.choice(COOL_WORDS)
    elif style == 7:
        # Прилагательное + Прилагательное + Существительное
        return f"{random.choice(ADJECTIVES)} {random.choice(ADJECTIVES)} {random.choice(NOUNS)}"
    elif style == 8:
        # Существительное + in + Место
        return f"{random.choice(NOUNS)} in {random.choice(PLACES)}"
    elif style == 9:
        # The + Существительное + глагол
        return f"The {random.choice(NOUNS)} {random.choice(VERBS)}"
    else:
        # Имя + 's + Существительное
        names = ['Jack', 'Rose', 'Max', 'Sam', 'Leo', 'Emma', 'Lucas', 'Mia',
                'Noah', 'Zoe', 'Ethan', 'Ava', 'Axel', 'Ivy', 'Jude', 'Luna']
        return f"{random.choice(names)}'s {random.choice(NOUNS)}"

def generate_csv(filename='data.csv'):
    print(f"Старт генерации {NUM_ROWS // 1_000_000} млн строк...")
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['id', 'title', 'genre', 'year', 'rating'])
        for i in range(1, NUM_ROWS + 1):
            if i % 1_000_000 == 0:
                print(f"Сгенерировано {i // 1_000_000} млн строк...")
            title = random_title(i)
            genre = random.choice(GENRES)
            year = random.randint(1920, 2024)
            rating = round(random.uniform(1.0, 10.0), 1)
            writer.writerow([i, title, genre, year, rating])
    
    size_gb = os.path.getsize(filename) / (1024**3)
    print(f'Файл создан: {filename}, размер {size_gb:.2f} ГБ')

if __name__ == '__main__':
    generate_csv()
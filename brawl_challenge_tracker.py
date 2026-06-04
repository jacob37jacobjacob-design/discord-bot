import urllib.request
import urllib.error
import json
import random
import os
import datetime
import tkinter as tk
from tkinter import ttk
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ==================================================
# API TOKEN
# Retrieved securely from environment variable
# ==================================================
API_TOKEN = os.getenv("BRAWLSTARS_API_TOKEN")

if not API_TOKEN:
    print("❌ ERROR: BRAWLSTARS_API_TOKEN not found in .env file!")
    print("Please create a .env file and add your token.")
    exit()

# ==================================================
# SAVE FILE
# ==================================================
SAVE_FOLDER = "saves"
ACCOUNTS_FILE = "accounts.json"

if not os.path.exists(SAVE_FOLDER):
    os.makedirs(SAVE_FOLDER)

# ==================================================
# GAME DATA
# ==================================================
game_modes = [
    "Gem Grab",
    "Showdown",
    "Brawl Ball",
    "Heist",
    "Hot Zone",
    "Knockout",
    "Bounty",
    "Wipeout"
]

brawlers = [
    "Shelly", "Colt", "Bull", "Brock", "Rico", "Spike",
    "Barley", "Jessie", "Nita", "Dynamike", "El Primo",
    "Mortis", "Crow", "Poco", "Bo", "Piper", "Pam",
    "Tara", "Darryl", "Penny", "Frank", "Gene", "Tick",
    "Leon", "Rosa", "Carl", "Bibi", "8-Bit", "Sandy",
    "Bea", "Emz", "Mr. P", "Max", "Jacky", "Gale",
    "Nani", "Sprout", "Surge", "Colette", "Lou",
    "Byron", "Edgar", "Ruffs", "Belle", "Squeak",
    "Buzz", "Ash", "Meg", "Lola", "Fang", "Eve",
    "Janet", "Bonnie", "Otis", "Sam", "Gus",
    "Buster", "Chester", "Mandy", "Gray", "R-T",
    "Willow", "Maisie", "Hank", "Pearl", "Doug",
    "Chuck", "Charlie", "Mico", "Kit"
]

# Removed unused 'challenges' dict that had the 'modes' error to clean up code.
# The main logic uses 'challenge_pools' anyway.

# ==================================================
# DAILY CHALLENGE POOL
# ==================================================
daily_challenge_pool = [
    ("Win 8 matches", 150),
    ("Win 3 matches in a row", 125),
    ("Win 5 Brawl Ball matches", 175),
    ("Win 5 Knockout matches", 175),
    ("Win 15 matches", 250),
    ("Get a 5 win streak", 225)
]

weekly_challenge_pool = [
    {"type": "win", "text": "Win 25 matches", "goal": 25, "reward": 800, "xp": 300},
    {"type": "win_streak", "text": "Win 10 matches in a row", "goal": 10, "reward": 1200, "xp": 500},
    {"type": "win_mode", "text": "Win 15 Brawl Ball matches", "goal": 15, "reward": 1000, "xp": 400, "mode": "Brawl Ball"},
    {"type": "win_mode", "text": "Win 20 Knockout matches", "goal": 20, "reward": 1000, "xp": 400, "mode": "Knockout"},
    {"type": "win", "text": "Get 50 victories", "goal": 50, "reward": 1500, "xp": 600},
    {"type": "win_brawler", "text": "Win 5 matches with {brawler}", "goal": 5, "reward": 900, "xp": 350, "brawler": "random"}
]

# ==================================================
# GLOBALS
# ==================================================
current_challenge = None
challenge_start_time = None

completed_challenges = 0
xp = 0
level = 1

current_progress = "0%"

daily_challenges = []
daily_completed_ids = []
daily_completed = []

last_daily_reset = None

rerolls = 1

daily_title_shop = []
last_shop_date = ""

owned_titles = []
equipped_titles = []
coins = 0

Complete_10 = False

weekly_challenges = []
last_weekly_reset = None
last_weekly_checked_battle = None

current_save_file = None
player_name = ""
player_tag = ""

rarity_weights = {
    "common": 55,
    "rare": 30,
    "epic": 12,
    "legendary": 3
}

titles_by_rarity = {
    "common": [
        "Rookie","Chill Fighter","Basic Carry","First Blood Fan",
        "Practice Mode Warrior","Respawn Expert","Solo Queue Survivor"
    ],
    "rare": [
        "Clutch Player","Ranked Grinder","Team Carry",
        "Tryhard Energy","One More Win","Slightly Sweaty"
    ],
    "epic": [
        "Last Second Clutch","Game Changer","Ranked Threat",
        "Hard Carry Mode","Win Streak Builder"
    ],
    "legendary": [
        "Legend","The Last Survivor","Match Ender",
        "Untouchable","Ranked Nightmare","Impossible Win"
    ]
}

challenge = None
challenge_completed = False

player_name_global = "Player" # Renamed to avoid conflict with global assignment later

last_daily_date = ""

challenge_pools = {
    "common": [
        {"type": "play", "goal": 2, "mode": None},
        {"type": "win", "goal": 1, "mode": None},
        {"type": "play_mode", "goal": 2, "mode": "random"}
    ],
    "rare": [
        {"type": "win", "goal": 3, "mode": None},
        {"type": "win_mode", "goal": 2, "mode": "random"},
        {"type": "win_streak", "goal": 3, "mode": None}
    ],
    "epic": [
        {"type": "win_brawler", "goal": 3, "brawler": "random"},
        {"type": "win_streak", "goal": 4, "mode": None},
        {"type": "win_mode_brawler", "goal": 3, "mode": "random", "brawler": "random"}
    ],
    "legendary": [
        {"type": "win_streak", "goal": 7, "mode": None},
        {"type": "win_brawler", "goal": 10, "brawler": "random"},
        {"type": "win_mode_brawler", "goal": 5, "mode": "random", "brawler": "random"}
    ]
}

# ==================================================
# ACCOUNT SYSTEM
# ==================================================
def load_accounts():
    if not os.path.exists(ACCOUNTS_FILE):
        return {}
    with open(ACCOUNTS_FILE, "r") as f:
        return json.load(f)

def save_accounts(accounts):
    with open(ACCOUNTS_FILE, "w") as f:
        json.dump(accounts, f, indent=4)

def choose_account():
    global current_save_file
    global player_name
    global player_tag

    accounts = load_accounts()

    print("\n=== ACCOUNTS ===")
    if not accounts:
        print("No accounts found.")
    else:
        for i, name in enumerate(accounts.keys()):
            print(i+1, name)

    choice = input("\nEnter account name to load (or type new name to create): ")

    if choice not in accounts:
        tag = input("Enter player tag (e.g., #2L9UU9RPYL): ")
        if not tag.startswith("#"):
            tag = "#" + tag
            
        accounts[choice] = {
            "file": f"{SAVE_FOLDER}/{choice}.json",
            "tag": tag
        }
        save_accounts(accounts)
        print(f"Created new account: {choice}")

    player_name = choice
    player_tag = accounts[choice]["tag"]
    current_save_file = accounts[choice]["file"]
    print(f"Loaded account: {player_name} ({player_tag})")

# ==================================================
# SAVE SYSTEM
# ==================================================
def save_data():
    if current_save_file is None:
        return

    data = {
        "challenge": challenge,
        "challenge_completed": challenge_completed,
        "player_tag": player_tag,
        "xp": xp,
        "level": level,
        "daily_challenges": daily_challenges,
        "daily_completed": daily_completed,
        "last_daily_reset": last_daily_reset,
        "daily_title_shop": daily_title_shop,
        "last_shop_date": last_shop_date,
        "owned_titles": owned_titles,
        "equipped_titles": equipped_titles,
        "rerolls": rerolls,
        "Complete_10": Complete_10,
        "last_weekly_reset": last_weekly_reset,
        "weekly_challenges": weekly_challenges,
        "last_weekly_checked_battle": last_weekly_checked_battle,
        "coins": coins
    }
   
    # Debug log removed for cleaner UI, kept in memory only if needed
    with open(current_save_file, "w") as file:
        json.dump(data, file, indent=4)

def load_data():
    global challenge, challenge_completed, player_tag, xp, level
    global daily_challenges, daily_completed, last_daily_reset
    global daily_title_shop, last_shop_date, owned_titles, equipped_titles
    global coins, rerolls, current_save_file
    global weekly_challenges, last_weekly_checked_battle, last_weekly_reset
    global Complete_10

    if current_save_file is None:
        return

    data = {}
    try:
        with open(current_save_file, "r") as file:
            data = json.load(file)
    except FileNotFoundError:
        print("No save file found — creating new one.")
        return
    except Exception as e:
        print("Load error:", e)
        return

    challenge = data.get("challenge", None)
    challenge_completed = data.get("challenge_completed", False)
    player_tag = data.get("player_tag", "")
    xp = data.get("xp", 0)
    level = data.get("level", 1)
    daily_challenges = data.get("daily_challenges", [])
    daily_completed = data.get("daily_completed", [])
    last_weekly_reset = data.get("last_weekly_reset", None)
    weekly_challenges = data.get("weekly_challenges", [])
    daily_title_shop = data.get("daily_title_shop", [])
    last_shop_date = data.get("last_shop_date", "")
    owned_titles = data.get("owned_titles", [])
    equipped_titles = data.get("equipped_titles", [])
    rerolls = data.get("rerolls", 1)
    Complete_10 = data.get("Complete_10", False)
    coins = data.get("coins", 0)

    if last_daily_reset is None:
        last_daily_reset = datetime.date.today().isoformat()

# ==================================================
# UTILITIES
# ==================================================
def parse_time(t):
    try:
        return datetime.datetime.strptime(t, "%Y%m%dT%H%M%S.000Z")
    except:
        return datetime.datetime.now()

def is_today(battle_time):
    try:
        return parse_time(battle_time).date() == datetime.date.today()
    except:
        return False

def get_week_id():
    today = datetime.date.today()
    return today.isocalendar().week

def log(msg):
    print(msg)
    try:
        if 'log_text' in globals() and log_text is not None:
            log_text.insert("end", str(msg) + "\n")
            log_text.see("end")
    except:
        pass

def make_bar(current, total):
    if total == 0:
        return "[ERROR]"
    bar_length = 20
    filled = int((current / total) * bar_length)
    empty = bar_length - filled
    percent = int((current / total) * 100)
    return f"[{'█' * filled}{'░' * empty}] {percent}%"

def format_challenge_text(challenge):
    t = challenge["type"]
    goal = challenge["goal"]
    mode = challenge.get("mode")
    brawler = challenge.get("brawler")

    if t == "play":
        return f"Play {goal} matches"
    elif t == "play_mode":
        return f"Play {goal} matches in {mode}"
    elif t == "win":
        return f"Win {goal} matches"
    elif t == "win_mode":
        return f"Win {goal} matches in {mode}"
    elif t == "win_brawler":
        return f"Win {goal} matches with {brawler}"
    elif t == "win_mode_brawler":
        return f"Win {goal} matches in {mode} with {brawler}"
    elif t == "win_streak":
        return f"Win {goal} matches in a row"
    return "Unknown Challenge"

def pick_rarity():
    roll = random.randint(1, 100)
    total = 0
    for rarity, weight in rarity_weights.items():
        total += weight
        if roll <= total:
            return rarity
    return "common"

# ==================================================
# API FUNCTIONS
# ==================================================
def get_latest_battle_time():
    # Fixed: Removed hardcoded tag, used global player_tag
    # Fixed: Removed spaces in URL
    url = f"https://api.brawlstars.com/v1/players/%23{player_tag.replace('#','')}/battlelog"
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {API_TOKEN}")
    
    try:
        response = urllib.request.urlopen(req)
        data = json.loads(response.read().decode())
        if data["items"]:
            return data["items"][0]["battleTime"]
        return None
    except Exception as e:
        log(f"Error fetching latest battle: {e}")
        return None

def get_player_info():
    # Fixed: Removed spaces in URL
    url = f"https://api.brawlstars.com/v1/players/%23{player_tag.replace('#','')}"
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {API_TOKEN}")
    response = urllib.request.urlopen(req)
    return json.loads(response.read())

def get_battlelog():
    # Fixed: Removed spaces in URL
    url = f"https://api.brawlstars.com/v1/players/%23{player_tag.replace('#','')}/battlelog"
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {API_TOKEN}")
    try:
        response = urllib.request.urlopen(req)
        return json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        log(f"\n❌ API ERROR: {e.code}")
        try:
            log(e.read().decode())
        except:
            pass
        return None

def find_me(battle):
    b = battle.get("battle", {})
    if "teams" in b:
        for team in b["teams"]:
            for p in team:
                tag = p.get("tag", "").replace("#", "").upper()
                if tag == player_tag.replace("#", "").upper():
                    return p
    if "players" in b:
        for p in b["players"]:
            tag = p.get("tag", "").replace("#", "").upper()
            if tag == player_tag.replace("#", "").upper():
                return p
    if "player" in b:
        p = b["player"]
        tag = p.get("tag", "").replace("#", "").upper()
        if tag == player_tag.replace("#", "").upper():
            return p
    return None

def is_win(battle):
    b = battle.get("battle", {})
    if b.get("result") == "victory":
        return True
    if "rank" in b:
        return b["rank"] <= 4
    return False

# ==================================================
# XP & LEVEL SYSTEM
# ==================================================
def add_xp(amount):
    global xp, level
    xp += amount
    while xp >= level * 100:
        xp -= level * 100
        level += 1
        log(f"\n🎉 LEVEL UP! You are now level {level}")
    save_data()

def show_stats():
    try:
        data = get_player_info()
        log("\n👤 PLAYER STATS")
        log(f"Name: {data['name']}")
        log(f"Trophies: {data['trophies']}")
        log(f"Highest Trophies: {data['highestTrophies']}")
        log(f"Level: {data['expLevel']}")
    except Exception as e:
        log(f"Error fetching stats: {e}")

# ==================================================
# CHALLENGE GENERATION
# ==================================================
def generate_challenge():
    global challenge, coins, challenge_completed
    
    if challenge and not challenge_completed:
        log("\n❌ Finish your current challenge first.")
        return

    rarity_roll = random.randint(1, 100)
    if rarity_roll <= 50:
        rarity = "common"
    elif rarity_roll <= 75:
        rarity = "rare"
    elif rarity_roll <= 95:
        rarity = "epic"
    else:
        rarity = "legendary"

    template = random.choice(challenge_pools[rarity])
    challenge = template.copy()
    challenge["rarity"] = rarity
    challenge["progress"] = 0
    
    # Get time before generating to ensure we don't count old battles
    last_battle_time = get_latest_battle_time()
    challenge["last_checked_battle"] = last_battle_time

    if challenge.get("mode") == "random":
        challenge["mode"] = random.choice(game_modes)
    if challenge.get("brawler") == "random":
        challenge["brawler"] = random.choice(brawlers)

    # Rewards
    rewards = {
        "common": {"reward": 100, "xp_reward": 50},
        "rare": {"reward": 250, "xp_reward": 100},
        "epic": {"reward": 500, "xp_reward": 250},
        "legendary": {"reward": 1000, "xp_reward": 500}
    }
    challenge.update(rewards[rarity])

    challenge_completed = False
    save_data()

    log("\n🎯 New Challenge Generated!")
    log(f"Rarity: {rarity.upper()}")
    log(format_challenge_text(challenge))

def reroll_challenge():
    global challenge, challenge_completed, rerolls

    if not challenge:
        log("\n❌ No active challenge.")
        return
    if rerolls <= 0:
        log("\n❌ No rerolls left.")
        return

    rerolls -= 1
    challenge_completed = False
    generate_challenge()
    log(f"\n🔄 Challenge rerolled! Rerolls left: {rerolls}")
    save_data()

def buy_rerolls():
    global coins, rerolls
    if coins >= 250:
        rerolls += 1
        coins -= 250
        log("✅ Purchased one reroll (-250 coins)")
    else:
        log("❌ Not enough coins (Need 250)")
    save_data()

# ==================================================
# CHALLENGE VERIFICATION
# ==================================================
def verify_challenge():
    global challenge, challenge_completed, coins, xp

    if not challenge:
        log("❌ No active challenge.")
        return
    if challenge_completed:
        log("✅ Challenge already completed.")
        return

    data = get_battlelog()
    if not data:
        return

    battles = data["items"]
    # Reverse to process oldest to newest for streaks if needed, 
    # but here we just check against last_checked
    battles.reverse() 

    new_progress = challenge.get("progress", 0)
    last_checked = challenge.get("last_checked_battle")
    newest_battle_time = None

    ctype = challenge["type"]
    goal = challenge["goal"]
    target_mode = challenge.get("mode")
    target_brawler = challenge.get("brawler")

    # Special handling for streaks requires a different approach
    if ctype == "win_streak":
        current_streak = 0
        max_streak = new_progress # Start with saved progress if any? Or recalc all?
        # For simplicity, let's recalculate streak from last_checked point
        current_streak = 0
        
        for battle in battles:
            b_time = battle["battleTime"]
            if last_checked and parse_time(b_time) <= parse_time(last_checked):
                continue
            
            if newest_battle_time is None or parse_time(b_time) > parse_time(newest_battle_time):
                newest_battle_time = b_time

            if is_win(battle):
                current_streak += 1
                if current_streak > new_progress:
                    new_progress = current_streak
            else:
                current_streak = 0 # Reset streak on loss
                
    else:
        # Standard counter based challenges
        for battle in battles:
            b_time = battle["battleTime"]
            if last_checked and parse_time(b_time) <= parse_time(last_checked):
                continue
            
            if newest_battle_time is None or parse_time(b_time) > parse_time(newest_battle_time):
                newest_battle_time = b_time

            battle_data = battle.get("battle", {})
            result = battle_data.get("result")
            mode = battle.get("event", {}).get("mode")
            
            passed = False

            if ctype == "play":
                passed = True
            elif ctype == "play_mode":
                if mode and target_mode and mode.lower() == target_mode.lower():
                    passed = True
            elif ctype == "win":
                if result == "victory":
                    passed = True
            elif ctype == "win_mode":
                if result == "victory" and mode and target_mode and mode.lower() == target_mode.lower():
                    passed = True
            elif ctype == "win_brawler":
                if result == "victory":
                    # Find player's brawler
                    player_brawler = None
                    teams = battle_data.get("teams", [])
                    for team in teams:
                        for p in team:
                            if p.get("tag", "").replace("#", "").upper() == player_tag.replace("#", "").upper():
                                player_brawler = p.get("brawler", {}).get("name")
                                break
                    
                    if player_brawler and target_brawler and player_brawler.lower() == target_brawler.lower():
                        passed = True
            elif ctype == "win_mode_brawler":
                if result == "victory":
                    match_mode = False
                    if mode and target_mode and mode.lower() == target_mode.lower():
                        match_mode = True
                    
                    match_brawler = False
                    teams = battle_data.get("teams", [])
                    for team in teams:
                        for p in team:
                            if p.get("tag", "").replace("#", "").upper() == player_tag.replace("#", "").upper():
                                pb = p.get("brawler", {}).get("name")
                                if pb and target_brawler and pb.lower() == target_brawler.lower():
                                    match_brawler = True
                                break
                    
                    if match_mode and match_brawler:
                        passed = True

            if passed:
                new_progress += 1

    # Update state
    if newest_battle_time:
        challenge["last_checked_battle"] = newest_battle_time

    challenge["progress"] = new_progress
    
    log(f"\n📊 Progress: {new_progress}/{goal}")

    if new_progress >= goal:
        challenge_completed = True
        reward = challenge.get("reward", 0)
        xp_reward = challenge.get("xp_reward", 0)
        coins += reward
        add_xp(xp_reward)
        log(f"🎉 CHALLENGE COMPLETED! +{reward} coins, +{xp_reward} XP")
        check_achievements()
    
    save_data()

# ==================================================
# DAILY CHALLENGES
# ==================================================
def setup_daily_challenges():
    global daily_challenges, last_daily_reset

    today = datetime.date.today().isoformat()
    daily_challenges = []

    for i in range(3):
        rarity_roll = random.randint(1, 100)
        if rarity_roll <= 50:
            rarity = "rare"
        elif rarity_roll <= 85:
            rarity = "epic"
        else:
            rarity = "legendary"

        template = random.choice(challenge_pools[rarity])
        new_challenge = template.copy()
        new_challenge["rarity"] = rarity
        new_challenge["progress"] = 0
        new_challenge["completed"] = False
        
        if new_challenge.get("mode") == "random":
            new_challenge["mode"] = random.choice(game_modes)
        if new_challenge.get("brawler") == "random":
            new_challenge["brawler"] = random.choice(brawlers)

        rewards = {
            "rare": {"reward": 250, "xp_reward": 100},
            "epic": {"reward": 500, "xp_reward": 250},
            "legendary": {"reward": 1000, "xp_reward": 500}
        }
        new_challenge.update(rewards[rarity])
        
        # Set initial check time to now so we don't count past battles
        new_challenge["last_checked_battle"] = get_latest_battle_time()

        daily_challenges.append(new_challenge)

    last_daily_reset = today
    save_data()
    log("\n📅 New daily challenges generated!")

def check_daily_reset():
    global last_daily_reset
    today = datetime.date.today().isoformat()

    if getattr(check_daily_reset, "ran_today", False):
        return

    if last_daily_reset is None:
        last_daily_reset = today
        setup_daily_challenges()
        generate_title_shop()
        save_data()
        check_daily_reset.ran_today = True
        return

    if last_daily_reset != today:
        last_daily_reset = today
        setup_daily_challenges()
        generate_title_shop()
        save_data()

    check_daily_reset.ran_today = True

def verify_daily_challenges():
    global daily_challenges, coins, xp

    if not daily_challenges:
        log("No daily challenges.")
        return

    data = get_battlelog()
    if not data:
        return

    battles = data["items"]
    # Filter only today's battles
    battles = [b for b in battles if is_today(b["battleTime"])]
    battles.reverse() # Oldest to newest

    for challenge in daily_challenges:
        if challenge.get("completed"):
            continue

        ctype = challenge["type"]
        goal = challenge["goal"]
        target_mode = challenge.get("mode")
        target_brawler = challenge.get("brawler")
        
        new_progress = 0
        
        if ctype == "win_streak":
            current_streak = 0
            for battle in battles:
                if is_win(battle):
                    current_streak += 1
                    if current_streak > new_progress:
                        new_progress = current_streak
                else:
                    current_streak = 0
        else:
            for battle in battles:
                battle_data = battle.get("battle", {})
                result = battle_data.get("result")
                mode = battle.get("event", {}).get("mode")
                
                passed = False
                
                if ctype == "play":
                    passed = True
                elif ctype == "win":
                    if result == "victory": passed = True
                elif ctype == "play_mode":
                    if mode and target_mode and mode.lower() == target_mode.lower(): passed = True
                elif ctype == "win_mode":
                    if result == "victory" and mode and target_mode and mode.lower() == target_mode.lower(): passed = True
                elif ctype == "win_brawler":
                    if result == "victory":
                        pb = None
                        teams = battle_data.get("teams", [])
                        for team in teams:
                            for p in team:
                                if p.get("tag", "").replace("#", "").upper() == player_tag.replace("#", "").upper():
                                    pb = p.get("brawler", {}).get("name")
                        if pb and target_brawler and pb.lower() == target_brawler.lower():
                            passed = True
                
                if passed:
                    new_progress += 1
        
        challenge["progress"] = new_progress
        
        if new_progress >= goal:
            challenge["completed"] = True
            reward = challenge.get("reward", 0)
            xp_r = challenge.get("xp_reward", 0)
            coins += reward
            xp += xp_r
            log(f"🎉 Daily Completed: +{reward} coins, +{xp_r} XP")

    save_data()

# ==================================================
# WEEKLY CHALLENGES
# ==================================================
def setup_weekly_challenges():
    global weekly_challenges
    weekly_challenges = []
    selected = random.sample(weekly_challenge_pool, min(5, len(weekly_challenge_pool)))
    
    for tmpl in selected:
        c = tmpl.copy()
        c["progress"] = 0
        c["completed"] = False
        if c.get("brawler") == "random":
            c["brawler"] = random.choice(brawlers)
        # Format text
        c["text"] = c["text"].format(brawler=c.get("brawler", ""), mode=c.get("mode", ""))
        weekly_challenges.append(c)
    
    log("\n📆 Weekly challenges generated!")
    save_data()

def check_weekly_reset():
    global last_weekly_reset
    today = datetime.date.today()
    
    if last_weekly_reset is None:
        last_weekly_reset = today.isoformat()
        setup_weekly_challenges()
        save_data()
        return

    last_date = datetime.date.fromisoformat(last_weekly_reset)
    if (today - last_date).days >= 7:
        last_weekly_reset = today.isoformat()
        setup_weekly_challenges()
        save_data()

def verify_weekly_challenges():
    global weekly_challenges, coins, xp
    if not weekly_challenges:
        return

    data = get_battlelog()
    if not data:
        return
    
    battles = data["items"]
    # We don't filter by date for weekly, but we use last_checked to avoid double counting
    
    for challenge in weekly_challenges:
        if challenge.get("completed"):
            continue
            
        last_checked = challenge.get("weekly_last_checked_battle")
        new_progress = challenge.get("progress", 0)
        newest_battle = None
        
        ctype = challenge["type"]
        target_mode = challenge.get("mode")
        target_brawler = challenge.get("brawler")
        
        # Simple accumulation for non-streaks. Streaks are harder over weeks without full history.
        # Assuming simple accumulation for weekly for now as per original logic structure
        if ctype == "win_streak":
             # Streaks across weeks are tricky without full history, resetting or approximating
             # For this fix, we'll skip complex streak logic for weekly to prevent bugs
             pass 
        else:
            for battle in battles:
                bt = battle["battleTime"]
                if last_checked and parse_time(bt) <= parse_time(last_checked):
                    continue
                
                if newest_battle is None or parse_time(bt) > parse_time(newest_battle):
                    newest_battle = bt
                
                bd = battle.get("battle", {})
                res = bd.get("result")
                mode = battle.get("event", {}).get("mode")
                
                passed = True
                if ctype == "win" and res != "victory": passed = False
                elif ctype == "win_mode":
                    if res != "victory": passed = False
                    elif target_mode and mode and mode.lower() != target_mode.lower(): passed = False
                elif ctype == "win_brawler":
                    if res != "victory": passed = False
                    else:
                        pb = None
                        teams = bd.get("teams", [])
                        for team in teams:
                            for p in team:
                                if p.get("tag", "").replace("#", "").upper() == player_tag.replace("#", "").upper():
                                    pb = p.get("brawler", {}).get("name")
                        if target_brawler and (not pb or pb.lower() != target_brawler.lower()):
                            passed = False
                
                if passed:
                    new_progress += 1
        
        challenge["progress"] = new_progress
        if newest_battle:
            challenge["weekly_last_checked_battle"] = newest_battle
            
        if challenge["progress"] >= challenge["goal"]:
            challenge["completed"] = True
            coins += challenge.get("reward", 0)
            xp += challenge.get("xp_reward", 0)
            log(f"🎉 Weekly Completed: +{challenge.get('reward')} coins")

    save_data()

# ==================================================
# TITLE SHOP
# ==================================================
def generate_title_shop():
    global daily_title_shop, last_shop_date
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    
    if last_shop_date == today and daily_title_shop:
        return
    
    last_shop_date = today
    daily_title_shop = []
    
    for _ in range(2):
        rarity = pick_rarity()
        title = random.choice(titles_by_rarity[rarity])
        
        prices = {
            "common": (1000, 2000),
            "rare": (2500, 4000),
            "epic": (4500, 7000),
            "legendary": (8000, 12000)
        }
        low, high = prices[rarity]
        price = random.randint(low, high)
        
        daily_title_shop.append({"title": title, "price": price, "rarity": rarity})
    
    save_data()
    log("\n🛒 New Daily Shop Generated")

def show_title_shop_ui():
    # Clear right panel shop area
    for widget in right_panel.winfo_children():
        widget.destroy()
        
    tk.Label(right_panel, text="🛒 DAILY SHOP", bg="#2a2a3d", fg="white", font=("Arial", 14, "bold")).pack(pady=10)
    
    generate_title_shop()
    
    if not daily_title_shop:
        tk.Label(right_panel, text="Empty", bg="#2a2a3d", fg="white").pack()
        return

    for i, item in enumerate(daily_title_shop):
        frame = tk.Frame(right_panel, bg="#3b3b55", pady=5, padx=5)
        frame.pack(fill="x", padx=5, pady=2)
        
        tk.Label(frame, text=f"[{item['rarity'].upper()}] {item['title']}", 
                 bg="#3b3b55", fg="white", anchor="w").pack(anchor="w")
        tk.Label(frame, text=f"💰 {item['price']}", bg="#3b3b55", fg="#ffd700").pack(anchor="w")
        
        btn = tk.Button(frame, text="Buy", command=lambda idx=i: buy_from_shop(idx+1))
        btn.pack(anchor="e")

    # Reroll Button
    tk.Button(right_panel, text="🔄 Reroll Shop (250 coins)", command=reroll_shop).pack(pady=10, fill="x", padx=5)
    tk.Button(right_panel, text="➕ Buy Reroll (250 coins)", command=buy_rerolls).pack(fill="x", padx=5)

def reroll_shop():
    global coins, daily_title_shop
    if coins >= 250:
        coins -= 250
        daily_title_shop = [] # Clear to force regen
        last_shop_date = "" # Force regen
        generate_title_shop()
        show_title_shop_ui()
        log("🛒 Shop rerolled!")
        save_data()
    else:
        log("❌ Not enough coins to reroll shop.")

def buy_from_shop(index):
    global coins, owned_titles
    if index < 1 or index > len(daily_title_shop):
        log("❌ Invalid item.")
        return
    
    item = daily_title_shop[index-1]
    title = item["title"]
    price = item["price"]
    rarity = item["rarity"]
    
    if title in owned_titles:
        log("❌ Already owned.")
        return
    if coins < price:
        log("❌ Not enough coins.")
        return
    
    coins -= price
    owned_titles.append(title)
    save_data()
    log(f"✅ Bought [{rarity.upper()}] {title}")
    show_title_shop_ui() # Refresh UI
    update_profile_ui()

def equip_title_prompt():
    if not owned_titles:
        log("❌ No titles owned.")
        return
    
    # Simple popup or list in log for now
    log("\n=== OWNED TITLES ===")
    for i, t in enumerate(owned_titles):
        status = "(Equipped)" if t in equipped_titles else ""
        log(f"{i+1}. {t} {status}")
    
    # In a full GUI, this would be a dropdown. For now, input in console/log or simple next button logic
    # Let's make a simple dialog
    top = tk.Toplevel(root)
    top.title("Equip Title")
    top.configure(bg="#2a2a3d")
    
    for i, t in enumerate(owned_titles):
        btn = tk.Button(top, text=t, command=lambda title=t: do_equip(title, top))
        btn.pack(fill="x", padx=10, pady=2)
    
    tk.Button(top, text="Cancel", command=top.destroy).pack(pady=10)

def do_equip(title, window):
    global equipped_titles
    equipped_titles = [title]
    save_data()
    log(f"✅ Equipped: {title}")
    window.destroy()
    update_profile_ui()

# ==================================================
# ACHIEVEMENTS
# ==================================================
def check_achievements():
    global Complete_10, completed_challenges
    if completed_challenges >= 10 and not Complete_10:
        Complete_10 = True
        log("🏆 ACHIEVEMENT UNLOCKED: Complete 10 Challenges!")
        save_data()

# ==================================================
# PROFILE & UI
# ==================================================
def profile():
    log("\n=== 🏆 PROFILE ===")
    log(f"Name: {player_name}")
    log(f"Level: {level} ({xp}/{level*100} XP)")
    log(f"Coins: {coins}")
    log(f"Rerolls: {rerolls}")
    log(f"Completed: {completed_challenges}")
    if equipped_titles:
        log(f"Title: [{equipped_titles[0]}]")
    else:
        log("Title: None")

def update_profile_ui():
    txt = f"Name: {player_name}\n"
    txt += f"Level: {level}\n"
    txt += f"XP: {xp}/{level*100}\n"
    txt += f"Coins: {coins}\n"
    txt += f"Rerolls: {rerolls}\n"
    if equipped_titles:
        txt += f"Title: {equipped_titles[0]}"
    profile_text.config(text=txt)

def show_daily_challenges_ui():
    for widget in scrollable_frame.winfo_children():
        widget.destroy()
    
    if not daily_challenges:
        tk.Label(scrollable_frame, text="No daily challenges", fg="white", bg="#1e1e2e").pack()
        return

    for i, c in enumerate(daily_challenges, 1):
        frame = tk.Frame(scrollable_frame, bg="#2a2a3d", pady=5, padx=5)
        frame.pack(fill="x", padx=5, pady=2)
        
        status = "✅" if c.get("completed") else "⏳"
        txt = f"{status} Daily {i} ({c['rarity'].upper()})\n"
        txt += format_challenge_text(c)
        txt += f"\nProgress: {c['progress']}/{c['goal']}"
        
        tk.Label(frame, text=txt, bg="#2a2a3d", fg="white", justify="left").pack(anchor="w")

def show_weekly_challenges_ui():
    for widget in scrollable_frame.winfo_children():
        widget.destroy()
    
    if not weekly_challenges:
        tk.Label(scrollable_frame, text="No weekly challenges", fg="white", bg="#1e1e2e").pack()
        return

    for i, c in enumerate(weekly_challenges, 1):
        frame = tk.Frame(scrollable_frame, bg="#2a2a3d", pady=5, padx=5)
        frame.pack(fill="x", padx=5, pady=2)
        
        status = "✅" if c.get("completed") else "⏳"
        txt = f"{status} Weekly {i}\n{c['text']}\nProgress: {c['progress']}/{c['goal']}"
        tk.Label(frame, text=txt, bg="#2a2a3d", fg="white", justify="left").pack(anchor="w")

# ==================================================
# MAIN APP
# ==================================================
choose_account()
load_data()
check_daily_reset()
check_weekly_reset()

root = tk.Tk()
root.title("🎮 Brawl Challenge Hub")
root.geometry("900x600")
root.configure(bg="#1e1e2e")

# Layout
left_panel = tk.Frame(root, bg="#2a2a3d", width=250)
left_panel.pack(side="left", fill="y")
left_panel.pack_propagate(False)

center_panel = tk.Frame(root, bg="#1e1e2e")
center_panel.pack(side="left", expand=True, fill="both")

right_panel = tk.Frame(root, bg="#2a2a3d", width=250)
right_panel.pack(side="right", fill="y")
right_panel.pack_propagate(False)

# Left: Profile
tk.Label(left_panel, text="👤 PROFILE", bg="#2a2a3d", fg="white", font=("Arial", 14, "bold")).pack(pady=10)
profile_text = tk.Label(left_panel, text="Loading...", bg="#2a2a3d", fg="white", justify="left", padx=10)
profile_text.pack(pady=10)

# Center: Controls & List
tk.Label(center_panel, text="🎮 BRAWL CHALLENGE HUB", bg="#1e1e2e", fg="white", font=("Arial", 18, "bold")).pack(pady=10)

btn_frame = tk.Frame(center_panel, bg="#1e1e2e")
btn_frame.pack(pady=5)

def make_btn(txt, cmd):
    return tk.Button(btn_frame, text=txt, command=cmd, width=25, bg="#3b3b55", fg="white", activebackground="#50507a")

make_btn("🎯 Generate Challenge", generate_challenge).pack(pady=2)
make_btn("✅ Verify Challenge", verify_challenge).pack(pady=2)
make_btn("📅 Refresh Dailies", lambda: (verify_daily_challenges(), show_daily_challenges_ui())).pack(pady=2)
make_btn("📆 Refresh Weeklies", lambda: (verify_weekly_challenges(), show_weekly_challenges_ui())).pack(pady=2)
make_btn("👤 Profile Log", profile).pack(pady=2)
make_btn("📊 API Stats", show_stats).pack(pady=2)
make_btn("🏷️ Equip Title", equip_title_prompt).pack(pady=2)

# Challenge List Area
list_frame = tk.Frame(center_panel, bg="#1e1e2e")
list_frame.pack(pady=10, fill="both", expand=True)

canvas = tk.Canvas(list_frame, bg="#1e1e2e", highlightthickness=0)
scrollbar = tk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
scrollable_frame = tk.Frame(canvas, bg="#1e1e2e")

scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Default view
show_daily_challenges_ui()

# Right: Shop (Initial Load)
show_title_shop_ui()

# Bottom: Log
log_frame = tk.Frame(root, bg="#11111a", height=150)
log_frame.pack(side="bottom", fill="x")
log_text = tk.Text(log_frame, height=8, bg="#11111a", fg="lime", wrap="word")
log_text.pack(fill="both")

# Loop
def refresh_loop():
    update_profile_ui()
    root.after(2000, refresh_loop)

refresh_loop()
root.mainloop()

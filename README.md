# Brawl Stars Challenge Tracker

A Python GUI application that connects to the Brawl Stars API to generate, track, and verify daily and weekly challenges. Features include an XP system, level progression, coin rewards, a title shop, and automatic battle log tracking.

## ⚠️ Security Warning

**Never commit your API token to GitHub!** This project uses environment variables to keep your token secure.

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd brawl-challenge-tracker
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Get Your Brawl Stars API Token
1. Go to https://developer.brawlstars.com/
2. Log in with your Supercell ID
3. Create a new API key
4. Copy your token

### 4. Configure Environment Variables
1. Create a `.env` file in the project directory:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and replace `your_actual_token_here` with your real API token:
   ```
   BRAWLSTARS_API_TOKEN=your_real_token_here
   ```

### 5. Run the Application
```bash
python brawl_challenge_tracker.py
```

### 6. First Time Setup
- When prompted, enter a name for your account
- Enter your Brawl Stars player tag (with or without the # symbol)
- The app will create save files automatically

## Features

- 🎯 **Daily Challenges**: 3 random challenges per day with varying rarities (Rare, Epic, Legendary)
- 📆 **Weekly Challenges**: 5 larger challenges reset every week
- 🏆 **XP & Leveling**: Earn XP from completing challenges and level up
- 💰 **Coin System**: Earn coins from challenges to spend in the shop
- 🛒 **Title Shop**: Buy cosmetic titles with different rarities
- 🔄 **Reroll System**: Reroll challenges you don't like
- 💾 **Auto-Save**: All progress is saved automatically
- 📊 **Battle Tracking**: Automatically tracks your battle history via API

## Project Structure

```
brawl-challenge-tracker/
├── brawl_challenge_tracker.py  # Main application
├── requirements.txt            # Python dependencies
├── .env                        # Your API token (DO NOT COMMIT)
├── .env.example                # Example env file (safe to commit)
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
├── saves/                      # Player save data (auto-created)
└── accounts.json               # Account list (auto-created)
```

## Troubleshooting

### "BRAWL_API_TOKEN not found" error
Make sure you created the `.env` file and added your token correctly.

### API Errors
- Check that your API token is valid
- Ensure your player tag is correct
- Verify you have internet connection

### GUI Not Opening
Make sure you have Tkinter installed (comes with most Python installations).

## License

This project is for educational purposes. Brawl Stars is a trademark of Supercell.
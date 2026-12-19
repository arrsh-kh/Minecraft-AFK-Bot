# Minecraft-AFK-Bot

Setup and verification guide for **Minecraft-AFK-Bot**.

## Prerequisites

* **Git** (to clone the repository)
* **Node.js** and **npm** (to install JavaScript dependencies)
* **Python 3** (to run `check_participants.py`)

## Setup Steps

### 1. Clone the repository

```bash
git clone https://github.com/arrsh-kh/Minecraft-AFK-Bot.git
cd Minecraft-AFK-Bot

```

### 2. `config.json`

Edit `config.json`:

```json
{
  "serverHost": "SERVER_ADDRESS",
  "serverPort": SERVER_PORT,
  "botChunk": 6,
  "version": "VERSION",
  "botUsernames": [
    "bot1",
    "bot2",
    "bot3",
    "bot4"
  ],
  "discordToken": "YOUR_DISCORD_BOT_TOKEN"
}

```

### 3. Install Node.js and dependencies

Install Node.js using your platform's package manager (or `nvm`), then run `npm install` in the working directory:

```bash
# macOS (Homebrew)
brew install node

# Ubuntu / Debian (NodeSource or distro package)
sudo apt update && sudo apt install -y nodejs npm

# Windows (winget)
winget install OpenJS.NodeJS.LTS

# In the Minecraft-AFK-Bot working directory
npm install

```

### 4. Verify participants

Run the participant check script:

```bash
python check_participants.py

```

*(Use `python3 check_participants.py` if your environment maps Python 3 to `python3`.)*

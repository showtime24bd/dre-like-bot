# FREE FIRE TCP BOT - EMOTE + LEVEL UP AUTOMATION SYSTEM

A sophisticated TCP bot for Free Fire that enables automated emotes, chat interactions, squad management, **and a complete level-up automation system**.

## ⚠️ CRITICAL DISCLAIMER

**This project is for EDUCATIONAL and RESEARCH purposes ONLY.**

### 🆕 NEW: Level Up Automation System Added
This project now includes a **complete automation system** for XP farming and level tracking. Read [LEVEL_UP_SYSTEM.md](LEVEL_UP_SYSTEM.md) and [EDUCATIONAL_DISCLAIMER.md](EDUCATIONAL_DISCLAIMER.md) before use.

**⚠️ Using automation tools WILL result in permanent account bans. Use ONLY on guest/test accounts.**

The authors are not responsible for any consequences that may arise from the use of this software.

## 🚀 Features

### Original TCP Bot Features:
- **Automated Emote System**: Trigger emotes automatically for yourself and squad members
- **Chat Bot Functionality**: Respond to commands and interact with players
- **TCP Connection Management**: Direct server communication with encryption
- **Squad Management**: Join/leave squads, handle invitations
- **Real-time Message Processing**: Process and respond to live game messages
- **Protocol Buffer Support**: Full protobuf integration for Free Fire's communication protocol

### 🆕 NEW: Level Up Automation System:
- **Auto Gameplay Bot** 🎮 - Automated match playing on Android emulator for XP farming
- **XP Tracker** 📊 - Real-time player level/rank monitoring using public APIs
- **Account Manager** 👥 - Multi-account management and mass like system
- **Web Dashboard** 🌐 - Beautiful browser interface at http://localhost:5000
- **Main Launcher** 🚀 - Unified menu system for all automation tools

**See [LEVEL_UP_SYSTEM.md](LEVEL_UP_SYSTEM.md) for complete documentation.**

## 🛠️ Technical Features

- AES encryption/decryption for secure communication
- Protocol Buffer message serialization/deserialization
- TCP socket management with automatic reconnection
- Asynchronous I/O for high-performance message handling
- User authentication through Garena's OAuth system

## 📋 Requirements

- Python 3.7+
- Free Fire account credentials
- All dependencies listed in `requirements.txt`

## 📦 Installation

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/free-fire-tcp-bot-emote.git
cd free-fire-tcp-bot-emote
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Generate Protocol Buffer files:**
Make sure the `generated_proto/` directory contains the compiled Python protobuf files from the `.proto` definitions in the `proto/` directory.

## 🔧 Configuration

### Step 1: Set Your Credentials

Edit the credentials in `main.py` around line 480-481:

```python
user_credentials = ("YOUR_BOT_ID", "YOUR_PASSWORD")
```

Replace `"YOUR_BOT_ID"` and `"YOUR_PASSWORD"` with your Free Fire account credentials.

### Step 2: Run the Bot

```bash
python main.py
```

## 🎮 Commands

The bot responds to various commands in the game chat:

### Basic Commands
- `/start` - Activate emote functionality and show available commands
- `/join <teamcode>` - Join a squad using the provided code
- `leave` - Leave the current squad

### Special Commands
- `/5` - Accept squad invitations automatically
- `/s` - Quick squad functionality

### Interactive Responses
The bot automatically responds to greetings like "hi", "hello", "fen", "salam" with a friendly message.

🎥 **Watch Demo Video:** [Watch](https://youtu.be/LlrSCil3O9k)

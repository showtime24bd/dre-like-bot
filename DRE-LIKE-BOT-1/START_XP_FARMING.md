# 🎮 কিভাবে XP Farm করবেন - Complete Guide

## ⚠️ গুরুত্বপূর্ণ: দুই ধরনের Bot

### 1️⃣ TCP Bot (এখন Running - `main.py`)
- **এটা করে:** Chat, Emote, Like, Squad management
- **এটা করে না:** XP farm, gameplay automation  
- এটা game এর মধ্যে chat করতে পারে, player কে like করতে পারে

### 2️⃣ Auto Gameplay Bot (`auto_gameplay_bot.py`)
- **এটাই XP farm করে!** ✅
- Emulator এ automatic gameplay করে
- Per match 300-1500 XP দেয়

---

## 📝 XP Farming এর 2টি Method

### Method 1: Auto Gameplay Bot (Emulator Required) 🎮

**Requirements:**
- Android Emulator (BlueStacks বা LDPlayer)
- Free Fire installed in emulator
- Emulator resolution: 1280x720

**Steps:**

1. **Emulator Install করুন:**
   - BlueStacks: https://www.bluestacks.com
   - LDPlayer: https://www.ldplayer.net

2. **Emulator Setup:**
   ```
   - Open emulator
   - Settings → Advanced → Resolution: 1280x720
   - Install Free Fire from Play Store
   - Login with guest account
   ```

3. **Free Fire এ Lobby তে যান**
   - Game খুলুন
   - Main lobby screen এ থাকুন

4. **Bot Run করুন:**
   ```bash
   python auto_gameplay_bot.py
   ```

5. **Bot Setup:**
   - Mode select করুন (Training/Clash Squad/Classic)
   - কয়টা match খেলবে সেটা বলুন
   - 5 seconds পর emulator window এ focus দিন
   - Bot automatic gameplay শুরু করবে!

**XP Rates:**
- Training Mode: ~300-500 XP/match (5-8 min)
- Clash Squad: ~500-800 XP/match (8-12 min)  
- Classic Mode: ~800-1500 XP/match (15-20 min)

---

### Method 2: Player Tracking Only (No Emulator) 📊

**এই method আপনার account level up করবে না, শুধু track করবে!**

**Use Cases:**
- কোনো player এর progress monitor করা
- Level changes দেখা
- Like count track করা

**Steps:**

1. **XP Tracker Run:**
   ```bash
   python xp_tracker.py
   ```

2. **Player UID দিন:**
   - আপনার বা যেকোনো player এর UID
   - Region select করুন (BD/IND/SG)

3. **Tracking শুরু:**
   - Real-time level/rank দেখবে
   - History save হবে
   - Progress graph দেখতে পারবেন

---

## 🌐 Web Dashboard Method (Easiest!)

**Browser থেকে সব features use করুন:**

1. **Dashboard Start:**
   ```bash
   python web_dashboard.py
   ```

2. **Browser Open:**
   - Visit: http://localhost:5000
   - Beautiful UI দেখবেন

3. **Features:**
   - Player Tracker (যেকোনো player track করুন)
   - Mass Like Sender (multiple accounts থেকে like পাঠান)
   - Bot Statistics (XP farming stats দেখুন)

---

## ❓ এখন আপনি কি করতে চান?

### Option A: Emulator এ XP Farm করতে চান? 🎮
```bash
python auto_gameplay_bot.py
```
**Requirements:** BlueStacks/LDPlayer emulator installed এবং Free Fire running

### Option B: Web Dashboard দিয়ে control করতে চান? 🌐
```bash
python web_dashboard.py
```
Then visit: http://localhost:5000

### Option C: শুধু Player Track করতে চান? 📊
```bash
python xp_tracker.py
```
Enter any player UID to monitor

---

## 💡 Important Notes

### ⚠️ XP Farming Warning:
- **শুধু guest account** use করুন
- Main account use করলে **permanent ban**!
- 70-90% accounts ban হয় 1-2 weeks এ
- Educational purpose only!

### ✅ Safe Method:
- শুধু player tracking করুন (Method 2)
- এটা read-only, কোনো ban risk নেই
- যেকোনো player এর progress দেখতে পারবেন

---

## 🚀 Quick Start Commands

```bash
# Auto Gameplay (Emulator required)
python auto_gameplay_bot.py

# Web Dashboard (Browser UI)
python web_dashboard.py

# XP Tracker (Monitor only)
python xp_tracker.py

# Account Manager (Mass likes)
python account_manager.py

# Main Launcher (Menu)
python launcher.py
```

---

## 📞 যদি Emulator নাই?

**তাহলে আপনি:**
- ✅ Player tracking করতে পারবেন (xp_tracker.py)
- ✅ Web dashboard use করতে পারবেন
- ✅ Mass likes পাঠাতে পারবেন
- ❌ Auto gameplay/XP farming করতে পারবেন না

**Auto gameplay এর জন্য emulator অবশ্যই লাগবে!**

---

এখন বলুন - আপনি কি করতে চান? 🎯

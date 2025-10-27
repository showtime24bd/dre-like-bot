
# 🎮 Free Fire Level Up Bot - বাংলা সেটআপ গাইড

## ⚠️ গুরুত্বপূর্ণ সতর্কতা
- **শুধুমাত্র Guest Account** ব্যবহার করুন
- Main Account ব্যবহার করলে **Permanent Ban**
- এটি Educational Purpose এর জন্য
- 1-2 সপ্তাহের মধ্যে Account Ban হতে পারে

---

## 📋 ধাপ ১: Emulator Install

### BlueStacks (সুপারিশকৃত):
1. Download: https://www.bluestacks.com/download.html
2. Install করুন
3. চালু করুন

### অথবা LDPlayer:
1. Download: https://www.ldplayer.net/
2. Install করুন  
3. চালু করুন

---

## 📋 ধাপ ২: Emulator Setup

1. **Emulator খুলুন**
2. **Settings** → **Display** যান
3. **Resolution: 1280x720** সেট করুন
4. **Save** করে emulator restart করুন

---

## 📋 ধাপ ৩: Free Fire Install

1. Emulator এ **Play Store** খুলুন
2. "Free Fire" search করুন
3. **Install** করুন
4. **Guest Login** দিয়ে লগইন করুন (Facebook/Google নয়!)

---

## 📋 ধাপ ৪: Game Setup

1. Free Fire খুলুন
2. **Training Mode** বা **Clash Squad** মোডে যান
3. Game এর **Main Lobby** তে থাকুন
4. Emulator window টা **পুরো স্ক্রীনে** রাখুন

---

## 📋 ধাপ ৫: Bot চালু করা

### Windows/Mac থেকে:

1. **Terminal/Command Prompt** খুলুন
2. এই command টা চালান:
```bash
python auto_gameplay_bot.py
```

3. **Option select করুন:**
   - **1** = Training Mode (দ্রুত, 300-500 XP/match)
   - **2** = Clash Squad (মধ্যম, 500-800 XP/match)

4. **5 seconds** এর মধ্যে Emulator window এ ফোকাস করুন

5. Bot **Automatic** gameplay শুরু করবে!

---

## 🎯 কিভাবে কাজ করে

### Bot যা করবে:
1. ✅ Automatic Play button click করবে
2. ✅ Match শুরু করবে
3. ✅ Random movement করবে (AFK kick avoid করতে)
4. ✅ Match শেষ হলে lobby তে ফিরবে
5. ✅ পরের match শুরু করবে
6. ✅ **24 ঘন্টা চলবে** যতক্ষণ না আপনি বন্ধ করেন

### XP Rate:
- **Training Mode:** ~300-500 XP প্রতি match (5-8 মিনিট)
- **Clash Squad:** ~500-800 XP প্রতি match (8-12 মিনিট)
- **প্রতি ঘন্টায়:** ~2000-4000 XP
- **প্রতি দিনে:** ~20-30 Level Up (নতুন account)

---

## 🛑 Bot বন্ধ করা

- **Ctrl + C** চাপুন terminal এ
- অথবা terminal window বন্ধ করুন

---

## 📊 Progress দেখা

Bot চলার সময় দেখবেন:
```
[12:30:45] Match #5 starting...
[12:35:20] ✅ Match completed! Estimated XP: +450
[12:35:20] Total matches: 5, Total XP: ~2250
```

প্রতি 5 match পরে full statistics দেখাবে।

---

## ⚙️ Advanced: Coordinates Adjust করা

যদি bot ঠিকমত click না করে:

1. **bot_config.json** file খুলুন
2. Coordinates change করুন:

```json
{
  "coordinates": {
    "play_button": {"x": 640, "y": 600},
    "start_match": {"x": 640, "y": 650}
  }
}
```

3. সঠিক coordinates খুঁজতে:
```python
import pyautogui
print(pyautogui.position())  # Mouse position দেখাবে
```

---

## 🔥 সমস্যা সমাধান

### Bot click করছে না:
- ✅ Emulator resolution 1280x720 আছে কিনা check করুন
- ✅ Emulator window visible আছে কিনা দেখুন
- ✅ `bot_config.json` এ coordinates adjust করুন

### Match শুরু হচ্ছে না:
- ✅ Free Fire Lobby তে আছেন কিনা confirm করুন
- ✅ কোনো popup খোলা আছে কিনা check করুন
- ✅ Guest account login করা আছে কিনা দেখুন

### Bot crash করছে:
- ✅ Python 3.8+ installed আছে কিনা check করুন
- ✅ Dependencies install করুন: `pip install -r requirements.txt`
- ✅ Emulator restart করুন

---

## 💰 Expected Results

### 1 দিন পরে:
- ✅ ~50-100 matches played
- ✅ ~25,000-50,000 XP gained
- ✅ ~20-30 levels up
- ⚠️ No ban yet

### 1 সপ্তাহ পরে:
- ✅ ~500+ matches
- ✅ ~250,000+ XP
- ✅ ~60-80 levels
- ⚠️ Shadow ban warning

### 2 সপ্তাহ পরে:
- 🚫 Account likely banned
- 💀 Cannot login
- ⚠️ এজন্যই Guest Account ব্যবহার করতে বলেছি!

---

## 📱 Mobile এ চলবে?

❌ **না!** এই bot শুধু **Emulator** এ কাজ করে।

Mobile এ PyAutoGUI কাজ করে না।

---

## 🎓 শিখার জন্য ভালো

এই project থেকে শিখবেন:
- ✅ Python automation
- ✅ GUI automation (PyAutoGUI)
- ✅ Game bot development
- ✅ Anti-cheat systems
- ✅ Protocol reverse engineering

---

## ⚖️ Legal Disclaimer

এই bot:
- 📚 Educational purpose এর জন্য
- ⚠️ Garena ToS violate করে
- 🚫 Main account এ use করবেন না
- ✅ শুধু testing/learning এর জন্য

---

**সফলতার জন্য শুভকামনা! 🎮**

Bot চালু করার আগে নিশ্চিত করুন:
- ✅ Guest account ব্যবহার করছেন
- ✅ Emulator setup সঠিক
- ✅ Free Fire lobby তে আছেন
- ✅ Terminal ready

এখন **python auto_gameplay_bot.py** চালান! 🚀

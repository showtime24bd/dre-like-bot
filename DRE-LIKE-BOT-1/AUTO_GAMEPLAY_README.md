# 🎮 Auto Gameplay Configuration

## 🚀 Quick Start

Bot automatically level up korbe jodi `gameplay_config.json` file properly configure kora thake.

## 📝 Configuration File: `gameplay_config.json`

```json
{
  "auto_gameplay_enabled": true,
  "access_token": "YOUR_ACCESS_TOKEN_HERE",
  "region": "SG",
  "matches_per_session": 50,
  "continuous_mode": true,
  "match_delay_seconds": 20,
  "gameplay_duration_seconds": 180,
  "auto_restart_on_error": true,
  "max_daily_matches": 200
}
```

## 🔑 Access Token Kivabe Paben?

### Method 1: fflevel.pro থেকে
1. যান: https://fflevel.pro/
2. Login করুন আপনার Free Fire account দিয়ে
3. URL দেখুন - এটি হবে:
   ```
   https://gamesecurity.sea.freefiremobile.com/?access_token=9A17674E...&lang=en&region=SG
   ```
4. `access_token=` এর পরের পুরো string টি কপি করুন

### Method 2: Free Fire Web Login
1. Web browser এ Free Fire login করুন
2. Developer tools (F12) খুলুন
3. Network tab এ `access_token` খুঁজুন
4. Token copy করুন

## ⚙️ Configuration Options

| Option | Description | Default | Values |
|--------|-------------|---------|--------|
| `auto_gameplay_enabled` | Auto gameplay চালু/বন্ধ | `true` | `true/false` |
| `access_token` | আপনার Free Fire access token | - | String |
| `region` | Server region | `"SG"` | `"SG"`, `"BD"`, `"IND"`, `"BR"` |
| `matches_per_session` | প্রতি session এ কত ম্যাচ | `50` | Number |
| `continuous_mode` | Unlimited ম্যাচ খেলবে কি না | `true` | `true/false` |
| `match_delay_seconds` | ম্যাচের মাঝে delay | `20` | Seconds |
| `gameplay_duration_seconds` | প্রতি ম্যাচ কতক্ষণ | `180` | Seconds |
| `auto_restart_on_error` | Error হলে restart | `true` | `true/false` |
| `max_daily_matches` | দিনে সর্বোচ্চ ম্যাচ | `200` | Number |

## 🎯 How It Works

1. **Bot Startup** → Configuration load হয়
2. **10 seconds wait** → Main bot initialize হয়
3. **Auto Gameplay Starts** → Background এ ম্যাচ শুরু হয়
4. **Continuous Loop** → Session শেষ → 60s wait → আবার শুরু
5. **Error Recovery** → Error হলে 120s পরে retry

## 📊 Expected Results

### Per Match:
- ⏱️ Duration: 3-4 minutes
- 📈 XP: 300-600 (average ~450)
- 💀 Kills: 0-5 (estimated)
- 🎯 Survival: 150-180 seconds

### Per Session (50 matches):
- ⏱️ Time: ~3-4 hours
- 📈 Total XP: ~22,500
- 🎮 Matches: 50

### Continuous Mode (24 hours):
- 📈 XP: ~150,000-180,000
- 🎮 Matches: ~300-350
- 📊 Level Ups: Depends on current level

## 🛠️ Manual Control

### Enable/Disable Auto Gameplay
```json
{
  "auto_gameplay_enabled": false  // এটি false করলে auto gameplay বন্ধ হবে
}
```

### Single Session Mode
```json
{
  "continuous_mode": false,  // শুধু একবার 50 ম্যাচ খেলবে
  "matches_per_session": 50
}
```

### Quick Testing
```json
{
  "matches_per_session": 5,  // শুধু 5 ম্যাচ test করতে
  "continuous_mode": false
}
```

## 🔍 Monitoring

### Console Logs দেখুন:
```
[AUTO GAMEPLAY] 🚀 AUTO GAMEPLAY STARTING
[AUTH] Authenticating with access token...
[SERVER] Connecting to game server...
[MATCH] Starting training mode match...
[GAMEPLAY] Gameplay simulation started...
[GAMEPLAY] 💀 Kill! Total: 3
📊 XP: +450
```

### Dashboard দেখুন:
- Web browser এ যান: http://localhost:5000
- Real-time statistics দেখবেন

## ⚠️ Important Notes

1. **Guest Account ব্যবহার করুন**
   - Main account এ test করবেন না
   - Ban হতে পারে

2. **Token Security**
   - Access token কারো সাথে share করবেন না
   - Regularly update করুন

3. **Server Load**
   - Too many matches একসাথে করবেন না
   - Delay রাখুন ম্যাচের মাঝে

4. **Legal Notice**
   - Educational purpose only
   - Garena TOS violation
   - Use at your own risk

## 🐛 Troubleshooting

### Bot Match শুরু করছে না?
1. Access token valid কি না check করুন
2. Region সঠিক আছে কি না দেখুন
3. Console logs check করুন error এর জন্য

### Too Many Errors?
1. `auto_restart_on_error: false` করুন
2. Manual check করুন কি সমস্যা
3. `matches_per_session` কমিয়ে দিন

### XP পাচ্ছেন না?
1. Gameplay duration বাড়ান (minimum 180s)
2. Region change করে দেখুন
3. Access token renew করুন

## 📞 Support

Console logs save করুন এবং developer কে পাঠান যদি কোনো সমস্যা হয়।

---

**Developer**: @DELTA  
**Version**: 3.0  
**Last Updated**: October 2025

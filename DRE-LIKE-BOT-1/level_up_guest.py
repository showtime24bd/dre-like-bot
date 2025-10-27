
#!/usr/bin/env python3
"""
Level Up Specific Guest Account
এই স্ক্রিপ্ট দিয়ে একটা নির্দিষ্ট গেস্ট অ্যাকাউন্ট লেভেল আপ করতে পারবেন
"""

import asyncio
import time
from datetime import datetime
from auto_gameplay_bot import FFAutoGameplayBot
from xp_tracker import FFXPTracker

# ===== এখানে আপনার গেস্ট অ্যাকাউন্টের তথ্য দিন =====
GUEST_ACCOUNT_UID = "আপনার_গেস্ট_UID"  # যেমন: "4245009999"
GUEST_REGION = "BD"  # আপনার রিজিয়ন: BD, IND, SG, ইত্যাদি

# ===== XP ফার্মিং সেটিংস =====
GAME_MODE = "training"  # "training" অথবা "clash_squad"
TARGET_MATCHES = 50  # কতগুলো ম্যাচ খেলতে চান

async def track_progress():
    """XP ট্র্যাক করুন এবং প্রগতি দেখান"""
    tracker = FFXPTracker()
    
    print("\n📊 শুরুর স্ট্যাটাস চেক করা হচ্ছে...")
    initial_data = await tracker.get_player_info(GUEST_ACCOUNT_UID, GUEST_REGION.lower())
    
    if initial_data:
        print(f"✅ Player: {initial_data['nickname']}")
        print(f"📈 Current Level: {initial_data['level']}")
        print(f"💖 Current Likes: {initial_data['likes']}")
        print(f"🏆 Rank: {initial_data.get('rank', 'Unranked')}")
        return initial_data
    else:
        print("❌ গেস্ট অ্যাকাউন্ট খুঁজে পাওয়া যায়নি!")
        print("⚠️ UID এবং Region চেক করুন")
        return None

def main():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║     GUEST ACCOUNT LEVEL UP AUTOMATION                     ║
    ║                                                           ║
    ║     ⚠️  শুধুমাত্র গেস্ট অ্যাকাউন্টে ব্যবহার করুন        ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    print(f"\n🎮 Target Account: {GUEST_ACCOUNT_UID}")
    print(f"🌍 Region: {GUEST_REGION}")
    print(f"🎯 Game Mode: {GAME_MODE}")
    print(f"🎮 Target Matches: {TARGET_MATCHES}")
    
    # প্রগতি ট্র্যাক করুন
    initial = asyncio.run(track_progress())
    if not initial:
        return
    
    print("\n" + "="*60)
    print("⚠️  SETUP INSTRUCTIONS:")
    print("="*60)
    print("1. ✅ Android Emulator খুলুন (BlueStacks/LDPlayer)")
    print("2. ✅ Resolution: 1280x720 সেট করুন")
    print("3. ✅ Free Fire তে গেস্ট অ্যাকাউন্টে লগইন করুন")
    print(f"4. ✅ UID {GUEST_ACCOUNT_UID} চেক করুন")
    print("5. ✅ Lobby তে থাকুন")
    print("6. ✅ Emulator window visible রাখুন")
    print("="*60)
    
    input("\n⏳ সব ঠিক থাকলে Enter চাপুন...")
    
    print("\n🚀 Bot শুরু হচ্ছে...")
    print("⏱️  5 সেকেন্ডে emulator window-তে ক্লিক করুন!")
    
    for i in range(5, 0, -1):
        print(f"   {i}...", end='', flush=True)
        time.sleep(1)
    print("\n")
    
    # Bot শুরু করুন
    bot = FFAutoGameplayBot()
    
    # শুধুমাত্র নির্দিষ্ট সংখ্যক ম্যাচের জন্য
    bot.config['match_duration'] = 240  # 4 মিনিট প্রতি ম্যাচ
    bot.config['lobby_wait'] = 15
    
    print(f"🎮 শুরু করা হচ্ছে {TARGET_MATCHES} ম্যাচের জন্য...")
    print(f"⏱️ আনুমানিক সময়: {(TARGET_MATCHES * 5) / 60:.1f} ঘন্টা")
    print("🛑 বন্ধ করতে Ctrl+C চাপুন\n")
    
    # Custom farming function with match limit
    bot.is_running = True
    bot.stats["start_time"] = datetime.now()
    
    try:
        for match_num in range(1, TARGET_MATCHES + 1):
            print(f"\n🎮 Match #{match_num}/{TARGET_MATCHES} শুরু হচ্ছে...")
            
            success = bot.play_single_match(GAME_MODE)
            
            if not success:
                print("⚠️ Error হয়েছে, retry করা হচ্ছে...")
                time.sleep(30)
                continue
            
            # প্রতি 5 ম্যাচে প্রগতি দেখান
            if match_num % 5 == 0:
                bot.show_live_stats()
                
                # XP ট্র্যাক করুন
                print("\n📊 Real-time প্রগতি চেক করা হচ্ছে...")
                current = asyncio.run(track_progress())
                if current and initial:
                    level_gain = current['level'] - initial['level']
                    like_gain = current['likes'] - initial['likes']
                    print(f"📈 Level বৃদ্ধি: +{level_gain}")
                    print(f"💖 Like বৃদ্ধি: +{like_gain}")
            
            # পরের ম্যাচের আগে অপেক্ষা
            if match_num < TARGET_MATCHES:
                wait_time = bot.config['lobby_wait']
                print(f"⏳ {wait_time} সেকেন্ড অপেক্ষা করা হচ্ছে...")
                time.sleep(wait_time)
        
        print("\n✅ সব ম্যাচ শেষ!")
        
    except KeyboardInterrupt:
        print("\n🛑 ব্যবহারকারী বন্ধ করেছেন!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        bot.stop_farming()
        
        # ফাইনাল প্রগতি দেখান
        print("\n" + "="*60)
        print("📊 FINAL PROGRESS REPORT")
        print("="*60)
        
        final = asyncio.run(track_progress())
        if final and initial:
            print(f"\n🎯 শুরুর Level: {initial['level']}")
            print(f"🎯 শেষের Level: {final['level']}")
            print(f"📈 Total Level বৃদ্ধি: +{final['level'] - initial['level']}")
            print(f"\n💖 শুরুর Likes: {initial['likes']}")
            print(f"💖 শেষের Likes: {final['likes']}")
            print(f"📈 Total Like বৃদ্ধি: +{final['likes'] - initial['likes']}")
            print(f"\n🎮 Matches Played: {bot.stats['matches_played']}")
            print(f"📊 Estimated XP Gained: ~{bot.stats['estimated_xp']}")
        
        print("\n✅ প্রগতি সম্পন্ন!")
        print("📸 এখন মেইন অ্যাকাউন্টে প্রমাণ দিতে পারবেন!")

if __name__ == "__main__":
    main()

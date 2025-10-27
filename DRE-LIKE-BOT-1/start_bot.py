
#!/usr/bin/env python3
"""
Free Fire Level Up Bot - Quick Start
Bangla Instructions সহ সহজ launcher
"""

import os
import sys
import time

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║         🎮 FREE FIRE LEVEL UP BOT                         ║
    ║                                                           ║
    ║         Auto Gameplay Bot - 24/7 Unlimited                ║
    ╚═══════════════════════════════════════════════════════════╝
    """)

def check_setup():
    print("\n📋 Setup Checklist:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    checks = [
        ("1. Emulator (BlueStacks/LDPlayer) installed?", "emulator"),
        ("2. Emulator resolution 1280x720?", "resolution"),
        ("3. Free Fire installed in emulator?", "freefire"),
        ("4. Guest account login করেছেন?", "guest"),
        ("5. Free Fire lobby তে আছেন?", "lobby"),
        ("6. Emulator window visible?", "visible")
    ]
    
    all_ready = True
    for check, key in checks:
        answer = input(f"\n{check} (y/n): ").lower().strip()
        if answer != 'y':
            all_ready = False
            print(f"   ❌ আগে {check} complete করুন!")
    
    return all_ready

def main():
    clear_screen()
    print_banner()
    
    print("\n⚠️  IMPORTANT WARNING:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("🚫 শুধুমাত্র GUEST ACCOUNT ব্যবহার করুন!")
    print("🚫 Main Account ব্যবহার করলে PERMANENT BAN!")
    print("📚 Educational Purpose ONLY!")
    print("⏱️  Account 1-2 সপ্তাহে Ban হতে পারে!")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    proceed = input("\nএগিয়ে যেতে চান? (yes/no): ").lower().strip()
    if proceed != 'yes':
        print("\n👋 Cancelled!")
        return
    
    clear_screen()
    print_banner()
    
    if not check_setup():
        print("\n❌ Setup incomplete! আগে setup complete করুন।")
        print("\n📖 Setup guide: SETUP_BANGLA.md পড়ুন")
        return
    
    clear_screen()
    print_banner()
    
    print("\n🎮 Game Mode Select করুন:")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("1. Training Mode    (~300-500 XP/match, 5-8 min)")
    print("2. Clash Squad      (~500-800 XP/match, 8-12 min)")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    mode = input("\nMode select করুন (1/2) [default: 1]: ").strip() or "1"
    
    print("\n✅ Bot শুরু হচ্ছে...")
    print("\n⏳ 5 seconds এ emulator window এ click করুন!")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    for i in range(5, 0, -1):
        print(f"   {i}...", end='', flush=True)
        time.sleep(1)
    print("\n")
    
    # Import and run the bot
    try:
        from auto_gameplay_bot import FFAutoGameplayBot
        
        bot = FFAutoGameplayBot()
        selected_mode = "training" if mode == "1" else "clash_squad"
        
        print(f"\n🚀 Starting UNLIMITED 24/7 mode: {selected_mode}")
        print("📊 Statistics প্রতি 5 match এ দেখাবে")
        print("🛑 বন্ধ করতে Ctrl+C চাপুন\n")
        
        bot.start_unlimited_farming(selected_mode)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Bot stopped by user!")
    except ImportError as e:
        print(f"\n❌ Error: {e}")
        print("\nDependencies install করুন:")
        print("   pip install -r requirements.txt")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nSetup guide দেখুন: SETUP_BANGLA.md")

if __name__ == "__main__":
    main()

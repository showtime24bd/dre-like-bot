#!/usr/bin/env python3
"""
Free Fire Automation System - Main Launcher
Educational Purpose Only - Read EDUCATIONAL_DISCLAIMER.md before use
"""

import os
import sys
import subprocess

def print_banner():
    banner = """
    ╔═══════════════════════════════════════════════════════════════════╗
    ║                                                                   ║
    ║     FREE FIRE AUTOMATION SYSTEM - EDUCATIONAL VERSION             ║
    ║                                                                   ║
    ║     ⚠️  WARNING: FOR EDUCATIONAL/RESEARCH PURPOSES ONLY ⚠️         ║
    ║                                                                   ║
    ║     - Violates Garena Terms of Service                           ║
    ║     - Risk of permanent account ban                              ║
    ║     - Use ONLY on guest/test accounts                            ║
    ║                                                                   ║
    ╚═══════════════════════════════════════════════════════════════════╝
    """
    print(banner)

def show_menu():
    menu = """
    📋 MAIN MENU - Select a Tool:
    
    1. 🎮 Auto Gameplay Bot (Emulator Automation)
       - Automatically play matches for XP farming
       - Requires Android emulator (BlueStacks/LDPlayer)
       
    2. 📊 XP Tracker (Real-time Monitoring)
       - Track player level, rank, and statistics
       - Monitor progress over time
       - Uses public Free Fire APIs
       
    3. 👥 Account Manager (Multi-Account Control)
       - Manage multiple guest accounts
       - Mass like sender
       - Account verification
       
    4. 🌐 Web Dashboard (Browser Interface)
       - Visual dashboard at http://localhost:5000
       - All features in one place
       - Real-time stats and monitoring
       
    5. 📚 View Educational Disclaimer
       - Read important warnings and guidelines
       - Understand risks and responsibilities
       
    6. ℹ️  System Information
       - View installed components
       - Check configuration
       
    0. ❌ Exit
    """
    print(menu)

def check_disclaimer_accepted():
    """Check if user has accepted disclaimer"""
    disclaimer_file = ".disclaimer_accepted"
    
    if os.path.exists(disclaimer_file):
        return True
    
    print("\n" + "="*70)
    print("⚠️  FIRST TIME SETUP - PLEASE READ DISCLAIMER")
    print("="*70)
    
    print("\nYou MUST read and accept the Educational Disclaimer before using this system.")
    print("\nKey points:")
    print("  - This software is for EDUCATIONAL purposes only")
    print("  - Use ONLY on guest/test accounts, NEVER on main accounts")
    print("  - Violates Garena TOS - Risk of permanent ban")
    print("  - Developers not liable for any consequences")
    
    choice = input("\nHave you read EDUCATIONAL_DISCLAIMER.md? (yes/no): ").strip().lower()
    
    if choice in ['yes', 'y']:
        accept = input("\nDo you accept the terms and understand the risks? (yes/no): ").strip().lower()
        if accept in ['yes', 'y']:
            with open(disclaimer_file, 'w') as f:
                f.write("Disclaimer accepted on: " + str(subprocess.check_output(['date']).decode()))
            print("\n✅ Disclaimer accepted. Proceeding to main menu...\n")
            return True
    
    print("\n❌ You must accept the disclaimer to use this system.")
    print("Please read EDUCATIONAL_DISCLAIMER.md first.")
    sys.exit(0)

def launch_tool(choice):
    """Launch selected tool"""
    tools = {
        '1': ('auto_gameplay_bot.py', 'Auto Gameplay Bot'),
        '2': ('xp_tracker.py', 'XP Tracker'),
        '3': ('account_manager.py', 'Account Manager'),
        '4': ('web_dashboard.py', 'Web Dashboard')
    }
    
    if choice in tools:
        script, name = tools[choice]
        print(f"\n🚀 Launching {name}...")
        print("="*70)
        
        if not os.path.exists(script):
            print(f"\n❌ Error: {script} not found")
            input("\nPress Enter to return to main menu...")
            return
        
        try:
            result = subprocess.run([sys.executable, script], check=False)
            if result.returncode != 0:
                print(f"\n⚠️ {name} exited with code {result.returncode}")
        except KeyboardInterrupt:
            print(f"\n\n✅ {name} stopped by user")
        except Exception as e:
            print(f"\n❌ Error launching {name}: {e}")
        
        input("\nPress Enter to return to main menu...")

def view_disclaimer():
    """View disclaimer file"""
    try:
        with open('EDUCATIONAL_DISCLAIMER.md', 'r') as f:
            content = f.read()
            print("\n" + "="*70)
            print(content)
            print("="*70)
    except FileNotFoundError:
        print("\n❌ EDUCATIONAL_DISCLAIMER.md not found")
    
    input("\nPress Enter to return to main menu...")

def show_system_info():
    """Show system information"""
    print("\n" + "="*70)
    print("📊 SYSTEM INFORMATION")
    print("="*70)
    
    print(f"\nPython Version: {sys.version}")
    print(f"Python Executable: {sys.executable}")
    print(f"Working Directory: {os.getcwd()}")
    
    print("\n📁 Installed Components:")
    components = [
        'auto_gameplay_bot.py',
        'xp_tracker.py',
        'account_manager.py',
        'web_dashboard.py',
        'like_utils.py',
        'network_utils.py',
        'main.py'
    ]
    
    for comp in components:
        status = "✅" if os.path.exists(comp) else "❌"
        print(f"  {status} {comp}")
    
    print("\n📦 Configuration Files:")
    configs = [
        'bot_config.json',
        'guest_accounts.json',
        'xp_history.json',
        'bot_stats.json'
    ]
    
    for config in configs:
        if os.path.exists(config):
            size = os.path.getsize(config)
            print(f"  ✅ {config} ({size} bytes)")
        else:
            print(f"  ⚪ {config} (not created yet)")
    
    print("\n📚 Documentation:")
    docs = ['EDUCATIONAL_DISCLAIMER.md', 'README.md', 'replit.md']
    for doc in docs:
        status = "✅" if os.path.exists(doc) else "❌"
        print(f"  {status} {doc}")
    
    print("="*70)
    input("\nPress Enter to return to main menu...")

def main():
    """Main launcher function"""
    os.system('clear' if os.name == 'posix' else 'cls')
    
    print_banner()
    
    if not check_disclaimer_accepted():
        return
    
    while True:
        os.system('clear' if os.name == 'posix' else 'cls')
        print_banner()
        show_menu()
        
        choice = input("Select option (0-6): ").strip()
        
        if choice == '0':
            print("\n👋 Thank you for using Free Fire Automation System")
            print("Remember: Use responsibly and ethically!")
            sys.exit(0)
        
        elif choice in ['1', '2', '3', '4']:
            launch_tool(choice)
        
        elif choice == '5':
            view_disclaimer()
        
        elif choice == '6':
            show_system_info()
        
        else:
            print("\n❌ Invalid option. Please select 0-6.")
            input("Press Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)

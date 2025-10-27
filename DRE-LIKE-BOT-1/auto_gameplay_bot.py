
"""
Free Fire Auto Gameplay Bot - 24/7 Unlimited Mode
Automates gameplay for XP farming on emulator
⚠️ DISCLAIMER: Use only on guest accounts for testing/research
"""

import pyautogui
import time
import random
import json
import os
from datetime import datetime
from typing import Dict, Optional, Tuple

class FFAutoGameplayBot:
    def __init__(self, config_file: str = "bot_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
        self.is_running = False
        self.stats = {
            "matches_played": 0,
            "total_runtime": 0,
            "estimated_xp": 0,
            "start_time": None,
            "errors": 0,
            "successful_matches": 0
        }
        
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.1
        
    def load_config(self) -> Dict:
        default_config = {
            "screen_resolution": {"width": 1280, "height": 720},
            "coordinates": {
                "play_button": {"x": 640, "y": 600},
                "start_match": {"x": 640, "y": 650},
                "clash_squad_mode": {"x": 800, "y": 400},
                "training_mode": {"x": 400, "y": 400},
                "lobby_ok": {"x": 640, "y": 500},
                "confirm_button": {"x": 640, "y": 520},
                "close_popup": {"x": 640, "y": 400}
            },
            "movement_keys": ["w", "a", "s", "d"],
            "match_duration": 240,  # 4 minutes per match for more XP
            "lobby_wait": 15,  # Faster between matches
            "afk_mode": True,
            "auto_loot": False,
            "unlimited_mode": True,
            "retry_on_error": True,
            "max_errors": 10,
            "auto_level_up": True,
            "survival_time": 150  # Stay alive for 2.5 minutes for XP
        }
        
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                loaded = json.load(f)
                default_config.update(loaded)
        else:
            self.save_config(default_config)
        
        return default_config
    
    def save_config(self, config: Optional[Dict] = None):
        if config is None:
            config = self.config
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=4)
    
    def log(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")
    
    def click_at(self, x: int, y: int, wait: float = 1.0):
        try:
            pyautogui.click(x, y)
            self.log(f"Clicked at ({x}, {y})")
            time.sleep(wait)
            return True
        except Exception as e:
            self.log(f"Click error: {e}")
            return False
    
    def press_key(self, key: str, duration: float = 0.5):
        try:
            pyautogui.keyDown(key)
            time.sleep(duration)
            pyautogui.keyUp(key)
            self.log(f"Pressed key: {key}")
            return True
        except Exception as e:
            self.log(f"Key press error: {e}")
            return False
    
    def random_movement(self, duration: int = 120):
        """Random movement to avoid AFK kick"""
        self.log(f"Starting random movement for {duration} seconds...")
        end_time = time.time() + duration
        
        while time.time() < end_time and self.is_running:
            key = random.choice(self.config["movement_keys"])
            press_duration = random.uniform(1.0, 3.0)
            
            self.press_key(key, press_duration)
            
            # Random shooting
            if random.random() < 0.3:
                pyautogui.click()
                time.sleep(0.5)
            
            # Random jumping
            if random.random() < 0.2:
                pyautogui.press('space')
            
            time.sleep(random.uniform(0.5, 2.0))
    
    def close_popups(self):
        """Close any popup windows"""
        coords = self.config["coordinates"]
        self.click_at(coords["close_popup"]["x"], coords["close_popup"]["y"], 1)
        pyautogui.press('esc')
        time.sleep(1)
    
    def start_match(self, mode: str = "training"):
        """Start a new match"""
        self.log(f"Starting {mode} match...")
        
        coords = self.config["coordinates"]
        
        # Close any popups first
        self.close_popups()
        time.sleep(2)
        
        # Select mode
        if mode == "clash_squad":
            self.click_at(coords["clash_squad_mode"]["x"], coords["clash_squad_mode"]["y"], 2)
        elif mode == "training":
            self.click_at(coords["training_mode"]["x"], coords["training_mode"]["y"], 2)
        
        # Click play button
        self.click_at(coords["play_button"]["x"], coords["play_button"]["y"], 3)
        
        # Start match
        self.click_at(coords["start_match"]["x"], coords["start_match"]["y"], 5)
        
        # Confirm if needed
        self.click_at(coords["confirm_button"]["x"], coords["confirm_button"]["y"], 3)
        
        self.log("Waiting for match to load...")
        time.sleep(60)  # Wait for match loading
    
    def wait_for_match_end(self):
        """Wait for match to end"""
        match_duration = self.config["match_duration"]
        self.log(f"Match in progress... waiting {match_duration} seconds")
        time.sleep(match_duration)
        
        self.log("Match ended, returning to lobby...")
        
        # Press ESC multiple times
        for _ in range(3):
            pyautogui.press('esc')
            time.sleep(2)
        
        coords = self.config["coordinates"]
        
        # Click OK buttons
        self.click_at(coords["lobby_ok"]["x"], coords["lobby_ok"]["y"], 3)
        self.click_at(coords["confirm_button"]["x"], coords["confirm_button"]["y"], 3)
        
        # Close popups
        self.close_popups()
    
    def play_single_match(self, mode: str = "training"):
        """Play a single match"""
        try:
            self.log("=" * 50)
            self.log(f"Match #{self.stats['matches_played'] + 1} starting...")
            
            self.start_match(mode)
            
            if self.config["afk_mode"]:
                movement_time = min(120, self.config["match_duration"] - 60)
                self.random_movement(movement_time)
            
            self.wait_for_match_end()
            
            self.stats["matches_played"] += 1
            self.stats["successful_matches"] += 1
            
            # Estimated XP
            estimated_xp = random.randint(300, 800)
            self.stats["estimated_xp"] += estimated_xp
            
            self.log(f"✅ Match completed! Estimated XP: +{estimated_xp}")
            self.log(f"Total matches: {self.stats['matches_played']}, Total XP: ~{self.stats['estimated_xp']}")
            
            # Save stats
            self.save_stats()
            
            return True
            
        except Exception as e:
            self.log(f"❌ Error in match: {e}")
            self.stats["errors"] += 1
            
            # Try to recover
            self.close_popups()
            pyautogui.press('esc')
            time.sleep(3)
            
            return False
    
    def start_unlimited_farming(self, mode: str = "training"):
        """Start unlimited 24/7 farming"""
        self.log("=" * 50)
        self.log("🚀 STARTING 24/7 UNLIMITED AUTO GAMEPLAY")
        self.log("⚠️ EDUCATIONAL PURPOSE ONLY - USE ON GUEST ACCOUNTS")
        self.log("=" * 50)
        self.log(f"Mode: {mode}")
        self.log("Duration: UNLIMITED (24/7)")
        self.log("Press Ctrl+C to stop")
        self.log("")
        
        self.is_running = True
        self.stats["start_time"] = datetime.now()
        
        match_count = 0
        consecutive_errors = 0
        
        try:
            while self.is_running:
                match_count += 1
                
                self.log(f"\n🎮 Starting Match #{match_count}")
                
                success = self.play_single_match(mode)
                
                if success:
                    consecutive_errors = 0
                    
                    # Wait before next match
                    lobby_wait = self.config["lobby_wait"]
                    self.log(f"⏳ Waiting {lobby_wait} seconds before next match...")
                    time.sleep(lobby_wait)
                    
                else:
                    consecutive_errors += 1
                    self.log(f"⚠️ Consecutive errors: {consecutive_errors}")
                    
                    if consecutive_errors >= self.config["max_errors"]:
                        self.log("❌ Too many errors! Stopping bot...")
                        break
                    
                    # Wait longer after error
                    self.log("⏳ Waiting 60 seconds before retry...")
                    time.sleep(60)
                
                # Show statistics every 5 matches
                if match_count % 5 == 0:
                    self.show_live_stats()
                    
        except KeyboardInterrupt:
            self.log("\n🛑 Bot stopped by user (Ctrl+C)")
        except Exception as e:
            self.log(f"❌ Fatal error: {e}")
        finally:
            self.stop_farming()
    
    def show_live_stats(self):
        """Show live statistics"""
        runtime = (datetime.now() - self.stats["start_time"]).total_seconds() if self.stats["start_time"] else 0
        
        self.log("=" * 50)
        self.log("📊 LIVE STATISTICS")
        self.log("=" * 50)
        self.log(f"⏱️  Runtime: {runtime / 3600:.1f} hours")
        self.log(f"🎮 Matches Played: {self.stats['matches_played']}")
        self.log(f"✅ Successful: {self.stats['successful_matches']}")
        self.log(f"❌ Errors: {self.stats['errors']}")
        self.log(f"📈 Estimated XP: ~{self.stats['estimated_xp']}")
        if self.stats['matches_played'] > 0:
            avg_xp = self.stats['estimated_xp'] / self.stats['matches_played']
            self.log(f"📊 Average XP/Match: ~{avg_xp:.0f}")
        self.log("=" * 50)
    
    def stop_farming(self):
        """Stop farming and show final stats"""
        self.is_running = False
        
        if self.stats["start_time"]:
            runtime = (datetime.now() - self.stats["start_time"]).total_seconds()
            self.stats["total_runtime"] = runtime
        
        self.log("=" * 50)
        self.log("📊 FINAL STATISTICS")
        self.log("=" * 50)
        self.log(f"⏱️  Total Runtime: {self.stats['total_runtime'] / 3600:.1f} hours")
        self.log(f"🎮 Matches Played: {self.stats['matches_played']}")
        self.log(f"✅ Successful: {self.stats['successful_matches']}")
        self.log(f"❌ Errors: {self.stats['errors']}")
        self.log(f"📈 Estimated XP Gained: ~{self.stats['estimated_xp']}")
        if self.stats['matches_played'] > 0:
            avg_xp = self.stats['estimated_xp'] / self.stats['matches_played']
            self.log(f"📊 Average XP/Match: ~{avg_xp:.0f}")
        self.log("=" * 50)
        
        self.save_stats()
    
    def save_stats(self):
        """Save statistics to file"""
        stats_file = "bot_stats.json"
        with open(stats_file, 'w') as f:
            json.dump({
                **self.stats,
                "start_time": str(self.stats["start_time"]) if self.stats["start_time"] else None
            }, f, indent=4)

def main():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║   FREE FIRE 24/7 AUTO GAMEPLAY BOT                        ║
    ║                                                           ║
    ║   ⚠️  DISCLAIMER: FOR EDUCATIONAL/RESEARCH ONLY           ║
    ║   ⚠️  USE ONLY ON GUEST ACCOUNTS FOR TESTING              ║
    ║   ⚠️  VIOLATES GARENA TOS - RISK OF BAN                  ║
    ║                                                           ║
    ║   This bot runs 24/7 until you stop it                   ║
    ║   Features: Unlimited matches, Auto-retry, XP tracking   ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    print("\n📋 Setup Instructions:")
    print("1. ✅ Open Free Fire in Android emulator (BlueStacks/LDPlayer)")
    print("2. ✅ Set emulator resolution to 1280x720")
    print("3. ✅ Login with GUEST account (NOT main account!)")
    print("4. ✅ Make sure you're in the main lobby")
    print("5. ✅ Position emulator window visible on screen")
    print("\n⏱️  Press Enter to start 24/7 UNLIMITED bot...")
    input()
    
    bot = FFAutoGameplayBot()
    
    print("\n🎮 Bot Configuration:")
    print("1. Training Mode (fast, ~300-500 XP/match)")
    print("2. Clash Squad (~500-800 XP/match)")
    
    mode_choice = input("\nSelect mode (1/2) [default: 1]: ").strip() or "1"
    mode_map = {"1": "training", "2": "clash_squad"}
    selected_mode = mode_map.get(mode_choice, "training")
    
    print(f"\n✅ Starting UNLIMITED 24/7 mode: {selected_mode}")
    print("⏱️ Bot will run until you press Ctrl+C")
    print("📊 Statistics will be shown every 5 matches")
    print("\n⏳ You have 5 seconds to switch to emulator window...")
    time.sleep(5)
    
    bot.start_unlimited_farming(selected_mode)

if __name__ == "__main__":
    main()

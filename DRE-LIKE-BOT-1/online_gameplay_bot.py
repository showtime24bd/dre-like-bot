
#!/usr/bin/env python3
"""
Free Fire Online Gameplay Bot - No Emulator Required
সরাসরি TCP connection দিয়ে ম্যাচ খেলবে
"""

import asyncio
import random
import time
from datetime import datetime
from typing import Dict, Optional
from network_utils import (
    GeneRaTePk, EnC_Uid, CrEaTe_ProTo, DecodE_HeX
)

class OnlineGameplayBot:
    def __init__(self, key: bytes, iv: bytes):
        self.key = key
        self.iv = iv
        self.is_playing = False
        self.session_writer = None
        self.chat_writer = None
        self.stats = {
            "matches_played": 0,
            "total_xp": 0,
            "start_time": None
        }
        
    async def start_training_match(self, session_writer, chat_writer):
        """Training mode ম্যাচ শুরু করুন"""
        self.session_writer = session_writer
        self.chat_writer = chat_writer
        
        print("[MATCH] Training mode ম্যাচ শুরু হচ্ছে...")
        
        try:
            # Training mode select packet
            fields = {
                1: 0,  # Training mode
                2: 1,  # Solo
                3: int(time.time())
            }
            
            pk = (await CrEaTe_ProTo(fields)).hex()
            pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
            packet = await GeneRaTePk(pk, "2001", self.key, self.iv)
            
            if session_writer and not session_writer.is_closing():
                session_writer.write(packet)
                await session_writer.drain()
                print("[MATCH] ম্যাচ স্টার্ট প্যাকেট পাঠানো হয়েছে")
            else:
                print("[ERROR] Session writer not available!")
                return False
            
            print("[MATCH] ম্যাচমেকিং শুরু হয়েছে...")
            await asyncio.sleep(15)  # Wait for matchmaking and loading
            
            return True
        except Exception as e:
            print(f"[ERROR] Match start error: {e}")
            return False
    
    async def simulate_gameplay(self, duration: int = 180):
        """গেমপ্লে সিমুলেট করুন (movement, shooting প্যাকেট পাঠান)"""
        print(f"[GAMEPLAY] {duration} সেকেন্ডের জন্য গেমপ্লে শুরু...")
        
        if not self.session_writer:
            print("[ERROR] Session writer not initialized for gameplay!")
            return
        
        end_time = time.time() + duration
        action_count = 0
        packet_sent_count = 0
        
        while time.time() < end_time and self.is_playing:
            # Random gameplay actions
            action = random.choice([
                "move", "shoot", "jump", "move", "move"  # More movement
            ])
            
            # Movement packet
            if action == "move":
                position = {
                    1: random.uniform(-100, 100),  # X position
                    2: random.uniform(-100, 100),  # Z position
                    3: random.uniform(0, 50)       # Y position (height)
                }
                if await self.send_movement_packet(position):
                    packet_sent_count += 1
            
            # Shooting packet
            elif action == "shoot":
                if await self.send_shoot_packet():
                    packet_sent_count += 1
            
            # Jump packet
            elif action == "jump":
                if await self.send_jump_packet():
                    packet_sent_count += 1
            
            action_count += 1
            
            # Random delay between actions
            await asyncio.sleep(random.uniform(1.0, 3.0))
            
            # Progress update every 30 seconds
            if action_count % 15 == 0:
                elapsed = int(time.time() - (end_time - duration))
                remaining = int(end_time - time.time())
                print(f"[GAMEPLAY] অগ্রগতি: {elapsed}s / {duration}s (বাকি: {remaining}s) | প্যাকেট: {packet_sent_count}")
        
        print(f"[GAMEPLAY] {action_count} টি action সম্পন্ন হয়েছে | {packet_sent_count} প্যাকেট পাঠানো হয়েছে")
    
    async def send_movement_packet(self, position: Dict):
        """Player movement packet পাঠান"""
        try:
            # Simplified movement packet structure
            fields = {
                1: int(position[1] * 100),  # X
                2: int(position[3] * 100),  # Y
                3: int(position[2] * 100),  # Z
                4: int(time.time() * 1000)  # Timestamp
            }
            
            pk = (await CrEaTe_ProTo(fields)).hex()
            pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
            packet = await GeneRaTePk(pk, "3001", self.key, self.iv)
            
            if self.session_writer and not self.session_writer.is_closing():
                self.session_writer.write(packet)
                await self.session_writer.drain()
                return True
        except Exception as e:
            print(f"[ERROR] Movement packet error: {e}")
        return False
    
    async def send_shoot_packet(self):
        """Shooting packet পাঠান"""
        try:
            # Simplified shoot packet
            fields = {
                1: 1,  # Shoot action
                2: int(time.time() * 1000),  # Timestamp
                3: random.randint(1, 10)  # Weapon ID
            }
            
            pk = (await CrEaTe_ProTo(fields)).hex()
            pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
            packet = await GeneRaTePk(pk, "3002", self.key, self.iv)
            
            if self.session_writer and not self.session_writer.is_closing():
                self.session_writer.write(packet)
                await self.session_writer.drain()
                return True
        except Exception as e:
            print(f"[ERROR] Shoot packet error: {e}")
        return False
    
    async def send_jump_packet(self):
        """Jump packet পাঠান"""
        try:
            # Simplified jump packet
            fields = {
                1: 1,  # Jump action
                2: int(time.time() * 1000)  # Timestamp
            }
            
            pk = (await CrEaTe_ProTo(fields)).hex()
            pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
            packet = await GeneRaTePk(pk, "3003", self.key, self.iv)
            
            if self.session_writer and not self.session_writer.is_closing():
                self.session_writer.write(packet)
                await self.session_writer.drain()
                return True
        except Exception as e:
            print(f"[ERROR] Jump packet error: {e}")
        return False
    
    async def end_match(self, session_writer):
        """ম্যাচ শেষ করুন এবং lobby-তে ফিরে আসুন"""
        print("[MATCH] ম্যাচ শেষ হচ্ছে...")
        
        try:
            # Exit match packet
            fields = {
                1: 1,  # Exit match
                2: int(time.time())
            }
            
            pk = (await CrEaTe_ProTo(fields)).hex()
            pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
            packet = await GeneRaTePk(pk, "2099", self.key, self.iv)
            
            if session_writer and not session_writer.is_closing():
                session_writer.write(packet)
                await session_writer.drain()
                print("[MATCH] এক্সিট প্যাকেট পাঠানো হয়েছে")
            else:
                print("[WARNING] Session writer not available for match end")
            
            await asyncio.sleep(5)
            
            # Calculate XP (estimate)
            xp_gained = random.randint(300, 600)
            self.stats["total_xp"] += xp_gained
            self.stats["matches_played"] += 1
            
            print(f"[MATCH] ম্যাচ সম্পন্ন! আনুমানিক XP: +{xp_gained}")
            print(f"[STATS] Total Matches: {self.stats['matches_played']}, Total XP: ~{self.stats['total_xp']}")
            
            return True
        except Exception as e:
            print(f"[ERROR] Match end error: {e}")
            # Still count as completed even if exit packet fails
            self.stats["matches_played"] += 1
            return True
    
    async def play_single_match(self, session_writer, chat_writer):
        """একটা পূর্ণ ম্যাচ খেলুন"""
        try:
            self.is_playing = True
            
            # Start match
            await self.start_training_match(session_writer, chat_writer)
            
            # Simulate gameplay (3 minutes)
            await self.simulate_gameplay(duration=180)
            
            # End match
            await self.end_match(session_writer)
            
            self.is_playing = False
            return True
            
        except Exception as e:
            print(f"[ERROR] ম্যাচ খেলতে সমস্যা: {e}")
            self.is_playing = False
            return False
    
    async def start_unlimited_farming(self, session_writer, chat_writer, max_matches: int = 100):
        """আনলিমিটেড XP ফার্মিং শুরু করুন"""
        print("\n" + "="*60)
        print("🎮 ONLINE GAMEPLAY BOT - NO EMULATOR")
        print("="*60)
        print("⚠️  শুধুমাত্র গেস্ট অ্যাকাউন্টে ব্যবহার করুন!")
        print(f"🎯 Target: {max_matches} ম্যাচ")
        print("="*60 + "\n")
        
        self.stats["start_time"] = datetime.now()
        
        for match_num in range(1, max_matches + 1):
            print(f"\n{'='*60}")
            print(f"🎮 ম্যাচ #{match_num}/{max_matches} শুরু হচ্ছে...")
            print(f"{'='*60}\n")
            
            success = await self.play_single_match(session_writer, chat_writer)
            
            if not success:
                print("⚠️  Error! 30 সেকেন্ড পরে retry...")
                await asyncio.sleep(30)
                continue
            
            # Show stats every 5 matches
            if match_num % 5 == 0:
                self.show_stats()
            
            # Wait before next match
            if match_num < max_matches:
                wait_time = 15
                print(f"\n⏳ পরবর্তী ম্যাচের জন্য {wait_time} সেকেন্ড অপেক্ষা...\n")
                await asyncio.sleep(wait_time)
        
        print("\n" + "="*60)
        print("✅ সব ম্যাচ সম্পন্ন!")
        print("="*60)
        self.show_stats()
    
    def show_stats(self):
        """পরিসংখ্যান দেখান"""
        if self.stats["start_time"]:
            runtime = (datetime.now() - self.stats["start_time"]).total_seconds()
            hours = runtime / 3600
        else:
            hours = 0
        
        print("\n" + "="*60)
        print("📊 STATISTICS")
        print("="*60)
        print(f"⏱️  Runtime: {hours:.1f} hours")
        print(f"🎮 Matches: {self.stats['matches_played']}")
        print(f"📈 Total XP: ~{self.stats['total_xp']}")
        if self.stats["matches_played"] > 0:
            avg = self.stats["total_xp"] / self.stats["matches_played"]
            print(f"📊 Average XP/Match: ~{avg:.0f}")
        print("="*60 + "\n")


# Integration with main.py
async def start_online_gameplay(session_writer, chat_writer, key, iv):
    """Main.py থেকে call করার জন্য"""
    bot = OnlineGameplayBot(key, iv)
    await bot.start_unlimited_farming(session_writer, chat_writer, max_matches=50)

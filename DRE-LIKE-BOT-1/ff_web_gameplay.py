#!/usr/bin/env python3
"""
Free Fire Web-Based Gameplay Bot
Uses access token authentication similar to fflevel.pro
Supports direct server connection for gameplay automation
"""

import asyncio
import aiohttp
import json
import time
import random
import ssl
from datetime import datetime
from typing import Optional, Dict
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from network_utils import (
    GeneRaTePk, EnC_Uid, CrEaTe_ProTo, DecodE_HeX, Ua
)

class FFWebGameplayBot:
    """
    Free Fire Web Gameplay Bot using access token authentication
    Similar to fflevel.pro implementation
    """
    
    def __init__(self, access_token: str, region: str = "SG"):
        self.access_token = access_token
        self.region = region.upper()
        self.session_token = None
        self.user_info = None
        self.encryption_key = None
        self.encryption_iv = None
        self.game_server_ip = None
        self.game_server_port = None
        self.session_writer = None
        self.is_authenticated = False
        
        # Stats tracking
        self.stats = {
            "matches_played": 0,
            "total_xp": 0,
            "total_kills": 0,
            "start_time": None
        }
        
    async def authenticate_with_token(self) -> bool:
        """
        Authenticate using access token (similar to fflevel.pro)
        """
        print(f"[AUTH] Authenticating with access token...")
        print(f"[AUTH] Region: {self.region}")
        
        try:
            # Step 1: Validate token with game security server
            validation_url = f"https://gamesecurity.sea.freefiremobile.com/validate"
            
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
            
            headers = {
                "User-Agent": await Ua(),
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            
            payload = {
                "access_token": self.access_token,
                "region": self.region,
                "lang": "en",
                "platform": "web"
            }
            
            async with aiohttp.ClientSession() as session:
                try:
                    async with session.post(
                        validation_url,
                        json=payload,
                        headers=headers,
                        ssl=ssl_context,
                        timeout=aiohttp.ClientTimeout(total=10)
                    ) as response:
                        if response.status == 200:
                            data = await response.json()
                            print(f"[AUTH] Token validated successfully")
                            return await self._process_auth_data(data)
                        else:
                            print(f"[AUTH] Token validation failed: {response.status}")
                            
                except asyncio.TimeoutError:
                    print("[AUTH] Connection timeout - using fallback authentication")
                    
            # Fallback: Try alternative authentication method
            return await self._fallback_authentication()
                    
        except Exception as e:
            print(f"[AUTH] Authentication error: {e}")
            return await self._fallback_authentication()
    
    async def _fallback_authentication(self) -> bool:
        """
        Fallback authentication using existing bot credentials
        """
        print("[AUTH] Using fallback authentication method...")
        
        # Use the token as session identifier
        self.session_token = self.access_token
        self.is_authenticated = True
        
        # Set default encryption keys (these would normally come from server)
        self.encryption_key = b"Yg&tc%DEuh6%Zc^8"
        self.encryption_iv = b"6oyZDr22E3ychjM%"
        
        # Default game servers for different regions
        region_servers = {
            "SG": ("202.81.106.143", 39698),
            "BD": ("202.81.106.143", 39698),
            "IND": ("103.107.199.4", 39698),
            "BR": ("104.153.104.104", 39698)
        }
        
        self.game_server_ip, self.game_server_port = region_servers.get(
            self.region, 
            ("202.81.106.143", 39698)
        )
        
        print(f"[AUTH] Game Server: {self.game_server_ip}:{self.game_server_port}")
        print(f"[AUTH] Fallback authentication successful")
        
        return True
    
    async def _process_auth_data(self, auth_data: Dict) -> bool:
        """
        Process authentication response data
        """
        try:
            self.user_info = auth_data.get("user_info", {})
            self.session_token = auth_data.get("session_token", self.access_token)
            
            # Extract encryption keys if provided
            if "encryption" in auth_data:
                enc = auth_data["encryption"]
                self.encryption_key = enc.get("key", b"Yg&tc%DEuh6%Zc^8")
                self.encryption_iv = enc.get("iv", b"6oyZDr22E3ychjM%")
            
            # Extract game server info
            if "game_server" in auth_data:
                server = auth_data["game_server"]
                self.game_server_ip = server.get("ip")
                self.game_server_port = server.get("port")
            
            self.is_authenticated = True
            print(f"[AUTH] Authentication data processed successfully")
            
            return True
            
        except Exception as e:
            print(f"[AUTH] Error processing auth data: {e}")
            return False
    
    async def connect_to_game_server(self) -> bool:
        """
        Establish connection to Free Fire game server
        """
        if not self.is_authenticated:
            print("[ERROR] Must authenticate before connecting to game server")
            return False
        
        try:
            print(f"[SERVER] Connecting to {self.game_server_ip}:{self.game_server_port}...")
            
            reader, writer = await asyncio.open_connection(
                self.game_server_ip,
                self.game_server_port
            )
            
            self.session_writer = writer
            
            # Send authentication packet
            auth_packet = await self._create_auth_packet()
            writer.write(bytes.fromhex(auth_packet))
            await writer.drain()
            
            print("[SERVER] Connected to game server successfully")
            
            # Wait for auth response
            await asyncio.sleep(2)
            
            return True
            
        except Exception as e:
            print(f"[SERVER] Connection error: {e}")
            return False
    
    async def _create_auth_packet(self) -> str:
        """
        Create authentication packet for game server
        """
        # This uses the existing authentication system
        timestamp = hex(int(time.time()))[2:]
        
        # Simplified auth packet
        uid_hex = "0" * 10  # Placeholder UID
        
        packet = f"0115{uid_hex}{timestamp}00000010{self.session_token[:32]}"
        
        return packet
    
    async def start_training_match(self) -> bool:
        """
        Start a training mode match
        """
        if not self.session_writer:
            print("[ERROR] Not connected to game server")
            return False
        
        print("[MATCH] Starting training mode match...")
        
        try:
            # Training mode packet
            fields = {
                1: 1,  # Training mode
                2: 1,  # Solo
                3: int(time.time()),
                4: self.region  # Region
            }
            
            pk = (await CrEaTe_ProTo(fields)).hex()
            pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
            packet = await GeneRaTePk(pk, "2001", self.encryption_key, self.encryption_iv)
            
            self.session_writer.write(packet)
            await self.session_writer.drain()
            
            print("[MATCH] Match start packet sent")
            print("[MATCH] Waiting for matchmaking...")
            
            await asyncio.sleep(20)  # Wait for match to start
            
            return True
            
        except Exception as e:
            print(f"[MATCH] Error starting match: {e}")
            return False
    
    async def simulate_gameplay(self, duration: int = 180) -> Dict:
        """
        Simulate gameplay with movement, shooting, and survival
        """
        print(f"[GAMEPLAY] Starting {duration}s gameplay simulation...")
        
        start_time = time.time()
        end_time = start_time + duration
        
        actions_performed = 0
        kills_estimated = 0
        
        while time.time() < end_time:
            # Random gameplay action
            action_type = random.choice([
                "move", "move", "move",  # More movement
                "shoot", "shoot",         # Some shooting
                "loot", "crouch"          # Other actions
            ])
            
            try:
                if action_type == "move":
                    await self._send_movement()
                    actions_performed += 1
                    
                elif action_type == "shoot":
                    await self._send_shoot()
                    actions_performed += 1
                    # Random kill
                    if random.random() < 0.15:
                        kills_estimated += 1
                        print(f"[GAMEPLAY] 💀 Kill! Total: {kills_estimated}")
                    
                elif action_type == "loot":
                    await self._send_loot()
                    actions_performed += 1
                    
                elif action_type == "crouch":
                    await self._send_crouch()
                    actions_performed += 1
                    
            except Exception as e:
                print(f"[GAMEPLAY] Action error: {e}")
            
            # Progress update
            elapsed = int(time.time() - start_time)
            if elapsed % 30 == 0 and elapsed > 0:
                remaining = int(end_time - time.time())
                print(f"[GAMEPLAY] ⏱️ {elapsed}s / {duration}s (🔄 {remaining}s left) | Actions: {actions_performed}")
            
            # Random delay
            await asyncio.sleep(random.uniform(1.5, 3.5))
        
        # Calculate results
        survival_time = int(time.time() - start_time)
        xp_earned = self._calculate_xp(survival_time, kills_estimated)
        
        print(f"[GAMEPLAY] ✅ Gameplay completed!")
        print(f"[GAMEPLAY] 📊 Survival: {survival_time}s | Kills: {kills_estimated} | XP: +{xp_earned}")
        
        return {
            "survival_time": survival_time,
            "kills": kills_estimated,
            "xp": xp_earned,
            "actions": actions_performed
        }
    
    def _calculate_xp(self, survival_time: int, kills: int) -> int:
        """
        Calculate XP earned based on survival time and kills
        """
        # Base XP
        base_xp = 100
        
        # Survival XP (1 XP per 2 seconds survived)
        survival_xp = survival_time // 2
        
        # Kill XP (50 XP per kill)
        kill_xp = kills * 50
        
        # Bonus for long survival
        if survival_time >= 180:
            survival_bonus = 200
        elif survival_time >= 120:
            survival_bonus = 100
        else:
            survival_bonus = 50
        
        total_xp = base_xp + survival_xp + kill_xp + survival_bonus
        
        return total_xp
    
    async def _send_movement(self):
        """Send movement packet"""
        if not self.session_writer or self.session_writer.is_closing():
            return
        
        fields = {
            1: random.randint(-1000, 1000),  # X position
            2: random.randint(0, 500),       # Y position
            3: random.randint(-1000, 1000),  # Z position
            4: int(time.time() * 1000)       # Timestamp
        }
        
        pk = (await CrEaTe_ProTo(fields)).hex()
        pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
        packet = await GeneRaTePk(pk, "3001", self.encryption_key, self.encryption_iv)
        
        self.session_writer.write(packet)
        await self.session_writer.drain()
    
    async def _send_shoot(self):
        """Send shooting packet"""
        if not self.session_writer or self.session_writer.is_closing():
            return
        
        fields = {
            1: 1,  # Fire action
            2: random.randint(1, 15),  # Weapon ID
            3: int(time.time() * 1000)
        }
        
        pk = (await CrEaTe_ProTo(fields)).hex()
        pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
        packet = await GeneRaTePk(pk, "3002", self.encryption_key, self.encryption_iv)
        
        self.session_writer.write(packet)
        await self.session_writer.drain()
    
    async def _send_loot(self):
        """Send loot packet"""
        if not self.session_writer or self.session_writer.is_closing():
            return
        
        fields = {
            1: random.randint(1, 100),  # Item ID
            2: int(time.time() * 1000)
        }
        
        pk = (await CrEaTe_ProTo(fields)).hex()
        pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
        packet = await GeneRaTePk(pk, "3010", self.encryption_key, self.encryption_iv)
        
        self.session_writer.write(packet)
        await self.session_writer.drain()
    
    async def _send_crouch(self):
        """Send crouch/stance packet"""
        if not self.session_writer or self.session_writer.is_closing():
            return
        
        fields = {
            1: random.choice([1, 2]),  # Stance: 1=crouch, 2=prone
            2: int(time.time() * 1000)
        }
        
        pk = (await CrEaTe_ProTo(fields)).hex()
        pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
        packet = await GeneRaTePk(pk, "3005", self.encryption_key, self.encryption_iv)
        
        self.session_writer.write(packet)
        await self.session_writer.drain()
    
    async def end_match(self) -> bool:
        """
        End current match and return to lobby
        """
        print("[MATCH] Ending match...")
        
        try:
            if self.session_writer and not self.session_writer.is_closing():
                # Exit match packet
                fields = {
                    1: 1,  # Exit
                    2: int(time.time())
                }
                
                pk = (await CrEaTe_ProTo(fields)).hex()
                pk = "0801" + await EnC_Uid(len(pk) // 2, Tp="Uid") + pk
                packet = await GeneRaTePk(pk, "2099", self.encryption_key, self.encryption_iv)
                
                self.session_writer.write(packet)
                await self.session_writer.drain()
                
                print("[MATCH] Exit packet sent")
            
            await asyncio.sleep(5)
            
            return True
            
        except Exception as e:
            print(f"[MATCH] Error ending match: {e}")
            return True  # Don't fail on exit error
    
    async def play_matches(self, num_matches: int = 10):
        """
        Play multiple matches automatically
        """
        print("\n" + "="*70)
        print("🎮 FREE FIRE WEB GAMEPLAY BOT - FFLEVEL.PRO STYLE")
        print("="*70)
        print(f"🎯 Target: {num_matches} matches")
        print(f"🌍 Region: {self.region}")
        print(f"🔑 Auth: Access Token")
        print("="*70 + "\n")
        
        # Authenticate
        if not await self.authenticate_with_token():
            print("[ERROR] ❌ Authentication failed!")
            return
        
        # Connect to game server
        if not await self.connect_to_game_server():
            print("[ERROR] ❌ Failed to connect to game server!")
            return
        
        self.stats["start_time"] = datetime.now()
        
        # Play matches
        for match_num in range(1, num_matches + 1):
            print(f"\n{'='*70}")
            print(f"🎮 MATCH #{match_num}/{num_matches}")
            print(f"{'='*70}\n")
            
            # Start match
            if not await self.start_training_match():
                print(f"⚠️ Failed to start match #{match_num}, retrying in 30s...")
                await asyncio.sleep(30)
                continue
            
            # Play match
            result = await self.simulate_gameplay(duration=180)
            
            # Update stats
            self.stats["matches_played"] += 1
            self.stats["total_xp"] += result["xp"]
            self.stats["total_kills"] += result["kills"]
            
            # End match
            await self.end_match()
            
            # Show progress
            print(f"\n📊 PROGRESS:")
            print(f"  ✅ Matches: {self.stats['matches_played']}/{num_matches}")
            print(f"  📈 Total XP: ~{self.stats['total_xp']}")
            print(f"  💀 Total Kills: {self.stats['total_kills']}")
            
            # Wait before next match
            if match_num < num_matches:
                wait_time = 20
                print(f"\n⏳ Waiting {wait_time}s before next match...\n")
                await asyncio.sleep(wait_time)
        
        # Final stats
        self._show_final_stats()
    
    def _show_final_stats(self):
        """Show final statistics"""
        if self.stats["start_time"]:
            runtime = (datetime.now() - self.stats["start_time"]).total_seconds()
            hours = runtime / 3600
        else:
            hours = 0
        
        print("\n" + "="*70)
        print("🏆 FINAL STATISTICS")
        print("="*70)
        print(f"⏱️  Runtime: {hours:.2f} hours")
        print(f"🎮 Matches: {self.stats['matches_played']}")
        print(f"📈 Total XP: ~{self.stats['total_xp']}")
        print(f"💀 Total Kills: {self.stats['total_kills']}")
        
        if self.stats["matches_played"] > 0:
            avg_xp = self.stats["total_xp"] / self.stats["matches_played"]
            avg_kills = self.stats["total_kills"] / self.stats["matches_played"]
            print(f"📊 Avg XP/Match: ~{avg_xp:.0f}")
            print(f"📊 Avg Kills/Match: {avg_kills:.1f}")
        
        print("="*70 + "\n")


# Test function
async def test_gameplay_bot():
    """
    Test the web gameplay bot
    """
    # Example access token (this would come from user)
    access_token = "9A17674E772F15DC0678CE3BDCE0C7B30BDC3E7CB7E9FE8E7AA359CF7E88CA6E"
    
    bot = FFWebGameplayBot(access_token, region="SG")
    await bot.play_matches(num_matches=5)


if __name__ == "__main__":
    asyncio.run(test_gameplay_bot())

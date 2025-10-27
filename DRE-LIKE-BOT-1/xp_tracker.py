"""
Free Fire XP Tracker - Uses Public APIs
Tracks player level, XP, rank, and statistics
"""

import httpx
import asyncio
import json
import os
from datetime import datetime
from typing import Dict, Optional, List

class FFXPTracker:
    def __init__(self):
        # Updated to use more reliable Free Fire APIs
        self.api_base_urls = [
            "https://proapis.hlgamingofficial.com/main/games/freefire/account/api",
            "https://ff-api.vercel.app/api/player",
            "https://info-ob49.vercel.app/api/account"
        ]
        self.cache_file = "player_cache.json"
        self.history_file = "xp_history.json"
        
    async def get_player_info(self, uid: str, region: str = "BD") -> Optional[Dict]:
        """Fetch player info from Free Fire public API with multiple fallbacks"""
        try:
            # Validate UID
            if not uid or not uid.isdigit() or len(uid) < 8:
                print(f"[XP TRACKER] Invalid UID format: {uid}")
                return None
            
            async with httpx.AsyncClient(timeout=30) as client:
                # Try all APIs in order
                for idx, base_url in enumerate(self.api_base_urls):
                    try:
                        # Different URL formats for different APIs
                        if "free-ff-api-src" in base_url:
                            url = f"{base_url}?uid={uid}&region={region.upper()}"
                        elif "ff-api.vercel.app" in base_url:
                            url = f"{base_url}?uid={uid}&region={region.upper()}"
                        else:
                            url = f"{base_url}/?uid={uid}&region={region.lower()}"
                        
                        print(f"[XP TRACKER] Trying API {idx + 1}: {url}")
                        
                        response = await client.get(url)
                        
                        if response.status_code == 200:
                            data = response.json()
                            
                            # Check if we got valid player data
                            if "basicInfo" in data and data["basicInfo"]:
                                parsed = self._parse_player_data(data, uid)
                                # Don't show data source in response
                                return parsed
                            elif "error" in data:
                                print(f"[XP TRACKER] API {idx + 1} returned error: {data['error']}")
                                continue
                        else:
                            print(f"[XP TRACKER] API {idx + 1} returned status: {response.status_code}")
                            
                    except Exception as e:
                        print(f"[XP TRACKER] API {idx + 1} failed: {e}")
                        continue
            
            print(f"[XP TRACKER] All APIs failed for UID {uid} in {region}")
            return None
                    
        except Exception as e:
            print(f"[XP TRACKER] Critical error fetching player {uid}: {e}")
            return None
    
    def _parse_player_data(self, data: Dict, uid: str) -> Dict:
        """Parse and normalize player data from API"""
        basic_info = data.get("basicInfo", {})
        
        rank_points = basic_info.get("rankingPoints", 0)
        rank_tier = self._get_rank_tier(rank_points)
        
        account_status = "Active"
        ban_status = "Not Banned"
        
        if basic_info.get("accountStatus") == 2:
            account_status = "Banned"
            ban_status = "Banned"
        elif basic_info.get("accountStatus") == 1:
            account_status = "Suspended"
            ban_status = "Suspended"
        
        return {
            "uid": uid,
            "nickname": basic_info.get("nickname", "Unknown"),
            "level": basic_info.get("level", 0),
            "rank": basic_info.get("rank", 0),
            "rank_tier": rank_tier,
            "ranking_points": rank_points,
            "likes": basic_info.get("liked", 0),
            "region": basic_info.get("region", "Unknown"),
            "timestamp": datetime.now().isoformat(),
            "signature": basic_info.get("signature", "No signature"),
            "clan_name": data.get("clanBasicInfo", {}).get("clanName", "No Clan"),
            "account_status": account_status,
            "ban_status": ban_status,
            "exp": basic_info.get("exp", 0),
            "badges": basic_info.get("badgeCnt", 0),
            "create_time": basic_info.get("createTime", "Unknown")
        }
    
    def _get_rank_tier(self, points: int) -> str:
        """Convert rank points to tier name"""
        if points >= 6000:
            return "Heroic"
        elif points >= 4000:
            return "Grand Master"
        elif points >= 3000:
            return "Master"
        elif points >= 2000:
            return "Diamond"
        elif points >= 1400:
            return "Platinum"
        elif points >= 800:
            return "Gold"
        elif points >= 400:
            return "Silver"
        elif points > 0:
            return "Bronze"
        else:
            return "Unranked"
    
    async def track_progress(self, uid: str, region: str = "BD", interval: int = 300):
        """Track player progress over time (checks every interval seconds)"""
        print(f"🔍 Starting XP tracking for UID: {uid} (checking every {interval}s)")
        
        history = self.load_history()
        if uid not in history:
            history[uid] = []
        
        try:
            while True:
                player_data = await self.get_player_info(uid, region)
                
                if player_data:
                    history[uid].append(player_data)
                    self.save_history(history)
                    
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Player Update:")
                    print(f"  Nickname: {player_data['nickname']}")
                    print(f"  Level: {player_data['level']}")
                    print(f"  Rank: {player_data['rank']}")
                    print(f"  Likes: {player_data['likes']}")
                    
                    if len(history[uid]) > 1:
                        prev = history[uid][-2]
                        level_diff = player_data['level'] - prev['level']
                        likes_diff = player_data['likes'] - prev['likes']
                        
                        if level_diff > 0:
                            print(f"  📈 Level UP! +{level_diff} level(s)")
                        if likes_diff > 0:
                            print(f"  ❤️  +{likes_diff} likes")
                
                await asyncio.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n🛑 Tracking stopped by user")
            self.show_summary(history[uid])
    
    def load_history(self) -> Dict:
        """Load XP history from file"""
        if os.path.exists(self.history_file):
            with open(self.history_file, 'r') as f:
                return json.load(f)
        return {}
    
    def save_history(self, history: Dict):
        """Save XP history to file"""
        with open(self.history_file, 'w') as f:
            json.dump(history, f, indent=2)
    
    def show_summary(self, history: List[Dict]):
        """Show progress summary"""
        if len(history) < 2:
            print("Not enough data for summary")
            return
        
        first = history[0]
        last = history[-1]
        
        print("\n" + "="*60)
        print("📊 PROGRESS SUMMARY")
        print("="*60)
        print(f"Period: {first['timestamp']} → {last['timestamp']}")
        print(f"Level Change: {first['level']} → {last['level']} (+{last['level'] - first['level']})")
        print(f"Likes Change: {first['likes']} → {last['likes']} (+{last['likes'] - first['likes']})")
        print(f"Rank Change: {first['rank']} → {last['rank']}")
        print(f"Total Snapshots: {len(history)}")
        print("="*60)
    
    async def get_multiple_accounts(self, accounts: List[tuple]) -> Dict:
        """Get info for multiple accounts simultaneously"""
        results = {}
        
        tasks = []
        for uid, region in accounts:
            tasks.append(self.get_player_info(uid, region))
        
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, (uid, region) in enumerate(accounts):
            if not isinstance(responses[i], Exception) and responses[i]:
                results[uid] = responses[i]
        
        return results

async def main():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║         FREE FIRE XP TRACKER - EDUCATIONAL VERSION        ║
    ║                                                           ║
    ║   Track player level, XP, rank, and progress over time   ║
    ║   Uses public Free Fire APIs (no authentication needed)  ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    tracker = FFXPTracker()
    
    print("\nOptions:")
    print("1. Track single account (real-time monitoring)")
    print("2. Check multiple accounts (one-time)")
    print("3. View history for UID")
    
    choice = input("\nSelect option (1/2/3): ").strip()
    
    if choice == "1":
        uid = input("Enter Player UID: ").strip()
        region = input("Enter Region (BD/IND/SG/etc) [default: BD]: ").strip() or "BD"
        interval = input("Check interval in seconds [default: 300]: ").strip() or "300"
        
        await tracker.track_progress(uid, region.upper(), int(interval))
        
    elif choice == "2":
        print("\nEnter UIDs (one per line, press Enter twice to finish):")
        accounts = []
        while True:
            uid = input("UID: ").strip()
            if not uid:
                break
            region = input(f"Region for {uid} [default: BD]: ").strip() or "BD"
            accounts.append((uid, region.upper()))
        
        if accounts:
            print("\n🔍 Fetching player data...")
            results = await tracker.get_multiple_accounts(accounts)
            
            print("\n" + "="*60)
            for uid, data in results.items():
                print(f"\n{data['nickname']} (UID: {uid})")
                print(f"  Level: {data['level']}")
                print(f"  Rank: {data['rank']}")
                print(f"  Likes: {data['likes']}")
                print(f"  Clan: {data['clan_name']}")
            print("="*60)
    
    elif choice == "3":
        uid = input("Enter UID to view history: ").strip()
        history = tracker.load_history()
        
        if uid in history and history[uid]:
            tracker.show_summary(history[uid])
            
            show_detail = input("\nShow detailed history? (y/n): ").strip().lower()
            if show_detail == 'y':
                for entry in history[uid]:
                    print(f"\n[{entry['timestamp']}]")
                    print(f"  Level: {entry['level']}, Likes: {entry['likes']}")
        else:
            print(f"No history found for UID: {uid}")

if __name__ == "__main__":
    asyncio.run(main())

"""
Multi-Account Manager for Free Fire Guest Accounts
Manages multiple bot accounts for like farming and automation
"""

import json
import os
import asyncio
from typing import List, Dict, Optional
from like_utils import get_jwt_from_guest, send_like_to_player, get_like_count

class AccountManager:
    def __init__(self, accounts_file: str = "guest_accounts.json"):
        self.accounts_file = accounts_file
        self.accounts = self.load_accounts()
    
    def load_accounts(self) -> List[Dict]:
        """Load guest accounts from file or like_bot_accounts.py"""
        if os.path.exists(self.accounts_file):
            with open(self.accounts_file, 'r') as f:
                loaded_accounts = json.load(f)
                if loaded_accounts:
                    return loaded_accounts
        
        try:
            from like_bot_accounts import LIKE_BOT_ACCOUNTS
            accounts = []
            for uid, password in LIKE_BOT_ACCOUNTS:
                account = {
                    "uid": uid,
                    "password": password,
                    "nickname": f"Bot-{uid[:6]}",
                    "region": "BD",
                    "status": "active",
                    "total_likes_sent": 0,
                    "last_used": None
                }
                accounts.append(account)
            
            if accounts:
                self.save_accounts(accounts)
                print(f"✅ Loaded {len(accounts)} accounts from like_bot_accounts.py")
                return accounts
        except ImportError:
            print("⚠️ like_bot_accounts.py not found")
        
        default_accounts = []
        self.save_accounts(default_accounts)
        return default_accounts
    
    def save_accounts(self, accounts: Optional[List[Dict]] = None):
        """Save accounts to file"""
        if accounts is None:
            accounts = self.accounts
        with open(self.accounts_file, 'w') as f:
            json.dump(accounts, f, indent=2)
    
    def add_account(self, uid: str, password: str, nickname: str = "", region: str = "BD"):
        """Add new guest account"""
        account = {
            "uid": uid,
            "password": password,
            "nickname": nickname or f"Bot-{uid[:6]}",
            "region": region,
            "status": "active",
            "total_likes_sent": 0,
            "last_used": None
        }
        
        self.accounts.append(account)
        self.save_accounts()
        print(f"✅ Added account: {account['nickname']} ({uid})")
    
    def remove_account(self, uid: str):
        """Remove account by UID"""
        self.accounts = [acc for acc in self.accounts if acc['uid'] != uid]
        self.save_accounts()
        print(f"✅ Removed account: {uid}")
    
    def get_active_accounts(self) -> List[Dict]:
        """Get all active accounts"""
        return [acc for acc in self.accounts if acc.get('status') == 'active']
    
    async def send_mass_likes(self, target_uid: str, region: str = "BD", max_accounts: Optional[int] = None):
        """Send likes from multiple bot accounts to target UID"""
        active_accounts = self.get_active_accounts()
        
        if max_accounts:
            active_accounts = active_accounts[:max_accounts]
        
        if not active_accounts:
            print("❌ No active accounts available")
            return {
                "success": False,
                "error": "No active accounts available"
            }
        
        print(f"🚀 Sending likes to {target_uid} from {len(active_accounts)} accounts...")
        
        initial_likes = await get_like_count(target_uid, region)
        print(f"📊 Current likes: {initial_likes}")
        
        tasks = []
        for account in active_accounts:
            task = send_like_to_player(
                target_uid=target_uid,
                bot_uid=account['uid'],
                bot_password=account['password'],
                region=region
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        successful = sum(1 for r in results if r is True)
        failed = len(results) - successful
        
        for i, account in enumerate(active_accounts):
            if results[i] is True:
                account['total_likes_sent'] += 1
                account['last_used'] = asyncio.get_event_loop().time()
        
        self.save_accounts()
        
        await asyncio.sleep(5)
        final_likes = await get_like_count(target_uid, region)
        likes_gained = (final_likes or initial_likes or 0) - (initial_likes or 0)
        
        print("\n" + "="*60)
        print("📊 MASS LIKE RESULTS")
        print("="*60)
        print(f"Total Attempts: {len(active_accounts)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Likes Gained: +{likes_gained}")
        print(f"Final Like Count: {final_likes}")
        print("="*60)
        
        return {
            "success": True,
            "initial_likes": initial_likes or 0,
            "final_likes": final_likes or 0,
            "likes_gained": likes_gained,
            "total_attempts": len(active_accounts),
            "successful": successful,
            "failed": failed,
            "target_uid": target_uid,
            "region": region
        }
    
    async def verify_all_accounts(self):
        """Verify all accounts can authenticate"""
        print(f"🔐 Verifying {len(self.accounts)} accounts...")
        
        for account in self.accounts:
            try:
                jwt, region = await asyncio.wait_for(
                    get_jwt_from_guest(account['uid'], account['password']),
                    timeout=15
                )
                
                if jwt:
                    account['status'] = 'active'
                    print(f"✅ {account['nickname']} ({account['uid']}): OK")
                else:
                    account['status'] = 'invalid'
                    print(f"❌ {account['nickname']} ({account['uid']}): FAILED")
                    
            except asyncio.TimeoutError:
                account['status'] = 'timeout'
                print(f"⏱️  {account['nickname']} ({account['uid']}): TIMEOUT")
            except Exception as e:
                account['status'] = 'error'
                print(f"❌ {account['nickname']} ({account['uid']}): ERROR - {e}")
        
        self.save_accounts()
        
        active = sum(1 for acc in self.accounts if acc['status'] == 'active')
        print(f"\n✅ {active}/{len(self.accounts)} accounts are active")
    
    def show_accounts(self):
        """Display all accounts"""
        if not self.accounts:
            print("No accounts found")
            return
        
        print("\n" + "="*80)
        print(f"{'#':<4} {'Nickname':<20} {'UID':<15} {'Region':<8} {'Status':<10} {'Likes Sent':<12}")
        print("="*80)
        
        for i, acc in enumerate(self.accounts, 1):
            print(f"{i:<4} {acc['nickname']:<20} {acc['uid']:<15} {acc['region']:<8} {acc['status']:<10} {acc['total_likes_sent']:<12}")
        
        print("="*80)

async def main():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║       FREE FIRE ACCOUNT MANAGER - GUEST ACCOUNTS          ║
    ║                                                           ║
    ║   Manage multiple guest accounts for like automation     ║
    ║   ⚠️ FOR EDUCATIONAL/RESEARCH PURPOSE ONLY                ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    manager = AccountManager()
    
    while True:
        print("\n📋 MENU:")
        print("1. Show all accounts")
        print("2. Add new account")
        print("3. Remove account")
        print("4. Verify all accounts")
        print("5. Send mass likes to UID")
        print("6. Exit")
        
        choice = input("\nSelect option: ").strip()
        
        if choice == "1":
            manager.show_accounts()
            
        elif choice == "2":
            uid = input("Enter UID: ").strip()
            password = input("Enter Password (hash): ").strip()
            nickname = input("Enter Nickname [optional]: ").strip()
            region = input("Enter Region [default: BD]: ").strip() or "BD"
            manager.add_account(uid, password, nickname, region.upper())
            
        elif choice == "3":
            manager.show_accounts()
            uid = input("\nEnter UID to remove: ").strip()
            manager.remove_account(uid)
            
        elif choice == "4":
            await manager.verify_all_accounts()
            
        elif choice == "5":
            target_uid = input("Enter target UID to send likes: ").strip()
            region = input("Enter region [default: BD]: ").strip() or "BD"
            max_accounts = input("Max accounts to use [default: all]: ").strip()
            max_accounts = int(max_accounts) if max_accounts else None
            
            await manager.send_mass_likes(target_uid, region.upper(), max_accounts)
            
        elif choice == "6":
            print("👋 Goodbye!")
            break
        
        else:
            print("Invalid option")

if __name__ == "__main__":
    asyncio.run(main())

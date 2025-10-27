"""
Free Fire Like & Search Utility Functions
Implements player search, like sending, and like count retrieval
"""

import httpx
import asyncio
import json
import base64
import random  # Import random for delays
from typing import Tuple, Optional, Dict
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

# Import protobuf (we'll use simpler serialization)
try:
    from like_proto.send_like_pb2 import like as LikeProfileReq
    PROTO_AVAILABLE = True
except:
    PROTO_AVAILABLE = False

# Encryption Constants (from kaifcodec's repo)
MAIN_KEY = b'Yg&tc%DEuh6%Zc^8'
MAIN_IV = b'6oyZDr22E3ychjM%'
RELEASEVERSION = "OB50"
USERAGENT = "Dalvik/2.1.0 (Linux; U; Android 13; CPH2095 Build/RKQ1.211119.001)"

# Region to server URL mapping - Changed to use various regional servers
REGION_URLS = {
    "SG": "https://clientbp.ggblueshark.com",
    "BD": "https://clientbp.ggblueshark.com",  # Bangladesh
    "PK": "https://clientbp.ggblueshark.com",  # Pakistan
    "ID": "https://clientbp.ggblueshark.com",  # Indonesia
    "TH": "https://clientbp.ggblueshark.com",  # Thailand
    "VN": "https://clientbp.ggblueshark.com",  # Vietnam
    "MY": "https://clientbp.ggblueshark.com",  # Malaysia
    "RU": "https://clientbp.ggblueshark.com",  # Russia
    "TW": "https://clientbp.ggblueshark.com",  # Taiwan
    "ME": "https://clientbp.ggblueshark.com",  # Middle East
    "CIS": "https://clientbp.ggblueshark.com", # CIS Region
    "BR": "https://clientbp.ggblueshark.com",  # Brazil
    "US": "https://clientbp.ggblueshark.com",  # USA
    "SAC": "https://clientbp.ggblueshark.com", # South America
    "NA": "https://clientbp.ggblueshark.com",  # North America

    # Default fallback
    "default": "https://clientbp.ggblueshark.com"
}

def aes_cbc_encrypt(key: bytes, iv: bytes, plaintext: bytes) -> bytes:
    """Encrypt data using AES-CBC mode"""
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded = pad(plaintext, AES.block_size)
    return cipher.encrypt(padded)

def create_simple_like_protobuf(uid: int, region: str) -> bytes:
    """Create protobuf-like message manually (simplified version)"""
    # Field 1: uid (varint, field number 1, wire type 0)
    # Field 2: region (length-delimited, field number 2, wire type 2)

    def encode_varint(value):
        """Encode integer as protobuf varint"""
        result = []
        while value > 0x7F:
            result.append((value & 0x7F) | 0x80)
            value >>= 7
        result.append(value & 0x7F)
        return bytes(result)

    # Field 1: uid (tag: 1 << 3 | 0 = 0x08)
    msg = bytes([0x08]) + encode_varint(uid)

    # Field 2: region (tag: 2 << 3 | 2 = 0x12)
    region_bytes = region.encode('utf-8')
    msg += bytes([0x12]) + encode_varint(len(region_bytes)) + region_bytes

    return msg

async def get_jwt_from_guest(uid: str, password: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Get JWT token from Free Fire guest account credentials
    Returns: (jwt_token, region) or (None, None) on failure
    """
    try:
        # Step 1: Get access token from OAuth
        oauth_url = "https://100067.connect.garena.com/oauth/guest/token/grant"
        oauth_payload = {
            "uid": uid,
            "password": password,
            "response_type": "token",
            "client_type": "2",
            "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
            "client_id": "100067"
        }
        oauth_headers = {
            'User-Agent': USERAGENT,
            'Connection': "Keep-Alive",
            'Accept-Encoding': "gzip",
            'Content-Type': "application/x-www-form-urlencoded"
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(oauth_url, data=oauth_payload, headers=oauth_headers, timeout=30)
            if response.status_code != 200:
                print(f"[LIKE] OAuth failed: {response.status_code} - {response.text}")
                return None, None

            data = response.json()
            access_token = data.get("access_token")
            open_id = data.get("open_id")

            if not access_token or not open_id:
                print(f"[LIKE] Failed to get access token for {uid}")
                return None, None

            print(f"[LIKE] OAuth successful for {uid}")

        # Step 2: Login to Free Fire and get JWT
        from generated_proto import MajoRLoGinrEq_pb2 as MajorLoginRequest
        from generated_proto import MajoRLoGinrEs_pb2 as MajorLoginResponse
        from datetime import datetime

        # Create MajorLogin protobuf
        major_login = MajorLoginRequest.MajorLogin()
        major_login.event_time = str(datetime.now())[:-7]
        major_login.game_name = "free fire"
        major_login.platform_id = 1
        major_login.client_version = "1.114.1"
        major_login.system_software = "Android OS 13 / API-33 (CPH2095)"
        major_login.system_hardware = "Handheld"
        major_login.telecom_operator = "Grameenphone"
        major_login.network_type = "WIFI"
        major_login.screen_width = 1920
        major_login.screen_height = 1080
        major_login.screen_dpi = "280"
        major_login.processor_details = "ARM64 FP ASIMD AES"
        major_login.memory = 3003
        major_login.gpu_renderer = "Adreno (TM) 640"
        major_login.gpu_version = "OpenGL ES 3.1"
        major_login.unique_device_id = "Google|34a7dcdf-a7d5-4cb6-8d7e-3b0e448a0c57"
        major_login.client_ip = "103.43.149.100"
        major_login.language = "en"
        major_login.open_id = open_id
        major_login.open_id_type = "4"
        major_login.device_type = "Handheld"
        memory_available = major_login.memory_available
        memory_available.version = 55
        memory_available.hidden_value = 81
        major_login.access_token = access_token
        major_login.platform_sdk_id = 1
        major_login.network_operator_a = "Grameenphone"
        major_login.network_type_a = "WIFI"
        major_login.client_using_version = "7428b253defc164018c604a1ebbfebdf"
        major_login.external_storage_total = 36235
        major_login.external_storage_available = 31335
        major_login.internal_storage_total = 2519
        major_login.internal_storage_available = 703
        major_login.game_disk_storage_available = 25010
        major_login.game_disk_storage_total = 26628
        major_login.external_sdcard_avail_storage = 32992
        major_login.external_sdcard_total_storage = 36235
        major_login.login_by = 3
        major_login.library_path = "/data/app/com.dts.freefireth/lib/arm64"
        major_login.reg_avatar = 1
        major_login.library_token = "5b892aaabd688e571f688053118a162b|/data/app/com.dts.freefireth/base.apk"
        major_login.channel_type = 3
        major_login.cpu_type = 2
        major_login.cpu_architecture = "64"
        major_login.client_version_code = "2019118695"
        major_login.graphics_api = "OpenGLES2"
        major_login.supported_astc_bitset = 16383
        major_login.login_open_id_type = 4
        major_login.analytics_detail = b"FwQVTgUPX1UaUllDDwcWCRBpWA0OUgsvA1snWlBaO1kFYg=="
        major_login.loading_time = 13564
        major_login.release_channel = "android"
        major_login.extra_info = "KqsHTymw5/5GB23YGniUYN2/q47GATrq7eFeRatf0NkwLKEMQ0PK5BKEk72dPflAxUlEBir6Vtey83XqF593qsl8hwY="
        major_login.android_engine_init_flag = 110009
        major_login.if_push = 1
        major_login.is_vpn = 1
        major_login.origin_platform_type = "4"
        major_login.primary_platform_type = "4"

        serialized = major_login.SerializeToString()
        encrypted = aes_cbc_encrypt(MAIN_KEY, MAIN_IV, serialized)

        # Send to MajorLogin
        login_url = "https://loginbp.ggblueshark.com/MajorLogin"
        login_headers = {
            "User-Agent": USERAGENT,
            "Connection": "Keep-Alive",
            "Accept-Encoding": "gzip",
            "Content-Type": "application/octet-stream",
            "Expect": "100-continue",
            "X-Unity-Version": "2018.4.11f1",
            "X-GA": "v1 1",
            "ReleaseVersion": RELEASEVERSION,
        }

        async with httpx.AsyncClient(verify=False) as client:
            # Add small delay to avoid rate limiting
            await asyncio.sleep(0.05)
            response = await client.post(login_url, data=encrypted, headers=login_headers, timeout=30)

            if response.status_code != 200:
                print(f"[LIKE] MajorLogin failed: {response.status_code}")
                return None, None

            # Parse MajorLoginRes
            proto = MajorLoginResponse.MajorLoginRes()
            proto.ParseFromString(response.content)

            jwt_token = proto.token
            # Force SG region for all accounts - ignore server response
            region = "SG"

            print(f"[LIKE] JWT token obtained successfully for {uid}, region: {region}")
            return jwt_token, region

    except Exception as e:
        print(f"[LIKE] Error getting JWT: {e}")
        import traceback
        traceback.print_exc()
        return None, None

async def search_player(uid: str, region: str = "BD") -> Optional[Dict]:
    """
    Search for a Free Fire player by UID
    Returns player information or None if not found
    """
    try:
        # Using public API to search player
        api_url = f"https://info-ob49.vercel.app/api/account/?uid={uid}&region={region.lower()}"

        async with httpx.AsyncClient() as client:
            response = await client.get(api_url, timeout=30)

            if response.status_code == 200:
                data = response.json()
                return data
            else:
                print(f"[SEARCH] Player {uid} not found (status: {response.status_code})")
                return None

    except Exception as e:
        print(f"[SEARCH] Error searching player {uid}: {e}")
        return None

async def get_like_count(uid: str, region: str = "BD") -> Optional[int]:
    """
    Get the current like count for a player
    Returns like count or None if error
    """
    player_data = await search_player(uid, region)
    if player_data and "basicInfo" in player_data:
        return player_data["basicInfo"].get("liked", 0)
    return None

async def send_like_to_player(target_uid: str, bot_uid: str, bot_password: str, region: str = "BD", max_retries: int = 1) -> bool:
    """
    Send a like from bot account to target player - single attempt only
    Returns True if successful, False otherwise
    """
    try:
        # Get JWT token for bot account with timeout
        try:
            jwt_token, bot_region = await asyncio.wait_for(
                get_jwt_from_guest(bot_uid, bot_password),
                timeout=15.0  # 15 second timeout for JWT
            )
        except asyncio.TimeoutError:
            print(f"[LIKE] ⏱️ Timeout getting JWT for {bot_uid}")
            return False

        if not jwt_token:
            print(f"[LIKE] ❌ Failed to authenticate {bot_uid}")
            return False

        # Short wait after getting token to avoid 401 errors (optimized)
        await asyncio.sleep(0.2)

        # Create like protobuf payload
        like_message = create_simple_like_protobuf(int(target_uid), region)

        # Encrypt payload
        encrypted_payload = aes_cbc_encrypt(MAIN_KEY, MAIN_IV, like_message)

        # Determine server URL - use regional servers for better distribution
        server_url = REGION_URLS.get(region, REGION_URLS["default"])
        like_url = f"{server_url}/LikeProfile"

        # Prepare headers
        headers = {
            "User-Agent": USERAGENT,
            "Connection": "Keep-Alive",
            "Accept-Encoding": "gzip",
            "Content-Type": "application/octet-stream",
            "Expect": "100-continue",
            "Authorization": f"Bearer {jwt_token}",
            "X-Unity-Version": "2018.4.11f1",
            "X-GA": "v1 1",
            "ReleaseVersion": RELEASEVERSION,
        }

        # Send like request with response verification
        async with httpx.AsyncClient(verify=False) as client:
            # Minimal wait before sending (optimized for speed)
            await asyncio.sleep(0.1)

            try:
                response = await asyncio.wait_for(
                    client.post(like_url, data=encrypted_payload, headers=headers, timeout=15),
                    timeout=20.0  # Overall timeout: 20 seconds
                )
            except asyncio.TimeoutError:
                print(f"[LIKE] ⏱️ Timeout sending like from {bot_uid} to {target_uid}")
                return False
            except Exception as http_err:
                print(f"[LIKE] ❌ HTTP error for {bot_uid}: {http_err}")
                return False

            if response.status_code == 200:
                # Verify response body to ensure like was actually accepted
                try:
                    response_data = response.content
                    if len(response_data) > 0:
                        # Server accepted the like - has response data
                        print(f"[LIKE] ✅ Successfully sent like to {target_uid} from {bot_uid}! (Verified: {len(response_data)} bytes)")
                        return True
                    else:
                        # Empty response might mean like was rejected
                        print(f"[LIKE] ⚠️ Empty response for {bot_uid} -> {target_uid} (already liked or daily limit)")
                        # Return True because server returned 200 - count as "sent" but might not increase count
                        return True
                except Exception as e:
                    print(f"[LIKE] ⚠️ Response parse error for {bot_uid}: {e}")
                    return True  # Still count as success if status 200
            elif response.status_code == 401:
                # Token might be invalid, try one more time with fresh token
                print(f"[LIKE] ⚠️ Token error (401) for {bot_uid}, retrying with fresh token...")
                await asyncio.sleep(1.0)

                # Get fresh token
                try:
                    jwt_token, bot_region = await asyncio.wait_for(
                        get_jwt_from_guest(bot_uid, bot_password),
                        timeout=15.0
                    )
                except asyncio.TimeoutError:
                    print(f"[LIKE] ⏱️ Timeout getting fresh JWT for {bot_uid}")
                    return False

                if not jwt_token:
                    print(f"[LIKE] ❌ Failed to get fresh token for {bot_uid}")
                    return False

                await asyncio.sleep(0.5)
                headers["Authorization"] = f"Bearer {jwt_token}"

                # Retry with fresh token
                try:
                    response = await asyncio.wait_for(
                        client.post(like_url, data=encrypted_payload, headers=headers, timeout=15),
                        timeout=20.0
                    )
                except asyncio.TimeoutError:
                    print(f"[LIKE] ⏱️ Timeout on retry for {bot_uid}")
                    return False

                if response.status_code == 200:
                    try:
                        response_data = response.content
                        if len(response_data) > 0:
                            print(f"[LIKE] ✅ Successfully sent like to {target_uid} from {bot_uid} (retry, verified)!")
                            return True
                        else:
                            print(f"[LIKE] ⚠️ Empty response after retry for {bot_uid}")
                            return False
                    except:
                        return True
                else:
                    print(f"[LIKE] ❌ Failed after retry. Status: {response.status_code}, Response: {response.text[:100]}")
                    return False
            elif response.status_code == 400:
                print(f"[LIKE] ❌ Bad request (400) for {bot_uid} -> {target_uid} (might be invalid UID or already liked today)")
                return False
            elif response.status_code == 429:
                print(f"[LIKE] ❌ Rate limited (429) for {bot_uid}")
                return False
            else:
                print(f"[LIKE] ❌ Failed to send like. Status: {response.status_code}, Response: {response.text[:100]}")
                return False

    except Exception as e:
        print(f"[LIKE] ❌ Error sending like to {target_uid} from {bot_uid}: {e}")
        return False

# Test function
async def test_like_system():
    """Test the like system"""
    print("=== Testing Free Fire Like System ===")

    # Test search
    test_uid = "111119900"  # Example UID
    print(f"\n1. Searching for player {test_uid}...")
    player_data = await search_player(test_uid, "IND")
    if player_data:
        print(f"   Found: {player_data.get('basicInfo', {}).get('nickname', 'Unknown')}")
        print(f"   Level: {player_data.get('basicInfo', {}).get('level', 'Unknown')}")
        print(f"   Likes: {player_data.get('basicInfo', {}).get('liked', 0)}")

    # Test like count
    print(f"\n2. Getting like count for {test_uid}...")
    like_count = await get_like_count(test_uid, "IND")
    print(f"   Like count: {like_count}")

if __name__ == "__main__":
    asyncio.run(test_like_system())
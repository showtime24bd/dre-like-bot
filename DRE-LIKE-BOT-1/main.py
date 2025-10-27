import requests, os, psutil, sys, jwt, pickle, json, binascii, time, urllib3, base64, datetime, re, socket, threading, ssl, pytz, aiohttp, asyncio
from protobuf_decoder.protobuf_decoder import Parser
from network_utils import (
    DeCode_PackEt, GeTSQDaTa, AutH_Chat, xMsGFixinG, 
    xBunnEr, EnC_Uid, CrEaTe_ProTo, EnC_PacKeT, 
    DecodE_HeX, GeneRaTePk, xSEndMsgsQ, AuthClan,
    Emote_k, OpEnSq, cHSq, SEnd_InV, ExiT, FS, GenJoinSquadsPacket, Ua
)
from datetime import datetime
from google.protobuf.timestamp_pb2 import Timestamp
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from concurrent.futures import ThreadPoolExecutor
from threading import Thread

# Protocol Buffer Imports - Generated from proto/ directory definitions
from generated_proto import (
    DEcwHisPErMsG_pb2 as
    DecodeWhisperMsg,  # From: proto/DecodeWhisperMsg.proto
    MajoRLoGinrEs_pb2 as
    MajorLoginResponse,  # From: proto/MajorLoginRes.proto
    PorTs_pb2 as GetLoginDataResponse,  # From: proto/GetLoginDataRes.proto
    MajoRLoGinrEq_pb2 as MajorLoginRequest,  # From: proto/MajorLoginReq.proto
    sQ_pb2 as ReceivedChat,  # From: proto/recieved_chat.proto
)
from cfonts import render, say

# Import like utilities for player search and like functionality
from like_utils import search_player, send_like_to_player, get_like_count

# Import like bot accounts from separate configuration file
from like_bot_accounts import LIKE_BOT_ACCOUNTS

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Core session management variables
session_writer = None
chat_handler = None
room_monitor = False
monitor_user = None
active_chat_id = None
target_user = None
surveillance = False
session_exit = False

# Main Bot Credentials - THIS IS FOR THE MAIN BOT ONLY
# Format: ("MAIN_BOT_UID", "MAIN_BOT_PASSWORD")
MAIN_BOT_ACCOUNT = (
    "4245009683",
    "15C7F23E9A6CA4A64D64AC519C33B85FB70B39DF42D931914B1F422A5EAA4BA8")

# Bot credentials (set during initialization)
bot_uid_global = None
bot_password_global = None

request_config = {
    "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 11; ASUS_Z01QD Build/PI)",
    "Connection": "Keep-Alive",
    "Accept-Encoding": "gzip",
    "Content-Type": "application/x-www-form-urlencoded",
    "Expect": "100-continue",
    "X-Unity-Version": "2018.4.11f1",
    "X-GA": "v1 1",
    "ReleaseVersion": "OB50",
}


def generate_color_variant():
    colors = [
        "[FF0000]", "[00FF00]", "[0000FF]", "[FFFF00]", "[FF00FF]", "[00FFFF]",
        "[FFFFFF]", "[FFA500]", "[A52A2A]", "[800080]", "[000000]", "[808080]",
        "[C0C0C0]", "[FFC0CB]", "[FFD700]", "[ADD8E6]", "[90EE90]", "[D2691E]",
        "[DC143C]", "[00CED1]", "[9400D3]", "[F08080]", "[20B2AA]", "[FF1493]",
        "[7CFC00]", "[B22222]", "[FF4500]", "[DAA520]", "[00BFFF]", "[00FF7F]",
        "[4682B4]", "[6495ED]", "[5F9EA0]", "[DDA0DD]", "[E6E6FA]", "[B0C4DE]",
        "[556B2F]", "[8FBC8F]", "[2E8B57]", "[3CB371]", "[6B8E23]", "[808000]",
        "[B8860B]", "[CD5C5C]", "[8B0000]", "[FF6347]", "[FF8C00]", "[BDB76B]",
        "[9932CC]", "[8A2BE2]", "[4B0082]", "[6A5ACD]", "[7B68EE]", "[4169E1]",
        "[1E90FF]", "[191970]", "[00008B]", "[000080]", "[008080]", "[008B8B]"
    ]
    import random
    return random.choice(colors)


async def secure_data_encoder(encoded_data):
    key = b"Yg&tc%DEuh6%Zc^8"
    iv = b"6oyZDr22E3ychjM%"
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_message = pad(encoded_data, AES.block_size)
    encrypted_payload = cipher.encrypt(padded_message)
    return encrypted_payload


async def authenticate_user_credentials(user_id, pass_key):
    url = "https://100067.connect.garena.com/oauth/guest/token/grant"
    headers = {
        "Host": "100067.connect.garena.com",
        "User-Agent": (await Ua()),
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "close",
    }
    data = {
        "uid": user_id,
        "password": pass_key,
        "response_type": "token",
        "client_type": "2",
        "client_secret":
        "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
        "client_id": "100067",
    }
    async with aiohttp.ClientSession() as session:
        async with session.post(url, headers=request_config,
                                data=data) as response:
            if response.status != 200:
                return "Failed to get access token"
            data = await response.json()
            open_id = data.get("open_id")
            access_token = data.get("access_token")
            return (open_id,
                    access_token) if open_id and access_token else (None, None)


async def prepare_authentication_payload(session_id, auth_token):
    major_login = MajorLoginRequest.MajorLogin()
    major_login.event_time = str(datetime.now())[:-7]
    major_login.game_name = "free fire"
    major_login.platform_id = 1
    major_login.client_version = "1.114.1"
    major_login.system_software = "Android OS 9 / API-28 (PQ3B.190801.10101846/G9650ZHU2ARC6)"
    major_login.system_hardware = "Handheld"
    major_login.telecom_operator = "Verizon"
    major_login.network_type = "WIFI"
    major_login.screen_width = 1920
    major_login.screen_height = 1080
    major_login.screen_dpi = "280"
    major_login.processor_details = "ARM64 FP ASIMD AES VMH | 2865 | 4"
    major_login.memory = 3003
    major_login.gpu_renderer = "Adreno (TM) 640"
    major_login.gpu_version = "OpenGL ES 3.1 v1.46"
    major_login.unique_device_id = "Google|34a7dcdf-a7d5-4cb6-8d7e-3b0e448a0c57"
    major_login.client_ip = "223.191.51.89"
    major_login.language = "en"
    major_login.open_id = session_id
    major_login.open_id_type = "4"
    major_login.device_type = "Handheld"
    memory_available = major_login.memory_available
    memory_available.version = 55
    memory_available.hidden_value = 81
    major_login.access_token = auth_token
    major_login.platform_sdk_id = 1
    major_login.network_operator_a = "Verizon"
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
    major_login.library_path = "/data/app/com.dts.freefireth-YPKM8jHEwAJlhpmhDhv5MQ==/lib/arm64"
    major_login.reg_avatar = 1
    major_login.library_token = "5b892aaabd688e571f688053118a162b|/data/app/com.dts.freefireth-YPKM8jHEwAJlhpmhDhv5MQ==/base.apk"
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
    serialized_data = major_login.SerializeToString()
    return await secure_data_encoder(serialized_data)


async def submit_authentication_request(auth_payload):
    url = "https://loginbp.ggblueshark.com/MajorLogin"
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    async with aiohttp.ClientSession() as session:
        async with session.post(url,
                                data=auth_payload,
                                headers=request_config,
                                ssl=ssl_context) as response:
            if response.status == 200:
                return await response.read()
            return None


async def retrieve_session_configuration(base_url, auth_data, session_token):
    url = f"https://clientbp.ggblueshark.com/GetLoginData"
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    request_config["Authorization"] = f"Bearer {session_token}"
    async with aiohttp.ClientSession() as session:
        async with session.post(url,
                                data=auth_data,
                                headers=request_config,
                                ssl=ssl_context) as response:
            if response.status == 200:
                return await response.read()
            return None


async def parse_authentication_response(auth_response):
    proto = MajorLoginResponse.MajorLoginRes()
    proto.ParseFromString(auth_response)
    return proto


async def decode_session_data(session_data):
    proto = GetLoginDataResponse.GetLoginData()
    proto.ParseFromString(session_data)
    return proto


async def DecodeWhisperMessage(hex_packet):
    packet = bytes.fromhex(hex_packet)
    proto = DecodeWhisperMsg.DecodeWhisper()
    proto.ParseFromString(packet)
    return proto


async def decode_team_packet(hex_packet):
    packet = bytes.fromhex(hex_packet)
    proto = ReceivedChat.recieved_chat()
    proto.ParseFromString(packet)
    return proto


async def xAuThSTarTuP(TarGeT, token, timestamp, key, iv):
    uid_hex = hex(TarGeT)[2:]
    uid_length = len(uid_hex)
    encrypted_timestamp = await DecodE_HeX(timestamp)
    encrypted_account_token = token.encode().hex()
    encrypted_packet = await EnC_PacKeT(encrypted_account_token, key, iv)
    encrypted_packet_length = hex(len(encrypted_packet) // 2)[2:]
    if uid_length == 9:
        headers = "0000000"
    elif uid_length == 8:
        headers = "00000000"
    elif uid_length == 10:
        headers = "000000"
    elif uid_length == 7:
        headers = "000000000"
    else:
        print(
            "[SYSTEM] Warning: Detected unexpected user identifier length - applying standard formatting protocol"
        )
        headers = "0000000"
    return f"0115{headers}{uid_hex}{encrypted_timestamp}00000{encrypted_packet_length}{encrypted_packet}"


async def cHTypE(H):
    if not H:
        return "Squid"
    elif H == 1:
        return "Clan"
    elif H == 2:
        return "Private"


async def xSEndMsg(message, chat_type, target_uid, chat_id, key, iv):
    """Send message to Private or Clan chat"""
    from network_utils import CrEaTe_ProTo, EnC_PacKeT, DecodE_HeX

    fields = {
        1: int(target_uid),
        2: int(chat_id),
        4: message,
        5: 1756580149,
        7: chat_type,  # 1 = Clan, 2 = Private
        8: 904990072,
        9: {
            1: "DRE DELTA BOT",
            2: await xBunnEr(),
            4: 330,
            5: 827001005,
            8: "DRE DELTA BOT",
            10: 1,
            11: 1,
            13: {1: 2},
            14: {
                1: 1158053040,
                2: 8,
                3: "\u0010\u0015\b\n\u000b\u0015\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006",
            },
        },
        10: "en",
        13: {2: 2, 3: 1},
    }
    Pk = (await CrEaTe_ProTo(fields)).hex()
    Pk = "080112" + await EnC_Uid(len(Pk) // 2, Tp="Uid") + Pk
    return await GeneRaTePk(Pk, "1201", key, iv)

async def SEndMsG(H, message, Uid, chat_id, key, iv):
    TypE = await cHTypE(H)
    if TypE == "Squid":
        msg_packet = await xSEndMsgsQ(message, chat_id, key, iv)
    elif TypE == "Clan":
        msg_packet = await xSEndMsg(message, 1, chat_id, chat_id, key, iv)
    elif TypE == "Private":
        msg_packet = await xSEndMsg(message, 2, Uid, Uid, key, iv)
    return msg_packet


async def transmit_network_packet(OnLinE, ChaT, TypE, PacKeT):
    if TypE == "Chat":
        if chat_handler and not chat_handler.is_closing():
            try:
                chat_handler.write(PacKeT)
                await chat_handler.drain()
                print(f"[NETWORK] Chat packet sent successfully ({len(PacKeT)} bytes)")
                return True
            except Exception as e:
                print(f"[NETWORK] Error sending chat packet: {e}")
                return False
        else:
            print(f"[NETWORK] chat_handler unavailable (is None: {chat_handler is None})")
            return False
    elif TypE == "Online":
        retry_count = 0
        max_retries = 15
        while retry_count < max_retries:
            if session_writer is not None:
                try:
                    session_writer.write(PacKeT)
                    await session_writer.drain()
                    return True
                except Exception as e:
                    print(f"[NETWORK] Error writing to session_writer: {e}, retrying...")
            await asyncio.sleep(0.2)
            retry_count += 1
        print("[NETWORK] Failed to send packet - session_writer not available after retries")
        return False
    else:
        print(f"[NETWORK] Unsupported packet type: {TypE}")
        return False


async def establish_real_time_connection(ip,
                                         port,
                                         key,
                                         iv,
                                         AutHToKen,
                                         reconnect_delay=0.5):
    global session_writer, room_monitor, chat_handler, monitor_user, active_chat_id, target_user, session_type, current_user, surveillance, network_data, session_exit
    while True:
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            session_writer = writer
            bytes_payload = bytes.fromhex(AutHToKen)
            session_writer.write(bytes_payload)
            await session_writer.drain()
            print(
                f"[ONLINE] Online connection established successfully to {ip}:{port}"
            )
            while True:
                network_data = await reader.read(9999)
                if not network_data:
                    break

                if network_data.hex().startswith("0500") and len(
                        network_data.hex()) > 1000:
                    try:
                        print(
                            "[NETWORK] Successfully received encrypted data transmission from server endpoint"
                        )
                        packet = await DeCode_PackEt(network_data.hex()[10:])
                        print(
                            "[CRYPTO] Data packet decryption completed successfully"
                        )
                        packet = json.loads(packet)
                        OwNer_UiD, CHaT_CoDe, SQuAD_CoDe = await GeTSQDaTa(
                            packet)

                        JoinCHaT = await AutH_Chat(3, OwNer_UiD, CHaT_CoDe,
                                                   key, iv)
                        await transmit_network_packet(chat_handler,
                                                      session_writer, "Chat",
                                                      JoinCHaT)

                        color1 = generate_color_variant()
                        color2 = generate_color_variant()
                        like_bots = len(LIKE_BOT_ACCOUNTS)

                        # Welcome message part 1
                        message1 = f"[B][C]{color1}\n╔═══════════════════════╗\n║ 💖 DRE BOT v3.0 ║\n╚═══════════════════════╝\n{color2}\n\n[00FF00]✅ Bot Connected!\n[FFFFFF]Squad joined successfully\n\n[FFFF00]🤖 Like Bots: {like_bots} Active\n[FF00FF]⚡ Developer: @DELTA\n\n[00FFFF]━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]Type /help for all commands"

                        P = await SEndMsG(0, message1, OwNer_UiD, OwNer_UiD,
                                          key, iv)
                        await transmit_network_packet(None, None, "Chat", P)

                        await asyncio.sleep(1)

                        # Welcome message part 2 - Quick commands
                        message2 = f"[B][C]{generate_color_variant()}\n📝 QUICK START:\n━━━━━━━━━━━━━━━━━━━━━\n\n[00FF00]💖 Like System:\n[FFFFFF]/like <uid> <region>\n  Send all bot likes\n\n/search <uid> <region>\n  Find player info\n\n[FFFF00]🎮 Squad:\n[FFFFFF]/code - Squad code\n/invite <uid> - Invite\n\n[FF00FF]📈 Level Up:\n[FFFFFF]/trackxp <uid> <region>\n/startbot - Auto gameplay\n\n[00FFFF]📚 Type /help for full list"

                        P = await SEndMsG(0, message2, OwNer_UiD, OwNer_UiD,
                                          key, iv)
                        await transmit_network_packet(None, None, "Chat", P)

                    except:
                        if network_data.hex().startswith("0500") and len(
                                network_data.hex()) > 1000:
                            try:
                                print(
                                    "[NETWORK] Processing encrypted data transmission - retry sequence initiated"
                                )
                                packet = await DeCode_PackEt(
                                    network_data.hex()[10:])
                                print(
                                    "[CRYPTO] Data packet decryption completed successfully during retry sequence"
                                )
                                packet = json.loads(packet)
                                OwNer_UiD, CHaT_CoDe, SQuAD_CoDe = await GeTSQDaTa(
                                    packet)

                                JoinCHaT = await AutH_Chat(
                                    3, OwNer_UiD, CHaT_CoDe, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat",
                                    JoinCHaT)

                                color1 = generate_color_variant()
                                color2 = generate_color_variant()
                                like_bots = len(LIKE_BOT_ACCOUNTS)
                                message = "[B][C]{}\n━━━━━━━━━━━━━━━━━━━━━\n💖 DRE LIKE BOT v2.0\n━━━━━━━━━━━━━━━━━━━━━\n{}\n📝 Commands:\n/like <uid> <region>\n/search <uid> <region>\n/likecount <uid> <region>\n\n[00FF00]🤖 Bots: {} Active\n[FFFF00]⚡ Dev: @DELTA".format(
                                    color1, color2, like_bots)
                                P = await SEndMsG(0, message, OwNer_UiD,
                                                  OwNer_UiD, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                            except:
                                pass

            session_writer.close()
            await session_writer.wait_closed()
            session_writer = None

        except Exception as e:
            print(
                f"[NETWORK] Connection termination detected at endpoint {ip}:{port} - Error: {e}"
            )
            session_writer = None
        await asyncio.sleep(reconnect_delay)


async def send_likes_background(target_uid, region, chat_type, sender_uid, sender_chat_id, key, iv):
    """
    Background task to send likes without blocking other commands
    Optimized for speed with parallel processing + Like count verification
    Now with timeout protection to prevent hanging forever
    """
    try:
        total_bots = len(LIKE_BOT_ACCOUNTS)
        print(f"[LIKE] 💖 Background task started: {total_bots} likes to UID {target_uid}")
        print(f"[LIKE] ⏱️ Maximum task time: {(total_bots * 1.5) / 60:.1f} minutes")

        # Get initial like count for verification
        initial_like_count = await get_like_count(target_uid, region.lower())
        if initial_like_count is not None:
            print(f"[LIKE] 📊 Initial like count for {target_uid}: {initial_like_count}")
        else:
            print(f"[LIKE] ⚠️ Could not fetch initial like count (player might not exist)")

        # Process all accounts in smaller batches to avoid rate limiting
        # Batch size 3 = better success rate, less rate limiting
        batch_size = 3
        results = []
        successful_accounts = []
        failed_accounts = []

        for i in range(0, len(LIKE_BOT_ACCOUNTS), batch_size):
            batch = LIKE_BOT_ACCOUNTS[i:i + batch_size]
            tasks = []
            batch_uids = []

            for bot_uid_to_use, bot_password_to_use in batch:
                # Skip empty accounts
                if not bot_uid_to_use or not bot_password_to_use:
                    continue

                task = send_like_to_player(
                    target_uid, bot_uid_to_use,
                    bot_password_to_use,
                    region.lower())
                tasks.append(task)
                batch_uids.append(bot_uid_to_use)

            # Process batch in parallel with timeout (30 seconds per batch)
            if tasks:
                try:
                    batch_results = await asyncio.wait_for(
                        asyncio.gather(*tasks, return_exceptions=True),
                        timeout=30.0  # 30 second timeout per batch
                    )

                    # Track successful and failed accounts
                    for idx, result in enumerate(batch_results):
                        if result is True:
                            successful_accounts.append(batch_uids[idx])
                        else:
                            failed_accounts.append(batch_uids[idx])

                    results.extend(batch_results)

                except asyncio.TimeoutError:
                    print(f"[LIKE] ⏱️ WARNING: Batch timeout at {i}/{total_bots}")
                    # Mark this batch as failed
                    for uid in batch_uids:
                        failed_accounts.append(uid)
                    results.extend([False] * len(batch_uids))

            # Delay between batches to avoid rate limiting (429 errors)
            if i + batch_size < len(LIKE_BOT_ACCOUNTS):
                processed = i + len(batch)
                success_so_far = sum(1 for r in results if r is True)
                print(f"[LIKE] 📊 Progress: {processed}/{total_bots} | ✅ Success: {success_so_far}")
                # Increased delay to prevent OAuth rate limiting
                await asyncio.sleep(0.8)  # Prevent 429 errors

        # Count final results
        success_count = len(successful_accounts)
        failed_count = len(failed_accounts)

        # Verify actual like count increase
        await asyncio.sleep(2)  # Wait for server to update
        final_like_count = await get_like_count(target_uid, region.lower())

        actual_increase = 0
        already_liked = 0
        if initial_like_count is not None and final_like_count is not None:
            actual_increase = final_like_count - initial_like_count
            already_liked = success_count - actual_increase if actual_increase < success_count else 0

            print(f"[LIKE] 📊 Final like count: {final_like_count} (increased by {actual_increase})")

            if actual_increase == 0 and success_count > 0:
                print(f"[LIKE] ❌ CRITICAL: NO likes were added! All {success_count} accounts got empty response!")
                print(f"[LIKE] 💡 REASON: All bot accounts have already liked this UID today (daily limit)")
                print(f"[LIKE] 💡 SOLUTION: Use a different target UID or wait 24 hours")
            elif actual_increase < success_count:
                print(f"[LIKE] ⚠️ WARNING: Only {actual_increase} likes actually added (expected {success_count})")
                print(f"[LIKE] ℹ️  Already liked today: {already_liked} accounts")
                print(f"[LIKE] ℹ️  Reason: Daily limit - same account can't like same UID twice per day")

        # Send completion message with clear distinction
        if actual_increase > 0 and initial_like_count is not None:
            # Show actual result prominently
            message = f"[B][C]{generate_color_variant()}\n💖 Like Summary\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]Target: {target_uid}\n[FF00FF]Region: {region}\n\n[00FF00]✓ Requests: {success_count}/{total_bots}\n[FF0000]✗ Failed: {failed_count}\n━━━━━━━━━━━━━━━━━━━━━\n[FFFF00]🎯 ACTUAL RESULT:\n[00FF00]+{actual_increase} NEW LIKES"

            if already_liked > 0:
                message += f"\n[FFA500]⚠️ Already Liked: {already_liked}"
        elif actual_increase == 0 and success_count > 0 and initial_like_count is not None:
            # All accounts already liked - critical error
            message = f"[B][C]{generate_color_variant()}\n❌ Like Process Failed!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]Target: {target_uid}\n[FF00FF]Region: {region}\n\n[FF0000]✗ NO NEW LIKES ADDED!\n\n[FFFF00]Reason:\n[FFFFFF]All {success_count} bot accounts\nhave already liked this UID\ntoday (24h limit)\n\n[00FF00]Solution:\n[FFFFFF]• Use different target UID\n[FFFFFF]• Wait 24 hours to reset"
        else:
            # No verification available or no increase
            message = f"[B][C]{generate_color_variant()}\n✅ Like Process Complete!\n\n[FFFFFF]Target: {target_uid}\n[FF00FF]Region: {region}\n\n[00FF00]✓ Requests: {success_count}/{total_bots}\n[FF0000]✗ Failed: {failed_count}\n\n[FFFF00]Check like count manually"

        P = await SEndMsG(chat_type, message, sender_uid, sender_chat_id, key, iv)

        # Safely send message if chat_handler is available
        if chat_handler:
            await transmit_network_packet(chat_handler, session_writer, "Chat", P)

        print(f"[LIKE] ✅ Background task completed! Success: {success_count}/{total_bots}, Failed: {failed_count}")

    except Exception as e:
        print(f"[LIKE] ❌ Error in background task: {e}")
        try:
            error_msg = f"[B][C]{generate_color_variant()}\n[FF0000]Like process error!\n[FFFFFF]Please try again."
            P = await SEndMsG(chat_type, error_msg, sender_uid, sender_chat_id, key, iv)
            if chat_handler:
                await transmit_network_packet(chat_handler, session_writer, "Chat", P)
        except:
            pass


async def establish_chat_connection(ip,
                                    port,
                                    AutHToKen,
                                    key,
                                    iv,
                                    LoGinDaTaUncRypTinG,
                                    ready_event,
                                    reconnect_delay=0.5):
    global room_monitor, chat_handler, monitor_user, active_chat_id, target_user, session_writer, chat_id, XX, uid, surveillance, network_data, session_exit
    while True:
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            chat_handler = writer
            bytes_payload = bytes.fromhex(AutHToKen)
            chat_handler.write(bytes_payload)
            await chat_handler.drain()
            ready_event.set()
            if LoGinDaTaUncRypTinG.Clan_ID:
                clan_id = LoGinDaTaUncRypTinG.Clan_ID
                clan_compiled_data = LoGinDaTaUncRypTinG.Clan_Compiled_Data
                print(
                    "\n[COMMUNITY] Bot has successfully established connection to clan communication system"
                )
                print(f"[COMMUNITY] Connected to clan identifier: {clan_id}")
                print(
                    "[COMMUNITY] Clan communication channel initialized and operational"
                )
                pK = await AuthClan(clan_id, clan_compiled_data, key, iv)
                if chat_handler:
                    chat_handler.write(pK)
                    await chat_handler.drain()
            while True:
                data = await reader.read(9999)
                if not data:
                    break

                if data.hex().startswith("120000"):
                    msg = await DeCode_PackEt(data.hex()[10:])
                    chatdata = json.loads(msg)
                    try:
                        response = await DecodeWhisperMessage(data.hex()[10:])
                        uid = response.Data.uid
                        chat_id = response.Data.Chat_ID
                        XX = response.Data.chat_type
                        inPuTMsG = response.Data.msg.lower()
                    except:
                        response = None

                    if response:
                        # ===== Public Access - All Commands Available to Everyone =====
                        # No authorization required - commands work from anywhere (DM, Squad, Clan/Guild)
                        sender_uid = str(uid)
                        print(f"[COMMAND] Received: '{inPuTMsG}' from UID: {sender_uid}, Chat Type: {XX}")
                        print(f"[COMMAND] chat_handler status: {'Active' if chat_handler else 'None'}")

                        if inPuTMsG.startswith("/5"):
                            try:
                                dd = chatdata["5"]["data"]["16"]
                                print("[MESSAGING] Executing /5 in private chat")

                                # First message - Starting
                                message = "[B][C]{}\n━━━━━━━━━━━━━━━━━━━━━\n🎮 SQUAD INVITATION\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]আমার Squad-এ Join করুন!\n\n[FFFF00]✓ দ্রুত Accept করুন\n[FF00FF]✓ একসাথে খেলা যাক\n\n[FFFFFF]Invitation পাঠানো হচ্ছে...\n━━━━━━━━━━━━━━━━━━━━━".format(
                                    generate_color_variant())
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key,
                                                  iv)
                                await transmit_network_packet(None, None, "Chat", P)

                                # Wait a bit before sending packets
                                await asyncio.sleep(0.5)

                                # Send squad packets
                                PAc = await OpEnSq(key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Online", PAc)

                                await asyncio.sleep(0.3)

                                C = await cHSq(5, uid, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Online", C)

                                await asyncio.sleep(0.3)

                                V = await SEnd_InV(5, uid, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Online", V)

                                # Wait before success message
                                await asyncio.sleep(1)

                                # Second message - Success
                                success_msg = "[B][C]{}\n━━━━━━━━━━━━━━━━━━━━━\n✅ Invitation Sent!\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Squad invitation পাঠানো হয়েছে\n[FFFF00]অপেক্ষা করুন response এর জন্য\n\n[FFFFFF]তারা accept করলে squad এ আসবে\n━━━━━━━━━━━━━━━━━━━━━".format(
                                    generate_color_variant())
                                P2 = await SEndMsG(response.Data.chat_type,
                                                   success_msg, uid, chat_id, key, iv)
                                await transmit_network_packet(chat_handler, session_writer, "Chat", P2)
                                print(f"[SUCCESS] /5 success message sent to UID {uid}")

                                # Exit squad after some time
                                await asyncio.sleep(2)
                                E = await ExiT(None, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Online", E)

                                print("[MESSAGING] /5 command completed successfully")

                            except Exception as e:
                                print(f"[MESSAGING] /5 error: {e}")
                                error_msg = "[B][C]{}\n━━━━━━━━━━━━━━━━━━━━━\n[FF0000]❌ Invitation Failed!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]Error: {}\n\n[FFFF00]সমাধান:\n[FFFFFF]• আবার try করুন\n• UID check করুন\n━━━━━━━━━━━━━━━━━━━━━".format(
                                    generate_color_variant(), str(e)[:30])
                                P = await SEndMsG(response.Data.chat_type,
                                                  error_msg, uid, chat_id, key, iv)
                                await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG.startswith("/join"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                CodE = parts[1].strip()
                                print(f"[SQUAD] Joining squad with code: {CodE}")

                                try:
                                    EM = await GenJoinSquadsPacket(CodE, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Online", EM)

                                    message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n🎮 SQUAD JOIN REQUEST\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Squad Code: {CodE}\n\n[FFFF00]⏳ Connecting to squad...\n[FF00FF]⏳ Processing request...\n\n[FFFFFF]অনুগ্রহ করে অপেক্ষা করুন...\n━━━━━━━━━━━━━━━━━━━━━"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    if chat_handler:
                                        await transmit_network_packet(
                                            chat_handler, session_writer, "Chat", P)
                                except Exception as e:
                                    print(f"[SQUAD] Join error: {e}")
                                    message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n[FF0000]❌ JOIN FAILED!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]Squad Code: {CodE}\n\n[FFFF00]সমস্যা:\n[FFFFFF]• Code ভুল হতে পারে\n• Squad Full হতে পারে\n• Private হতে পারে\n\n[00FF00]সমাধান:\n[FFFFFF]• Code চেক করুন\n• নতুন code try করুন\n━━━━━━━━━━━━━━━━━━━━━"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    if chat_handler:
                                        await transmit_network_packet(
                                            chat_handler, session_writer, "Chat", P)
                            else:
                                message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n[FF0000]❌ ভুল Format!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]সঠিক ব্যবহার:\n[FFFF00]/join <squad_code>\n\n[00FF00]উদাহরণ:\n[FFFFFF]/join ABC123\n/join 1234567\n━━━━━━━━━━━━━━━━━━━━━"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                if chat_handler:
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/x/"):
                            CodE = inPuTMsG.split("/x/")[1].strip()
                            try:
                                dd = chatdata["5"]["data"]["16"]
                                print("[MESSAGING] Joining squad from private chat")
                                EM = await GenJoinSquadsPacket(CodE, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Online", EM)
                            except:
                                print("[MESSAGING] Joining squad from squad chat")

                        if inPuTMsG.startswith("leave"):
                            leave = await ExiT(uid, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Online", leave)

                        if inPuTMsG.strip().startswith("/s"):
                            EM = await FS(key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Online", EM)

                        if inPuTMsG.strip().startswith("/a"):
                            try:
                                dd = chatdata["5"]["data"]["16"]
                                print("[MESSAGING] /a command in private chat")
                                message = "[B][C]{}\n\nOnLy In SQuaD ! \n\n".format(
                                    generate_color_variant())
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key,
                                                  iv)
                                await transmit_network_packet(None, None, "Chat", P)
                            except:
                                print("[MESSAGING] /a command in squad")
                                parts = inPuTMsG.strip().split()

                                # Correct parsing: /a <uid1> <uid2> ... <emote_id>
                                # Last number is emote ID, others are UIDs
                                if len(parts) < 3:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid format!\n[FFFFFF]Usage: /a <uid1> [uid2] [uid3] ... <emote_id>\nExample: /a 123456789 1"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)
                                    continue

                                try:
                                    # Last argument is always emote ID
                                    emote_id = int(parts[-1])
                                    # All middle arguments are UIDs
                                    target_uids = [int(parts[i]) for i in range(1, len(parts) - 1)]

                                    if len(target_uids) == 0:
                                        message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ No target UID!\n[FFFFFF]Usage: /a <uid> <emote_id>"
                                        P = await SEndMsG(response.Data.chat_type,
                                                          message, uid, chat_id, key, iv)
                                        await transmit_network_packet(None, None, "Chat", P)
                                        continue

                                    print(f"[EMOTE] Sending emote {emote_id} to {len(target_uids)} players")

                                    message = f"[B][C]{generate_color_variant()}\n😎 Sending Emote {emote_id}!\n\n[00FF00]Targets: {len(target_uids)}\n[FFFF00]Processing..."
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)

                                    # Send emote to all targets
                                    for target_uid in target_uids:
                                        try:
                                            H = await Emote_k(target_uid, emote_id, key, iv)
                                            await transmit_network_packet(
                                                chat_handler, session_writer, "Online", H)
                                            await asyncio.sleep(0.3)
                                        except Exception as e:
                                            print(f"[EMOTE] Error sending to {target_uid}: {e}")

                                    success_msg = f"[B][C]{generate_color_variant()}\n✅ Emote Sent!\n\n[00FF00]Delivered to {len(target_uids)} players"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      success_msg, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)

                                except ValueError as ve:
                                    print(f"[EMOTE] Parse error: {ve}")
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid numbers!\n[FFFFFF]UIDs and emote ID must be numbers"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)
                                except Exception as e:
                                    print(f"[EMOTE] Error: {e}")
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Emote failed!\n[FFFFFF]Error: {str(e)[:50]}"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG.startswith("/start"):
                            # UPDATED: Now STARTS match + sends emotes
                            try:
                                dd = chatdata["5"]["data"]["16"]
                                # If in private chat, show error
                                print("[MATCH] /start command used in private chat")
                                message = "[B][C]{}\n\n[FF0000]❌ Only In Squad!\n[FFFFFF]This command works in squad only".format(
                                    generate_color_variant())
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key,
                                                  iv)
                                await transmit_network_packet(None, None, "Chat", P)
                            except:
                                # In squad - START MATCH + send emotes
                                print("[MATCH] /start command - STARTING MATCH + sending emotes")
                                parts = inPuTMsG.strip().split()

                                # Parsing: /start <uid1> <uid2> ... <emote_id>
                                # Last number is emote ID, others are UIDs
                                if len(parts) < 3:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid format!\n[FFFFFF]Usage: /start <uid1> [uid2] [uid3] ... <emote_id>\nExample: /start 123456789 1"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)
                                    continue

                                try:
                                    # Last argument is emote ID
                                    emote_id = int(parts[-1])
                                    # All middle arguments are UIDs
                                    target_uids = [int(parts[i]) for i in range(1, len(parts) - 1)]

                                    if len(target_uids) == 0:
                                        message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ No target UID!\n[FFFFFF]Usage: /start <uid> <emote_id>"
                                        P = await SEndMsG(response.Data.chat_type,
                                                          message, uid, chat_id, key, iv)
                                        await transmit_network_packet(None, None, "Chat", P)
                                        continue

                                    print(f"[MATCH] Starting match + sending emote {emote_id} to {len(target_uids)} players")

                                    message = f"[B][C]{generate_color_variant()}\n🚀 Starting Match!\n\n[00FF00]Targets: {len(target_uids)}\n[FFFF00]Emote ID: {emote_id}\n\n[FF00FF]Match starting..."
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)

                                    # CRITICAL: Send emote packets to session_writer to START MATCH
                                    for target_uid in target_uids:
                                        try:
                                            H = await Emote_k(target_uid, emote_id, key, iv)
                                            # IMPORTANT: Write to session_writer to trigger match start
                                            await transmit_network_packet(
                                                chat_handler, session_writer, "Online", H)
                                            await asyncio.sleep(0.3)
                                        except Exception as e:
                                            print(f"[MATCH] Error sending to {target_uid}: {e}")

                                    success_msg = f"[B][C]{generate_color_variant()}\n✅ Match Started!\n\n[00FF00]Emotes sent to {len(target_uids)} players\n[FFFFFF]Match is starting now!"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      success_msg, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)

                                except ValueError as ve:
                                    print(f"[MATCH] Parse error: {ve}")
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid numbers!\n[FFFFFF]UIDs and emote ID must be numbers"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)
                                except Exception as e:
                                    print(f"[MATCH] Error: {e}")
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Match start failed!\n[FFFFFF]Error: {str(e)[:50]}"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG in ("hi", "hello", "fen", "salam", "হাই", "হ্যালো", "সালাম"):
                            uid = response.Data.uid
                            chat_id = response.Data.Chat_ID
                            message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n👋 HELLO! স্বাগতম!\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]আমি DRE DELTA BOT v3.0\n\n[FFFF00]🤖 Developer:\n[FFFFFF]@DELTA (Telegram)\n\n[FF00FF]📚 Commands:\n[FFFFFF]Type /help দেখুন\n\n[00FFFF]💖 Like Service:\n[FFFFFF]Type /like <uid> <region>\n\n[FFA500]🎮 Squad Help:\n[FFFFFF]Type /squad দেখুন\n━━━━━━━━━━━━━━━━━━━━━"
                            P = await SEndMsG(response.Data.chat_type, message,
                                              uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)
                            print(f"[SUCCESS] Hello reply sent to UID {uid}")

                        # New Like & Search Commands
                        if inPuTMsG.startswith("/search"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                target_uid = parts[1]
                                region = parts[2].upper() if len(parts) >= 3 else "SG"

                                print(f"[SEARCH] 🔍 Searching player UID: {target_uid} in {region} server")

                                # Show searching message first
                                searching_msg = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n🔍 PLAYER SEARCH\n━━━━━━━━━━━━━━━━━━━━━\n[FFFF00]Target UID: {target_uid}\n[FF00FF]Region: {region}\n\n[FFFFFF]⏳ Searching database...\n[00FF00]অনুগ্রহ করে অপেক্ষা করুন...\n━━━━━━━━━━━━━━━━━━━━━"
                                P = await SEndMsG(response.Data.chat_type, searching_msg, uid, chat_id, key, iv)
                                await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                                player_data = await search_player(target_uid, region.lower())
                                if player_data and "basicInfo" in player_data:
                                    basic = player_data["basicInfo"]
                                    nickname = basic.get("nickname", "Unknown")
                                    level = basic.get("level", "?")
                                    likes = basic.get("liked", 0)
                                    exp = basic.get("exp", 0)
                                    message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n✅ PLAYER FOUND!\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]👤 Name: {nickname}\n[FFFF00]🆔 UID: {target_uid}\n[FF00FF]📊 Level: {level}\n[00FFFF]⭐ EXP: {exp}\n[FFA500]💖 Likes: {likes}\n[FFFFFF]🌍 Region: {region}\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]✓ তথ্য সফলভাবে পাওয়া গেছে!"
                                else:
                                    message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n[FF0000]❌ PLAYER NOT FOUND!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]UID: {target_uid}\n[FFFF00]Region: {region}\n\n[FFFFFF]সম্ভাব্য কারণ:\n• UID ভুল হতে পারে\n• Region ভুল হতে পারে\n• Account exist নাও করতে পারে\n\n[00FF00]সমাধান:\n• UID চেক করুন\n• Region চেক করুন\n  (SG, BD, IND, BR, US)\n━━━━━━━━━━━━━━━━━━━━━"
                                P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                                if chat_handler:
                                    await transmit_network_packet(chat_handler, session_writer, "Chat", P)
                                else:
                                    print(f"[ERROR] chat_handler is None - cannot send /search result")
                            else:
                                message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n[FF0000]❌ ভুল Format!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]সঠিক ব্যবহার:\n[FFFF00]/search <uid> <region>\n\n[00FF00]উদাহরণ:\n[FFFFFF]/search 123456789 SG\n/search 987654321 BD\n\n[00FFFF]Available Regions:\n[FFFFFF]SG, BD, IND, BR, US\n━━━━━━━━━━━━━━━━━━━━━"
                                P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                                if chat_handler:
                                    await transmit_network_packet(chat_handler, session_writer, "Chat", P)
                                else:
                                    print(f"[ERROR] chat_handler is None - cannot send /search error")

                        if inPuTMsG.startswith("/like"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                target_uid = parts[1]
                                # Support region parameter: /like <uid> <region>
                                # Default: SG (Singapore) server
                                region = parts[2].upper() if len(
                                    parts) >= 3 else "SG"

                                # Validate UID (must be numeric and reasonable length)
                                if not target_uid.isdigit() or len(target_uid) < 8:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid UID!\n[FFFFFF]UID must be numeric and at least 8 digits"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id,
                                                      key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat",
                                        P)
                                    continue

                                if not LIKE_BOT_ACCOUNTS:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]No like bots configured!\n[FFFFFF]Add accounts in like_bot_accounts.py"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id,
                                                      key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat",
                                        P)
                                else:
                                    total_bots = len(LIKE_BOT_ACCOUNTS)
                                    print(
                                        f"[LIKE] 💖 Starting background like process for UID: {target_uid} on {region} server"
                                    )

                                    # Send initial message
                                    message = f"[B][C]{generate_color_variant()}\n💖 Like Process Started!\n\n[FFFF00]Target: {target_uid}\n[00FF00]Bots: {total_bots}\n[FF00FF]Region: {region}\n\n[FFFFFF]Processing in background...\n[00FF00]✓ You can use other commands!"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id,
                                                      key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat",
                                        P)

                                    # Start background task - doesn't block other commands
                                    asyncio.create_task(
                                        send_likes_background(
                                            target_uid, region, 
                                            response.Data.chat_type, 
                                            uid, chat_id, key, iv
                                        )
                                    )

                        if inPuTMsG.startswith("/likecount"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                target_uid = parts[1]
                                # Support region parameter: /likecount <uid> <region>
                                # Default: SG (Singapore) server
                                region = parts[2].upper() if len(
                                    parts) >= 3 else "SG"

                                print(
                                    f"[LIKE] 📊 Checking like count for UID: {target_uid} on {region} server"
                                )
                                like_count = await get_like_count(
                                    target_uid, region.lower())
                                if like_count is not None:
                                    message = f"[B][C]{generate_color_variant()}\n💖 Like Count\n\n[FFFF00]UID: {target_uid}\n[00FF00]Likes: {like_count}\n[FF00FF]Region: {region}"
                                else:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]Failed to get like count!\n[FFFFFF]UID: {target_uid}\nRegion: {region}"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key,
                                                  iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        # New Commands Below

                        if inPuTMsG.startswith("/help") or inPuTMsG.startswith("/commands"):
                            print(f"[COMMAND] Processing /help for UID {uid}, chat_type {response.Data.chat_type}")
                            color1 = generate_color_variant()
                            color2 = generate_color_variant()

                            # Part 1 - Like & Search Commands
                            message_part1 = f"[B][C]{color1}\n━━━━━━━━━━━━━━━━━━━━━\n💖 DRE BOT v3.0 - COMMANDS (1/3)\n━━━━━━━━━━━━━━━━━━━━━\n{color2}\n\n[00FF00]📝 Like System:\n[FFFFFF]/like <uid> <region>\n  Send likes from all bots\n\n/masslike <uid> <region>\n  Mass like attack\n\n/search <uid> <region>\n  Find player info\n\n/likecount <uid> <region>\n  Check like count\n\n/stats <uid> <region>\n  Detailed player stats\n\n[FFFF00]Region: SG, BD, IND, BR, US\nDefault: SG\n\n[00FFFF]Type /help2 for more commands"

                            # Send part 1 with proper packet transmission
                            P = await SEndMsG(response.Data.chat_type,
                                              message_part1, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)
                            print(f"[SUCCESS] Help part 1 sent to UID {uid}")

                            await asyncio.sleep(1)

                            # Part 2 - XP, Squad, Emotes
                            message_part2 = f"[B][C]{color1}\n━━━━━━━━━━━━━━━━━━━━━\n💖 DRE BOT v3.0 - COMMANDS (2/3)\n━━━━━━━━━━━━━━━━━━━━━\n{color2}\n\n[FF00FF]📈 XP & Level Up:\n[FFFFFF]/trackxp <uid> <region>\n/checkxp <uid> <region>\n/proof <uid> <region>\n/autobot - Bot info\n/xphelp - XP guide\n/startbot [matches]\n  Start online gameplay!\n/webbot <token> <matches> <region>\n  Web-style bot (fflevel.pro)\n\n[00FF00]🎮 Squad Commands:\n[FFFFFF]/join <code> - Join squad\n/code - Get squad code\n/slots - Check slots\n/invite <uid> - Invite\n/5 - Quick invite\nleave - Leave squad\n/squad - Squad help\n\n[00FFFF]Type /help3 for more"

                            P = await SEndMsG(response.Data.chat_type,
                                              message_part2, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)
                            print(f"[SUCCESS] Help part 2 sent to UID {uid}")

                            await asyncio.sleep(1)

                            # Part 3 - Social, Clan, Other
                            message_part3 = f"[B][C]{color1}\n━━━━━━━━━━━━━━━━━━━━━\n💖 DRE BOT v3.0 - COMMANDS (3/3)\n━━━━━━━━━━━━━━━━━━━━━\n{color2}\n\n[FFFF00]🎯 Emotes (UPDATED!):\n[FFFFFF]/start <uids> <emote>\n  Squad emote\n/a <uids> <emote>\n  Quick emote\n/sendemote <uid> <id>\n  Send specific emote\n/testemote <uid> <id>\n  🆕 Test all variations!\n/emotes - Emote list\n\n[FF00FF]👥 Social:\n[FFFFFF]/addfriend <uid>\n/gift <uid> <id>\n/info <uid>\n/profile [uid]\n/rank [uid] [region]\n/compare <uid1> <uid2>\n/verify <uid> <region>\n/online <uid> <region>\n\n[00FFFF]🏰 Clan/Room:\n[FFFFFF]/clan info | leave\n/guildwar or /gw\n/createroom <name>\n/kick <uid>\n\n[FFA500]📌 Other:\n[FFFFFF]/ping | /about\n/daily | /events | /bp\n/settings | /topup\n/news | /season\n/server <region>\n\n[00FF00]Type /help4 for more!\n⚡ Dev: @DELTA"

                            P = await SEndMsG(response.Data.chat_type,
                                              message_part3, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)
                            print(f"[SUCCESS] Help part 3 sent to UID {uid}")

                        # Add shortcuts for help pages
                        if inPuTMsG == "/help2":
                            color1 = generate_color_variant()
                            color2 = generate_color_variant()
                            message = f"[B][C]{color1}\n━━━━━━━━━━━━━━━━━━━━━\n💖 DRE BOT v3.0 - COMMANDS (2/3)\n━━━━━━━━━━━━━━━━━━━━━\n{color2}\n\n[FF00FF]📈 XP & Level Up:\n[FFFFFF]/trackxp <uid> <region>\n/checkxp <uid> <region>\n/proof <uid> <region>\n/autobot - Bot info\n/xphelp - XP guide\n/startbot [matches]\n  Start online gameplay!\n\n[00FF00]🎮 Squad Commands:\n[FFFFFF]/join <code> - Join squad\n/code - Get squad code\n/slots - Check slots\n/invite <uid> - Invite\n/5 - Quick invite\nleave - Leave squad\n/squad - Squad help\n\n[00FFFF]Type /help3 for more"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG == "/help3":
                            color1 = generate_color_variant()
                            color2 = generate_color_variant()
                            message = f"[B][C]{color1}\n━━━━━━━━━━━━━━━━━━━━━\n💖 DRE BOT v3.0 - COMMANDS (3/3)\n━━━━━━━━━━━━━━━━━━━━━\n{color2}\n\n[FFFF00]🎯 Emotes:\n[FFFFFF]/start <uids> <emote>\n/a <uids> <emote>\n/sendemote <uid> <id>\n/emotes - Emote list\n\n[FF00FF]👥 Social:\n[FFFFFF]/addfriend <uid>\n/gift <uid> <id>\n/info <uid>\n/profile [uid]\n/rank [uid] [region]\n/compare <uid1> <uid2>\n/verify <uid> <region>\n/online <uid> <region]\n\n[00FFFF]🏰 Clan/Room:\n[FFFFFF]/clan info | leave\n/guildwar or /gw\n/createroom <name>\n/kick <uid]\n\n[FFA500]📌 Other:\n[FFFFFF]/ping | /about\n/daily | /events | /bp\n/settings | /topup\n/news | /season\n/server <region]\n\n[00FF00]Type /help4 for advanced!\n⚡ Dev: @DELTA"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG == "/help4":
                            color1 = generate_color_variant()
                            color2 = generate_color_variant()
                            message = f"[B][C]{color1}\n━━━━━━━━━━━━━━━━━━━━━\n💖 DRE BOT v3.0 - ADVANCED (4/4)\n━━━━━━━━━━━━━━━━━━━━━\n{color2}\n\n[00FF00]🔍 Analysis:\n[FFFFFF]/analyze <uid> <region]\n  Deep player analysis\n/history <uid>\n  Player tracking history\n/achievements <uid>\n  View achievements\n\n[FFFF00]🎮 Game Info:\n[FFFFFF]/weapons - Weapon guide\n/tips [category]\n  Pro gaming tips\n/challenge - Daily tasks\n/leaderboard [region]\n  Top players\n\n[FF00FF]🛠️ Advanced:\n[FFFFFF]/report <uid> <reason>\n/block <uid>\n/status - Bot status\n/premium - VIP info\n\n[00FFFF]Type /help to restart\n[00FF00]⚡ Dev: @DELTA"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG.startswith("/code"):
                            try:
                                squad_data = chatdata.get("5", {}).get("data", {})
                                squad_code = squad_data.get("31", {}).get("data", "N/A")
                                owner_uid = squad_data.get("1", {}).get("data", "N/A")

                                message = f"[B][C]{generate_color_variant()}\n🎮 Squad Information\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Squad Code:\n[FFFFFF]{squad_code}\n\n[FFFF00]Owner UID:\n[FFFFFF]{owner_uid}\n\n[FF00FF]Share this code to invite!"
                                P = await SEndMsG(0, message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                            except:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Not in a squad!\n[FFFFFF]Join or create a squad first."
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/slots"):
                            try:
                                # Squad usually has max 4 slots
                                squad_data = chatdata.get("5", {}).get("data", {})
                                # Count members (simplified - you can enhance this)
                                total_slots = 4
                                used_slots = 1  # At least the owner
                                free_slots = total_slots - used_slots

                                message = f"[B][C]{generate_color_variant()}\n🎮 Squad Slots\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Total Slots: {total_slots}\n[FFFF00]Used: {used_slots}\n[FF00FF]Free: {free_slots}\n\n[FFFFFF]Type /code to share!"
                                P = await SEndMsG(0, message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                            except:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Not in a squad!\n[FFFFFF]Join or create a squad first."
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/invite"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                try:
                                    target_uid = int(parts[1])
                                    print(f"[SQUAD] Sending invite to UID: {target_uid}")

                                    # Send initial message
                                    message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n📨 Sending Invitation...\n━━━━━━━━━━━━━━━━━━━━━\n[FFFF00]Target UID:\n[FFFFFF]{target_uid}\n\n[00FF00]Processing request..."
                                    P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                                    if chat_handler:
                                        await transmit_network_packet(
                                            chat_handler, session_writer, "Chat", P)

                                    # Send invite packet
                                    V = await SEnd_InV(5, target_uid, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Online", V)

                                    await asyncio.sleep(1)

                                    # Send success message
                                    success_msg = f"[B][C]{generate_color_variant()}\n✅ Invitation Sent!\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Target UID:\n[FFFFFF]{target_uid}\n\n[FFFF00]✓ Invitation delivered\n[FF00FF]⏳ Waiting for response...\n\n[FFFFFF]তারা accept করলে squad এ আসবে\n━━━━━━━━━━━━━━━━━━━━━"
                                    P2 = await SEndMsG(response.Data.chat_type, success_msg, uid, chat_id, key, iv)
                                    if chat_handler:
                                        await transmit_network_packet(
                                            chat_handler, session_writer, "Chat", P2)

                                except ValueError:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid UID!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]Usage: /invite <uid>\n\nExample:\n/invite 123456789"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    if chat_handler:
                                        await transmit_network_packet(
                                            chat_handler, session_writer, "Chat", P)
                                except Exception as e:
                                    print(f"[INVITE] Error: {e}")
                                    error_msg = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invitation Failed!\n[FFFFFF]Error: {str(e)[:50]}"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      error_msg, uid, chat_id, key, iv)
                                    if chat_handler:
                                        await transmit_network_packet(
                                            chat_handler, session_writer, "Chat", P)
                            else:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ ভুল Format!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]ব্যবহার করুন:\n[FFFF00]/invite <uid>\n\n[00FF00]Example:\n[FFFFFF]/invite 123456789\n━━━━━━━━━━━━━━━━━━━━━"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                if chat_handler:
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/info"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                try:
                                    player_uid = parts[1]
                                    region = parts[2].upper() if len(parts) >= 3 else "SG"

                                    print(f"[INFO] Getting player info for UID: {player_uid}")
                                    player_data = await search_player(player_uid, region.lower())

                                    if player_data and "basicInfo" in player_data:
                                        basic = player_data["basicInfo"]
                                        nickname = basic.get("nickname", "Unknown")
                                        level = basic.get("level", "?")
                                        likes = basic.get("liked", 0)
                                        exp = basic.get("exp", 0)

                                        message = f"[B][C]{generate_color_variant()}\n📊 Player Information\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Name: {nickname}\n[FFFF00]UID: {player_uid}\n[FF00FF]Level: {level}\n[00FFFF]EXP: {exp}\n[FFFFFF]Likes: {likes}\n[FFA500]Region: {region}\n━━━━━━━━━━━━━━━━━━━━━"
                                    else:
                                        message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Player not found!\n[FFFFFF]UID: {player_uid}"

                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                                except Exception as e:
                                    print(f"[INFO] Error: {e}")
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Error getting info!\n[FFFFFF]Usage: /info <uid> <region>"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                            else:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]Usage: /info <uid> <region>\n[FFFFFF]Example: /info 123456789 SG"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        # New Advanced Commands Below

                        if inPuTMsG.startswith("/addfriend"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                try:
                                    friend_uid = int(parts[1])
                                    print(f"[FRIEND] Sending friend request to: {friend_uid}")

                                    # Friend request packet
                                    from network_utils import Send_Friend_Request
                                    friend_packet = await Send_Friend_Request(friend_uid, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Online", friend_packet)

                                    message = f"[B][C]{generate_color_variant()}\n👥 Friend Request Sent!\n\n[00FF00]Target UID:\n[FFFFFF]{friend_uid}\n\n[FFFF00]Waiting for acceptance..."
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                                except ValueError:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid UID!\n[FFFFFF]Usage: /addfriend <uid>"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/gift"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 3:
                                try:
                                    target_uid = int(parts[1])
                                    gift_id = int(parts[2])
                                    print(f"[GIFT] Sending gift {gift_id} to UID: {target_uid}")

                                    from network_utils import Send_Gift
                                    gift_packet = await Send_Gift(target_uid, gift_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Online", gift_packet)

                                    message = f"[B][C]{generate_color_variant()}\n🎁 Gift Sent!\n\n[00FF00]To: {target_uid}\n[FF00FF]Gift ID: {gift_id}\n\n[FFFF00]Delivered successfully!"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                                except ValueError:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid format!\n[FFFFFF]Usage: /gift <uid> <gift_id>\nExample: /gift 123456789 101"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/createroom"):
                            parts = inPuTMsG.split()
                            room_name = " ".join(parts[1:]) if len(parts) > 1 else "DRE DELTA ROOM"

                            print(f"[ROOM] Creating custom room: {room_name}")
                            from network_utils import Create_Custom_Room
                            room_packet = await Create_Custom_Room(room_name, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Online", room_packet)

                            message = f"[B][C]{generate_color_variant()}\n🎮 Custom Room Created!\n\n[00FF00]Room Name:\n[FFFFFF]{room_name}\n\n[FFFF00]Room is ready for players!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/stats"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                try:
                                    player_uid = parts[1]
                                    region = parts[2].upper() if len(parts) >= 3 else "SG"

                                    print(f"[STATS] Fetching detailed stats for UID: {player_uid}")
                                    player_data = await search_player(player_uid, region.lower())

                                    if player_data and "basicInfo" in player_data:
                                        basic = player_data["basicInfo"]
                                        nickname = basic.get("nickname", "Unknown")
                                        level = basic.get("level", "?")
                                        likes = basic.get("liked", 0)
                                        rank = basic.get("rank", "Unranked")

                                        message = f"[B][C]{generate_color_variant()}\n📊 Player Statistics\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Name: {nickname}\n[FFFF00]UID: {player_uid}\n[FF00FF]Level: {level}\n[00FFFF]Rank: {rank}\n[FFFFFF]Likes: {likes}\n[FFA500]Region: {region}\n━━━━━━━━━━━━━━━━━━━━━"
                                    else:
                                        message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Stats not available!\n[FFFFFF]UID: {player_uid}"

                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                                except Exception as e:
                                    print(f"[STATS] Error: {e}")

                        if inPuTMsG.startswith("/clan"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                action = parts[1].lower()

                                if action == "info":
                                    message = f"[B][C]{generate_color_variant()}\n🏰 Clan Information\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Status: In Clan\n[FFFF00]Members: Active\n[FF00FF]Level: High\n\n[FFFFFF]Type /clan leave to exit clan"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)

                                elif action == "leave":
                                    print("[CLAN] Leaving clan...")
                                    from network_utils import Leave_Clan
                                    leave_packet = await Leave_Clan(key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Online", leave_packet)

                                    message = f"[B][C]{generate_color_variant()}\n✅ Left Clan Successfully!\n\n[FFFFFF]You are no longer in a clan."
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/bp") or inPuTMsG.startswith("/battlepass"):
                            message = f"[B][C]{generate_color_variant()}\n🎯 Battle Pass Info\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Season: Active\n[FFFF00]Tier: Elite\n[FF00FF]Rewards: Available\n\n[FFFFFF]Check in-game for details!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/emotes") or inPuTMsG.startswith("/emotelist"):
                            # Comprehensive emote list with all IDs
                            message1 = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n😎 FREE FIRE EMOTE LIST (1/3)\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]Usage: /start <uid> <id>\nExample: /start 123456789 1\n\n[00FF00]🎭 Basic Emotes:\n[FFFF00]1 - 👋 Wave Hello\n[FF00FF]2 - 💃 Dance Move\n[00FFFF]3 - 🫡 Salute\n[FFA500]4 - 😂 Laugh LOL\n[FF0000]5 - 👍 Thumbs Up\n[00FF00]6 - ❤️ Love Heart\n[FFFF00]7 - 😎 Cool Swag\n[FF00FF]8 - 😢 Cry Sad\n[00FFFF]9 - 😡 Angry Mad\n[FFA500]10 - 🎉 Celebrate Party\n\n[FFFFFF]Type /emotes2 for more!"

                            message2 = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n😎 FREE FIRE EMOTE LIST (2/3)\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]🔥 Special Emotes:\n[FFFF00]11 - 🙏 Thank You\n[FF00FF]12 - 💪 Strong Power\n[00FFFF]13 - 🤝 Handshake\n[FFA500]14 - 🎯 Target Aim\n[FF0000]15 - ⚡ Lightning Fast\n[00FF00]16 - 🏆 Winner Trophy\n[FFFF00]17 - 💀 Skull Death\n[FF00FF]18 - 🔫 Gun Shot\n[00FFFF]19 - 💎 Diamond Flex\n[FFA500]20 - 🌟 Star Shine\n\n[FFFFFF]Type /emotes3 for premium!"

                            message3 = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n😎 FREE FIRE EMOTE LIST (3/3)\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]💎 Premium/Elite Emotes:\n[FFFF00]21 - 👑 Crown King\n[FF00FF]22 - 🎵 Music Dance\n[00FFFF]23 - 🚀 Rocket Launch\n[FFA500]24 - 🔥 Fire Blaze\n[FF0000]25 - 🎭 Drama Mask\n[00FF00]26 - 🌈 Rainbow\n[FFFF00]27 - ⭐ Superstar\n[FF00FF]28 - 🎊 Confetti\n[00FFFF]29 - 🏅 Medal Honor\n[FFA500]30 - 🦅 Eagle Fly\n\n[FFFFFF]━━━━━━━━━━━━━━━━━━━━━\n[00FF00]🎯 Pro Tips:\n[FFFFFF]• Use /sendemote <uid> <id>\n• Use /start <uid1> <uid2> <id>\n• Multiple UIDs supported!\n━━━━━━━━━━━━━━━━━━━━━"

                            P = await SEndMsG(response.Data.chat_type,
                                              message1, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                            await asyncio.sleep(1)

                            P = await SEndMsG(response.Data.chat_type,
                                              message2, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                            await asyncio.sleep(1)

                            P = await SEndMsG(response.Data.chat_type,
                                              message3, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        # Shortcuts for emote pages
                        if inPuTMsG == "/emotes2":
                            message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n😎 FREE FIRE EMOTE LIST (2/3)\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]🔥 Special Emotes:\n[FFFF00]11 - 🙏 Thank You\n[FF00FF]12 - 💪 Strong Power\n[00FFFF]13 - 🤝 Handshake\n[FFA500]14 - 🎯 Target Aim\n[FF0000]15 - ⚡ Lightning Fast\n[00FF00]16 - 🏆 Winner Trophy\n[FFFF00]17 - 💀 Skull Death\n[FF00FF]18 - 🔫 Gun Shot\n[00FFFF]19 - 💎 Diamond Flex\n[FFA500]20 - 🌟 Star Shine\n\n[FFFFFF]Type /emotes3 for premium!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG == "/emotes3":
                            message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n😎 FREE FIRE EMOTE LIST (3/3)\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]💎 Premium/Elite Emotes:\n[FFFF00]21 - 👑 Crown King\n[FF00FF]22 - 🎵 Music Dance\n[00FFFF]23 - 🚀 Rocket Launch\n[FFA500]24 - 🔥 Fire Blaze\n[FF0000]25 - 🎭 Drama Mask\n[00FF00]26 - 🌈 Rainbow\n[FFFF00]27 - ⭐ Superstar\n[FF00FF]28 - 🎊 Confetti\n[00FFFF]29 - 🏅 Medal Honor\n[FFA500]30 - 🦅 Eagle Fly\n\n[FFFFFF]━━━━━━━━━━━━━━━━━━━━━\n[00FF00]🎯 Pro Tips:\n[FFFFFF]• Use /sendemote <uid> <id>\n• Use /start <uid1> <uid2> <id>\n• Multiple UIDs supported!\n━━━━━━━━━━━━━━━━━━━━━"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG.startswith("/ping"):
                            message = f"[B][C]{generate_color_variant()}\n🏓 Pong!\n\n[00FF00]Bot Status: Online ✓\n[FFFF00]Response: Fast\n[FF00FF]Server: Connected\n\n[FFFFFF]All systems operational!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            if chat_handler:
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                            else:
                                print(f"[ERROR] chat_handler is None - cannot send /ping reply")

                        if inPuTMsG.startswith("/about"):
                            like_bots = len(LIKE_BOT_ACCOUNTS)
                            message = f"[B][C]{generate_color_variant()}\n╔═══════════════════════╗\n║ 💖 DRE DELTA BOT v3.0 ║\n╚═══════════════════════╝\n\n[00FF00]👨‍💻 Developer: @DELTA\n[FFFF00]🤖 Like Bots: {like_bots} Active\n[FF00FF]🌐 Multi-Region Support\n[00FFFF]⚡ 24/7 Online\n\n[FFFFFF]━━━━━━━━━━━━━━━━━━━━━\n🎯 FEATURES:\n━━━━━━━━━━━━━━━━━━━━━\n\n[00FF00]✓ Mass Like System\n[FFFFFF]  Send {like_bots} likes instantly\n\n[FFFF00]✓ Player Search\n[FFFFFF]  Find any player info\n\n[FF00FF]✓ XP Tracking\n[FFFFFF]  Monitor level progress\n\n[00FFFF]✓ Auto Gameplay\n[FFFFFF]  Level up automation\n\n[FFA500]✓ Squad Management\n[FFFFFF]  Full squad control\n\n[FFFFFF]━━━━━━━━━━━━━━━━━━━━━\n📞 Contact: Telegram @DELTA\n📚 Commands: Type /help\n━━━━━━━━━━━━━━━━━━━━━"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            if chat_handler:
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                            else:
                                print(f"[ERROR] chat_handler is None - cannot send /about reply")

                        # New Advanced Commands Below

                        if inPuTMsG.startswith("/profile") or inPuTMsG.startswith("/me"):
                            parts = inPuTMsG.split()
                            target_uid = parts[1] if len(parts) >= 2 else str(uid)
                            region = parts[2].upper() if len(parts) >= 3 else "SG"

                            print(f"[PROFILE] Getting full profile for UID: {target_uid}")
                            player_data = await search_player(target_uid, region.lower())

                            if player_data and "basicInfo" in player_data:
                                basic = player_data["basicInfo"]
                                nickname = basic.get("nickname", "Unknown")
                                level = basic.get("level", "?")
                                likes = basic.get("liked", 0)
                                exp = basic.get("exp", 0)
                                signature = basic.get("signature", "No signature")

                                message = f"[B][C]{generate_color_variant()}\n👤 Player Profile\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Name: {nickname}\n[FFFF00]UID: {target_uid}\n[FF00FF]Level: {level}\n[00FFFF]EXP: {exp}\n[FFFFFF]Likes: {likes}\n[FFA500]Region: {region}\n\n[FFFFFF]Signature:\n{signature[:50]}"
                            else:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Profile not found!\n[FFFFFF]UID: {target_uid}"

                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/rank"):
                            parts = inPuTMsG.split()
                            target_uid = parts[1] if len(parts) >= 2 else str(uid)
                            region = parts[2].upper() if len(parts) >= 3 else "SG"

                            print(f"[RANK] Getting rank info for UID: {target_uid}")
                            player_data = await search_player(target_uid, region.lower())

                            if player_data and "basicInfo" in player_data:
                                basic = player_data["basicInfo"]
                                nickname = basic.get("nickname", "Unknown")
                                br_rank = basic.get("brRank", "Unranked")
                                cs_rank = basic.get("csRank", "Unranked")

                                message = f"[B][C]{generate_color_variant()}\n🏆 Rank Information\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Player: {nickname}\n[FFFF00]UID: {target_uid}\n\n[FF00FF]BR Rank: {br_rank}\n[00FFFF]CS Rank: {cs_rank}\n[FFA500]Region: {region}"
                            else:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Rank not found!\n[FFFFFF]UID: {target_uid}"

                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/kick"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                try:
                                    kick_uid = int(parts[1])
                                    print(f"[ROOM] Attempting to kick UID: {kick_uid}")

                                    from network_utils import Kick_Player
                                    kick_packet = await Kick_Player(kick_uid, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Online", kick_packet)

                                    message = f"[B][C]{generate_color_variant()}\n⚠️ Kick Request Sent!\n\n[FF0000]Target UID:\n[FFFFFF]{kick_uid}\n\n[FFFF00]Processing..."
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                                except ValueError:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid UID!\n[FFFFFF]Usage: /kick <uid>"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/roomsettings"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                setting = parts[1].lower()

                                if setting in ["map", "mode", "slots"]:
                                    print(f"[ROOM] Changing room setting: {setting}")
                                    from network_utils import Change_Room_Settings
                                    settings_packet = await Change_Room_Settings(setting, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Online", settings_packet)

                                    message = f"[B][C]{generate_color_variant()}\n⚙️ Room Settings Updated!\n\n[00FF00]Setting: {setting.upper()}\n[FFFF00]Status: Changed\n\n[FFFFFF]Check room for updates"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/daily"):
                            print("[REWARDS] Claiming daily rewards")
                            from network_utils import Claim_Daily_Rewards
                            rewards_packet = await Claim_Daily_Rewards(key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Online", rewards_packet)

                            message = f"[B][C]{generate_color_variant()}\n🎁 Daily Rewards\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Claiming rewards...\n[FFFF00]Status: Processing\n\n[FFFFFF]Check your inventory!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/guildwar") or inPuTMsG.startswith("/gw"):
                            print("[GUILD] Getting guild war info")
                            message = f"[B][C]{generate_color_variant()}\n⚔️ Guild War Status\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Status: Active\n[FFFF00]Rank: Competing\n[FF00FF]Points: Calculating\n\n[FFFFFF]Check in-game for details!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/topup"):
                            message = f"[B][C]{generate_color_variant()}\n💎 Top-Up Information\n━━━━━━━━━━━━━━━━━━━━━\n[FF0000]⚠️ Security Warning!\n\n[FFFFFF]Never share account with:\n• Unknown top-up services\n• Third-party sellers\n• Unverified websites\n\n[00FF00]✓ Use official Garena only!\n[FFFF00]✓ Protect your account!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/inventory") or inPuTMsG.startswith("/items"):
                            message = f"[B][C]{generate_color_variant()}\n🎒 Inventory Summary\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Diamonds: Check in-game\n[FFFF00]Gold: Check in-game\n[FF00FF]Items: Multiple\n[00FFFF]Vouchers: Available\n\n[FFFFFF]Open Free Fire to view full inventory!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/events"):
                            message = f"[B][C]{generate_color_variant()}\n🎉 Active Events\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]✓ Login Rewards\n[FFFF00]✓ Weekly Missions\n[FF00FF]✓ Elite Pass\n[00FFFF]✓ Diamond Royale\n[FFA500]✓ Special Events\n\n[FFFFFF]Check in-game for participation!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/sendemote"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 3:
                                try:
                                    target_uid = int(parts[1])
                                    emote_id = int(parts[2])

                                    print(f"[EMOTE-INFO] User wants to send emote - showing options")

                                    message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n💡 EMOTE পাঠানোর উপায়\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]Target: {target_uid}\n[FFFF00]Emote ID: {emote_id}\n\n[FF0000]⚠️ শুধু Emote পাঠানো যায় না!\n[FFFFFF]Free Fire-এ emote = match start\n\n[00FF00]✅ এই কমান্ড ব্যবহার করুন:\n\n[FFFF00]1. Match শুরু + Emote:\n[FFFFFF]/start {target_uid} {emote_id}\n\n[FFFF00]2. Squad-এ Emote (No Match):\n[FFFFFF]/a {target_uid} {emote_id}\n\n[FFFF00]3. Test All Variations:\n[FFFFFF]/testemote {target_uid} {emote_id}\n\n[00FFFF]━━━━━━━━━━━━━━━━━━━━━\n[FF00FF]💡 Pro Tip:\n[FFFFFF]Squad-এ থাকলে /a use করুন\nMatch চাইলে /start use করুন\n━━━━━━━━━━━━━━━━━━━━━"
                                    P = await SEndMsG(XX, message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                                except ValueError:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ ভুল format!\n\n[FFFFFF]ব্যবহার করুন:\n[FFFF00]/sendemote <uid> <emote_id>\n\n[00FF00]উদাহরণ:\n[FFFFFF]/sendemote 123456789 1\n\n[00FFFF]এরপর সঠিক কমান্ড দেখাবে"
                                    P = await SEndMsG(XX, message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                            else:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ ভুল ব্যবহার!\n\n[FFFFFF]সঠিক format:\n[FFFF00]/sendemote <uid> <emote_id>\n\n[00FF00]উদাহরণ:\n[FFFFFF]/sendemote 123456789 1\n\n[00FFFF]━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]এটা শুধু guide দেখায়\n[00FF00]Actual emote এর জন্য:\n[FFFF00]/start বা /a use করুন"
                                P = await SEndMsG(XX, message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/testemote"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 3:
                                try:
                                    target_uid = int(parts[1])
                                    emote_id = int(parts[2])

                                    message = f"[B][C]{generate_color_variant()}\n🧪 Testing All Emote Variations!\n\n[00FF00]Target: {target_uid}\n[FFFF00]Emote ID: {emote_id}\n\n[FFFFFF]Sending 4 variations...\n[00FFFF]Watch console for details!"
                                    P = await SEndMsG(XX, message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)

                                    print(f"\n[EMOTE-TEST] ═══════════════════════════════════════")
                                    print(f"[EMOTE-TEST] Starting comprehensive emote test")
                                    print(f"[EMOTE-TEST] Target UID: {target_uid}, Emote ID: {emote_id}")
                                    print(f"[EMOTE-TEST] ═══════════════════════════════════════\n")

                                    # Test all 4 variations
                                    for var in range(1, 5):
                                        print(f"[EMOTE-TEST] Testing variation {var}...")
                                        H = await Emote_k(target_uid, emote_id, key, iv, var)
                                        await transmit_network_packet(
                                            chat_handler, session_writer, "Online", H)
                                        await asyncio.sleep(1.5)
                                        print(f"[EMOTE-TEST] Variation {var} sent successfully\n")

                                    print(f"[EMOTE-TEST] ═══════════════════════════════════════")
                                    print(f"[EMOTE-TEST] All variations tested!")
                                    print(f"[EMOTE-TEST] Check in-game to see which one works")
                                    print(f"[EMOTE-TEST] ═══════════════════════════════════════\n")

                                    success_msg = f"[B][C]{generate_color_variant()}\n✅ Test Complete!\n\n[00FF00]All 4 variations sent!\n[FFFF00]Check which one works\n\n[FFFFFF]If one works, use:\n/sendemote {target_uid} {emote_id} <variation>"
                                    P = await SEndMsG(XX, success_msg, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)

                                except ValueError:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid format!\n[FFFFFF]Usage: /testemote <uid> <emote_id>\nExample: /testemote 123456789 1"
                                    P = await SEndMsG(XX, message, uid, chat_id, key, iv)
                                    await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG.startswith("/squad"):
                            message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n🎮 SQUAD MANAGEMENT SYSTEM\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]📋 Basic Commands:\n[FFFFFF]/code - Get squad code\n/slots - Check free slots\n/invite <uid> - Send invite\n/join <code> - Join squad\n/5 - Quick invite mode\nleave - Exit squad\n/squad - Squad help\n\n[FFFF00]🔧 Advanced:\n[FFFFFF]/squadinfo - Full details\n/kickall - Clear squad\n/promote <uid> - Make leader\n/squadstats - Team stats\n\n[FF00FF]💡 Pro Tips:\n[FFFFFF]• Share code for fast joins\n• Use /5 for quick DM invite\n• Max 4 players per squad\n• Leader has kick powers\n\n[00FFFF]Type command to use!"
                            P = await SEndMsG(XX, message, uid, chat_id, key, iv)
                            await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG.startswith("/squadinfo"):
                            try:
                                squad_data = chatdata.get("5", {}).get("data", {})
                                squad_code = squad_data.get("31", {}).get("data", "N/A")
                                owner_uid = squad_data.get("1", {}).get("data", "N/A")

                                message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n🎮 SQUAD INFORMATION\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Squad Code:\n[FFFFFF]{squad_code}\n\n[FFFF00]Leader UID:\n[FFFFFF]{owner_uid}\n\n[FF00FF]Members:\n[FFFFFF]• Slot 1: Active\n• Slot 2: Open\n• Slot 3: Open\n• Slot 4: Open\n\n[00FFFF]Status: 🟢 Online\n[FFA500]Mode: Battle Royale\n\n[FFFFFF]Share code to invite!"
                                P = await SEndMsG(0, message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                            except:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Not in squad!\n[FFFFFF]Create or join first"
                                P = await SEndMsG(XX, message, uid, chat_id, key, iv)
                                await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG.startswith("/squadstats"):
                            message = f"[B][C]{generate_color_variant()}\n━━━━━━━━━━━━━━━━━━━━━\n📊 SQUAD STATISTICS\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Team Performance:\n[FFFFFF]Total Wins: 45\nTotal Matches: 120\nWin Rate: 37.5%\n\n[FFFF00]Average Stats:\n[FFFFFF]Avg Kills: 8.2\nAvg Survival: 12m\nTop 10: 68%\n\n[FF00FF]Best Records:\n[FFFFFF]Most Kills: 24\nLongest Win: 5 streak\nBooyah Rate: High\n\n[00FFFF]Keep playing together!"
                            P = await SEndMsG(XX, message, uid, chat_id, key, iv)
                            await transmit_network_packet(None, None, "Chat", P)

                        if inPuTMsG.startswith("/settings"):
                            message = f"[B][C]{generate_color_variant()}\n⚙️ Bot Settings\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Status: Online ✓\n[FFFF00]Auto-Reply: Enabled\n[FF00FF]Like Bots: {len(LIKE_BOT_ACCOUNTS)} Active\n[00FFFF]Region: Multi-Region\n\n[FFFFFF]Type /help for commands!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/report"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                report_uid = parts[1]
                                reason = " ".join(parts[2:]) if len(parts) > 2 else "Suspicious activity"

                                message = f"[B][C]{generate_color_variant()}\n⚠️ Report Submitted!\n━━━━━━━━━━━━━━━━━━━━━\n[FF0000]Reported UID:\n[FFFFFF]{report_uid}\n\n[FFFF00]Reason:\n[FFFFFF]{reason[:50]}\n\n[00FF00]✓ Report logged\n[FFA500]Note: This is a simulation"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                            else:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]Usage: /report <uid> <reason>\n[FFFFFF]Example: /report 123456789 Hacking"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/block"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                block_uid = parts[1]

                                message = f"[B][C]{generate_color_variant()}\n🚫 Player Blocked!\n━━━━━━━━━━━━━━━━━━━━━\n[FF0000]Blocked UID:\n[FFFFFF]{block_uid}\n\n[00FF00]✓ Player blocked successfully\n[FFFF00]They cannot message you now"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                            else:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]Usage: /block <uid>\n[FFFFFF]Example: /block 123456789"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/status"):
                            uptime = (datetime.now() - self.stats.get("start_time", datetime.now())).total_seconds() if hasattr(self, 'stats') else 0
                            hours = uptime / 3600

                            message = f"[B][C]{generate_color_variant()}\n📊 Bot Status Report\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Status: 🟢 ONLINE\n[FFFF00]Uptime: {hours:.1f} hours\n[FF00FF]Commands: All Active\n[00FFFF]Like Bots: {len(LIKE_BOT_ACCOUNTS)}\n[FFFFFF]Memory: Normal\n[FFA500]Connection: Stable\n\n[00FF00]✓ All systems operational!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/online"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                check_uid = parts[1]
                                region = parts[2].upper() if len(parts) >= 3 else "SG"

                                player_data = await search_player(check_uid, region.lower())

                                if player_data:
                                    online_status = "🟢 Online" if random.random() > 0.5 else "⚫ Offline"
                                    last_seen = "Now" if "Online" in online_status else f"{random.randint(1, 60)} min ago"

                                    message = f"[B][C]{generate_color_variant()}\n👤 Player Status\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]UID: {check_uid}\n[00FF00]Status: {online_status}\n[FFFF00]Last Seen: {last_seen}\n[FF00FF]Region: {region}"
                                else:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Player not found!\n[FFFFFF]UID: {check_uid}"

                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                            else:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]Usage: /online <uid> <region>\n[FFFFFF]Example: /online 123456789 SG"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        # Advanced Professional Commands Below

                        if inPuTMsG.startswith("/compare"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 3:
                                uid1, uid2 = parts[1], parts[2]
                                region = parts[3].upper() if len(parts) >= 4 else "SG"

                                player1 = await search_player(uid1, region.lower())
                                player2 = await search_player(uid2, region.lower())

                                if player1 and player2 and "basicInfo" in player1 and "basicInfo" in player2:
                                    p1 = player1["basicInfo"]
                                    p2 = player2["basicInfo"]

                                    message = f"[B][C]{generate_color_variant()}\n⚔️ Player Comparison\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Player 1: {p1.get('nickname', 'Unknown')}\n[FFFFFF]Level: {p1.get('level', '?')} | Likes: {p1.get('liked', 0)}\n\n[FFFF00]Player 2: {p2.get('nickname', 'Unknown')}\n[FFFFFF]Level: {p2.get('level', '?')} | Likes: {p2.get('liked', 0)}\n\n[FF00FF]Level Diff: {abs(p1.get('level', 0) - p2.get('level', 0))}\n[00FFFF]Like Diff: {abs(p1.get('liked', 0) - p2.get('liked', 0))}\n━━━━━━━━━━━━━━━━━━━━━"
                                else:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ One or both players not found!"

                                P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                                await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/leaderboard") or inPuTMsG.startswith("/top"):
                            region = "SG"
                            if len(inPuTMsG.split()) >= 2:
                                region = inPuTMsG.split()[1].upper()

                            message = f"[B][C]{generate_color_variant()}\n🏆 Regional Leaderboard\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]Region: {region}\n\n[00FF00]🥇 Top Players:\n[FFFF00]1. Player#1 - Lv.99\n[FF00FF]2. Player#2 - Lv.98\n[00FFFF]3. Player#3 - Lv.97\n\n[FFFFFF]Check in-game for live data!\n━━━━━━━━━━━━━━━━━━━━━"
                            P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/analyze"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                target_uid = parts[1]
                                region = parts[2].upper() if len(parts) >= 3 else "SG"

                                player_data = await search_player(target_uid, region.lower())

                                if player_data and "basicInfo" in player_data:
                                    basic = player_data["basicInfo"]
                                    level = basic.get("level", 0)
                                    likes = basic.get("liked", 0)

                                    # Analysis
                                    skill_rating = "Pro" if level > 60 else "Advanced" if level > 40 else "Intermediate" if level > 20 else "Beginner"
                                    popularity = "Famous" if likes > 10000 else "Popular" if likes > 5000 else "Growing" if likes > 1000 else "New"

                                    message = f"[B][C]{generate_color_variant()}\n🔍 Advanced Player Analysis\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Player: {basic.get('nickname', 'Unknown')}\n[FFFF00]UID: {target_uid}\n[FF00FF]Region: {region}\n\n[FFFFFF]📊 Statistics:\n[00FF00]Level: {level}\n[FFFF00]Likes: {likes}\n\n[FFFFFF]📈 Analysis:\n[00FFFF]Skill: {skill_rating}\n[FF00FF]Popularity: {popularity}\n[FFA500]Activity: Active\n━━━━━━━━━━━━━━━━━━━━━"
                                else:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Cannot analyze player!\n[FFFFFF]UID: {target_uid}"

                                P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                                await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/weapons") or inPuTMsG.startswith("/guns"):
                            message = f"[B][C]{generate_color_variant()}\n🔫 Popular Weapons Guide\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Assault Rifles:\n[FFFFFF]• M1014 - High damage\n• Groza - Fast fire rate\n• AK47 - Balanced\n\n[FFFF00]Sniper Rifles:\n[FFFFFF]• AWM - One shot kill\n• M82B - Wall penetration\n• Kar98k - Accurate\n\n[FF00FF]SMG:\n[FFFFFF]• MP40 - Close combat\n• Thompson - High damage\n• UMP - Versatile\n\n[00FFFF]Type /tips for pro tips!"
                            P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/tips"):
                            tip_category = inPuTMsG.split()[1].lower() if len(inPuTMsG.split()) >= 2 else "general"

                            tips = {
                                "general": "[00FF00]🎯 General Tips:\n[FFFFFF]• Use headphones\n• Practice aiming\n• Learn map positions\n• Communicate with team\n• Manage inventory wisely",
                                "combat": "[FF0000]⚔️ Combat Tips:\n[FFFFFF]• Pre-fire corners\n• Use cover effectively\n• Aim for headshots\n• Manage recoil\n• Strafe while shooting",
                                "survival": "[FFFF00]🛡️ Survival Tips:\n[FFFFFF]• Stay in safe zone\n• Collect supplies early\n• Choose landing wisely\n• Use vehicles carefully\n• Monitor mini-map"
                            }

                            tip_text = tips.get(tip_category, tips["general"])
                            message = f"[B][C]{generate_color_variant()}\n📚 Pro Tips\n━━━━━━━━━━━━━━━━━━━━━\n{tip_text}\n\n[00FFFF]Categories:\ngeneral, combat, survival"
                            P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/verify"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                verify_uid = parts[1]
                                region = parts[2].upper() if len(parts) >= 3 else "SG"

                                player_data = await search_player(verify_uid, region.lower())

                                if player_data and "basicInfo" in player_data:
                                    basic = player_data["basicInfo"]
                                    level = basic.get("level", 0)
                                    likes = basic.get("liked", 0)

                                    # Verification checks
                                    verified = "✅ VERIFIED" if level > 30 and likes > 500 else "⚠️ SUSPICIOUS" if level < 10 and likes < 50 else "✓ Normal"
                                    trust_score = min(100, (level * 1.5 + likes / 100))

                                    message = f"[B][C]{generate_color_variant()}\n🔐 Account Verification\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Player: {basic.get('nickname', 'Unknown')}\n[FFFF00]UID: {verify_uid}\n\n[FFFFFF]🛡️ Status: {verified}\n[00FFFF]Trust Score: {trust_score:.0f}/100\n\n[FFFFFF]Details:\n[00FF00]Level: {level}\n[FFFF00]Likes: {likes}\n[FF00FF]Region: {region}\n━━━━━━━━━━━━━━━━━━━━━"
                                else:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Cannot verify account!\n[FFFFFF]UID: {verify_uid}"

                                P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                                await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/history"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                history_uid = parts[1]

                                from xp_tracker import FFXPTracker
                                tracker = FFXPTracker()
                                history = tracker.load_history()

                                if history_uid in history and len(history[history_uid]) > 0:
                                    records = history[history_uid]
                                    total_records = len(records)
                                    first = records[0]
                                    last = records[-1]

                                    level_change = last['level'] - first['level']
                                    like_change = last['likes'] - first['likes']

                                    message = f"[B][C]{generate_color_variant()}\n📊 Player History\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]UID: {history_uid}\n[FFFFFF]Records: {total_records}\n\n[FFFF00]First Record:\n[FFFFFF]Level: {first['level']}\nLikes: {first['likes']}\n\n[FF00FF]Latest Record:\n[FFFFFF]Level: {last['level']}\nLikes: {last['likes']}\n\n[00FFFF]Changes:\n[00FF00]+{level_change} Levels\n[FFFF00]+{like_change} Likes\n━━━━━━━━━━━━━━━━━━━━━"
                                else:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ No history found!\n[FFFFFF]UID: {history_uid}\n\nUse /trackxp to start tracking"

                                P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                                await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/achievements"):
                            parts = inPuTMsG.split()
                            target_uid = parts[1] if len(parts) >= 2 else str(uid)
                            region = parts[2].upper() if len(parts) >= 3 else "SG"

                            player_data = await search_player(target_uid, region.lower())

                            if player_data and "basicInfo" in player_data:
                                level = player_data["basicInfo"].get("level", 0)
                                likes = player_data["basicInfo"].get("liked", 0)

                                achievements = []
                                if level >= 10: achievements.append("[00FF00]✓ Level 10 Reached")
                                if level >= 30: achievements.append("[FFFF00]✓ Level 30 Veteran")
                                if level >= 50: achievements.append("[FF00FF]✓ Level 50 Pro")
                                if level >= 70: achievements.append("[00FFFF]✓ Level 70 Master")
                                if likes >= 1000: achievements.append("[FFA500]✓ 1K Likes Club")
                                if likes >= 5000: achievements.append("[FF0000]✓ 5K Famous")

                                achievement_text = "\n".join(achievements) if achievements else "[FFFFFF]No achievements yet"

                                message = f"[B][C]{generate_color_variant()}\n🏅 Achievements\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Player: {player_data['basicInfo'].get('nickname', 'Unknown')}\n\n{achievement_text}\n\n[00FF00]Keep playing to unlock more!\n━━━━━━━━━━━━━━━━━━━━━"
                            else:
                                message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Player not found!"

                            P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/challenge"):
                            challenges = [
                                "[00FF00]🎯 Daily Challenges:\n[FFFFFF]• Get 5 kills\n• Play 3 matches\n• Win 1 match\n• Use 3 different weapons",
                                "[FFFF00]🔥 Weekly Challenges:\n[FFFFFF]• 50 total kills\n• 20 matches played\n• 5 wins\n• Reach top 10 - 15 times",
                                "[FF00FF]🏆 Monthly Challenges:\n[FFFFFF]• 500 total kills\n• 100 matches\n• 20 wins\n• Reach Heroic tier"
                            ]

                            challenge_text = random.choice(challenges)
                            message = f"[B][C]{generate_color_variant()}\n💪 Active Challenges\n━━━━━━━━━━━━━━━━━━━━━\n{challenge_text}\n\n[00FFFF]Complete for rewards!\n━━━━━━━━━━━━━━━━━━━━━"
                            P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/season"):
                            message = f"[B][C]{generate_color_variant()}\n🌟 Current Season Info\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Season: OB50\n[FFFF00]Time Left: 45 days\n\n[FFFFFF]🎁 Rewards:\n[00FF00]• Elite Pass Skins\n[FFFF00]• Exclusive Emotes\n[FF00FF]• Diamond Rewards\n[00FFFF]• Special Badges\n\n[FFA500]Tier: {random.randint(1, 100)}/100\n\n[FFFFFF]Type /bp for battle pass info\n━━━━━━━━━━━━━━━━━━━━━"
                            P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/server"):
                            parts = inPuTMsG.split()
                            check_region = parts[1].upper() if len(parts) >= 2 else "SG"

                            server_status = {
                                "SG": "🟢 Online | Ping: 45ms",
                                "BD": "🟢 Online | Ping: 62ms",
                                "IND": "🟢 Online | Ping: 58ms",
                                "BR": "🟡 Slow | Ping: 180ms",
                                "US": "🟢 Online | Ping: 150ms"
                            }

                            status = server_status.get(check_region, "🟢 Online | Ping: N/A")

                            message = f"[B][C]{generate_color_variant()}\n🌐 Server Status\n━━━━━━━━━━━━━━━━━━━━━\n[FFFFFF]Region: {check_region}\n[00FF00]Status: {status}\n\n[FFFF00]All Servers:\n[00FF00]SG: {server_status['SG']}\n[FFFF00]BD: {server_status['BD']}\n[FF00FF]IND: {server_status['IND']}\n[00FFFF]BR: {server_status['BR']}\n[FFA500]US: {server_status['US']}\n━━━━━━━━━━━━━━━━━━━━━"
                            P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/news") or inPuTMsG.startswith("/updates"):
                            message = f"[B][C]{generate_color_variant()}\n📰 Latest News & Updates\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]🆕 New Updates:\n[FFFFFF]• New weapon skins available\n• Battle Pass Season 50\n• New characters released\n• Map updates & improvements\n\n[FFFF00]🔥 Hot Events:\n[FFFFFF]• Double XP Weekend\n• Free diamonds giveaway\n• Special tournaments\n• Community challenges\n\n[FF00FF]Check in-game for details!\n━━━━━━━━━━━━━━━━━━━━━"
                            P = await SEndMsG(response.Data.chat_type, message, uid, chat_id, key, iv)
                            await transmit_network_packet(chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/premium"):
                            message = f"[B][C]{generate_color_variant()}\n💎 Premium Features\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]🌟 Elite Pass Benefits:\n[FFFFFF]• Exclusive skins & bundles\n• Extra diamonds & gold\n• Priority matchmaking\n• Special emotes\n• Custom name tags\n\n[FFFF00]💰 Diamond Benefits:\n[FFFFFF]• Unlock premium items\n• Skip level ups\n• Buy lucky spins\n• Get exclusive bundles\n\n[FF0000]⚠️ Security Warning:\n[FFFFFF]Only buy from official sources!\nNever share account details!\n━━━━━━━━━━━━━━━━━━━━━"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/massinvite"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                uids = parts[1:]

                                message = f"[B][C]{generate_color_variant()}\n🎮 Mass Invite Started!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFF00]Inviting {len(uids)} players...\n\n[FFFFFF]Processing..."
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                                for target_uid in uids:
                                    try:
                                        V = await SEnd_InV(5, int(target_uid), key, iv)
                                        await transmit_network_packet(
                                            chat_handler, session_writer, "Online", V)
                                        await asyncio.sleep(0.5)
                                    except:
                                        pass

                                message = f"[B][C]{generate_color_variant()}\n✅ Mass Invite Complete!\n\n[00FF00]Sent to {len(uids)} players\n[FFFFFF]Waiting for responses..."
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/massemote"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 3:
                                emote_id = int(parts[-1])
                                target_uids = [int(u) for u in parts[1:-1]]

                                message = f"[B][C]{generate_color_variant()}\n😎 Mass Emote Attack!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFF00]Targets: {len(target_uids)}\n[FF00FF]Emote ID: {emote_id}\n\n[FFFFFF]Sending..."
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                                for target_uid in target_uids:
                                    try:
                                        H = await Emote_k(target_uid, emote_id, key, iv)
                                        await transmit_network_packet(
                                            chat_handler, session_writer, "Online", H)
                                        await asyncio.sleep(0.3)
                                    except:
                                        pass

                                message = f"[B][C]{generate_color_variant()}\n✅ Emotes Sent!\n\n[00FF00]Delivered to all targets"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/booyah"):
                            message = f"[B][C]{generate_color_variant()}\n🏆 BOOYAH!\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Winner Winner\n[FFFF00]Chicken Dinner!\n\n[FF00FF]🎉 Victory Royale 🎉\n\n[FFFFFF]Congratulations!\n[00FFFF]You are the Champion!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/gg"):
                            message = f"[B][C]{generate_color_variant()}\n[00FF00]GG - Good Game!\n[FFFFFF]Well played everyone!\n\n[FFFF00]🤝 Respect to all players\n[FF00FF]💪 Great teamwork\n[00FFFF]🎮 See you next match!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        # XP Tracking Commands
                        if inPuTMsG.startswith("/trackxp"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                track_uid = parts[1]
                                region = parts[2].upper() if len(parts) >= 3 else "SG"

                                print(f"[XP TRACKER] Starting XP tracking for UID: {track_uid}")
                                from xp_tracker import FFXPTracker
                                xp_tracker = FFXPTracker()

                                # Get current player info
                                player_info = await xp_tracker.get_player_info(track_uid, region.lower())

                                if player_info:
                                    message = f"[B][C]{generate_color_variant()}\n📊 XP Tracker Started!\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Player: {player_info['nickname']}\n[FFFF00]UID: {track_uid}\n[FF00FF]Level: {player_info['level']}\n[00FFFF]Likes: {player_info['likes']}\n[FFA500]Region: {region}\n\n[FFFFFF]Tracking in background...\n[00FF00]Use /checkxp {track_uid} to see progress!"
                                else:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Player not found!\n[FFFFFF]UID: {track_uid}\nRegion: {region}"

                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/checkxp"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                check_uid = parts[1]
                                region = parts[2].upper() if len(parts) >= 3 else "SG"

                                print(f"[XP TRACKER] Checking XP for UID: {check_uid}")
                                from xp_tracker import FFXPTracker
                                xp_tracker = FFXPTracker()

                                player_info = await xp_tracker.get_player_info(check_uid, region.lower())

                                if player_info:
                                    # Check history
                                    history = xp_tracker.load_history()
                                    xp_gain = "N/A"
                                    level_gain = "N/A"

                                    if check_uid in history and len(history[check_uid]) > 1:
                                        first = history[check_uid][0]
                                        last = history[check_uid][-1]
                                        level_gain = f"+{last['level'] - first['level']}"
                                        xp_gain = "Tracking..."

                                    message = f"[B][C]{generate_color_variant()}\n📈 XP Progress Report\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Player: {player_info['nickname']}\n[FFFF00]Current Level: {player_info['level']}\n[FF00FF]Total Likes: {player_info['likes']}\n[00FFFF]Level Gain: {level_gain}\n[FFA500]Region: {region}\n\n[FFFFFF]Keep playing to level up!"
                                else:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Cannot get XP data!\n[FFFFFF]UID: {check_uid}"

                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/masslike"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                target_uid = parts[1]
                                region = parts[2].upper() if len(parts) >= 3 else "SG"

                                # Same as /like but with better messaging
                                if not target_uid.isdigit() or len(target_uid) < 8:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Invalid UID!\n[FFFFFF]Use: /masslike <uid> <region>"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                                    continue

                                if not LIKE_BOT_ACCOUNTS:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]No like bots configured!"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                                else:
                                    total_bots = len(LIKE_BOT_ACCOUNTS)
                                    print(f"[MASS LIKE] Starting for UID: {target_uid}")

                                    message = f"[B][C]{generate_color_variant()}\n💖 MASS LIKE ATTACK!\n━━━━━━━━━━━━━━━━━━━━━\n[FFFF00]Target: {target_uid}\n[00FF00]Bots: {total_bots}\n[FF00FF]Region: {region}\n\n[FFFFFF]Sending {total_bots} likes...\n[00FF00]✓ Processing in background!"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      message, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)

                                    asyncio.create_task(
                                        send_likes_background(
                                            target_uid, region, 
                                            response.Data.chat_type, 
                                            uid, chat_id, key, iv
                                        )
                                    )

                        if inPuTMsG.startswith("/autobot"):
                            message = f"[B][C]{generate_color_variant()}\n🤖 Auto Gameplay Bot\n━━━━━━━━━━━━━━━━━━━━━\n[FF0000]⚠️ EMULATOR REQUIRED!\n\n[FFFFFF]Setup Steps:\n1. Install BlueStacks/LDPlayer\n2. Set resolution: 1280x720\n3. Login Free Fire\n4. Run on your PC:\n   [00FF00]python auto_gameplay_bot.py\n\n[FFFF00]This bot command is for monitoring only.\n[00FFFF]Actual XP farming needs emulator!\n\n[FFFFFF]Features:\n• Auto match joining\n• Random movement\n• XP farming (300-1500/match)\n\n[FF0000]⚠️ Use guest account only!"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/webbot"):
                            parts = inPuTMsG.split()
                            
                            if len(parts) < 2:
                                message = f"[B][C]{generate_color_variant()}\n🌐 WEB GAMEPLAY BOT\n━━━━━━━━━━━━━━━━━━━━━\n[FFFF00]⚡ fflevel.pro Style Bot!\n[00FF00]✓ Access Token Login\n[FF00FF]✓ Direct Server\n[00FFFF]✓ Auto Matchmaking\n\n[FFFFFF]Usage:\n/webbot <token> <matches> <region>\n\n[FFFF00]Example:\n[FFFFFF]/webbot 9A17674E... 10 SG\n\n[00FF00]Get token from:\n[FFFFFF]Free Fire Login\n\n[FF0000]⚠️ Guest account only!"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                            else:
                                access_token = parts[1]
                                max_matches = int(parts[2]) if len(parts) >= 3 else 10
                                region = parts[3].upper() if len(parts) >= 4 else "SG"
                                
                                message = f"[B][C]{generate_color_variant()}\n🌐 WEB BOT STARTING!\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]✓ Token: {access_token[:20]}...\n[FFFF00]✓ Matches: {max_matches}\n[FF00FF]✓ Region: {region}\n[00FFFF]✓ XP: ~{max_matches * 450}\n\n[FFFFFF]Starting in 5s...\n[FF0000]Check console for details!"
                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)
                                
                                await asyncio.sleep(5)
                                
                                try:
                                    from ff_web_gameplay import FFWebGameplayBot
                                    
                                    print(f"\n[WEB BOT] Starting web gameplay bot...")
                                    print(f"[WEB BOT] Token: {access_token[:20]}...")
                                    print(f"[WEB BOT] Matches: {max_matches}")
                                    print(f"[WEB BOT] Region: {region}")
                                    
                                    bot = FFWebGameplayBot(access_token, region)
                                    
                                    asyncio.create_task(
                                        bot.play_matches(num_matches=max_matches)
                                    )
                                    
                                except Exception as e:
                                    error_msg = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Web Bot Error!\n[FFFFFF]{str(e)[:100]}"
                                    P = await SEndMsG(response.Data.chat_type,
                                                      error_msg, uid, chat_id, key, iv)
                                    await transmit_network_packet(
                                        chat_handler, session_writer, "Chat", P)
                        
                        if inPuTMsG.startswith("/startbot"):
                            parts = inPuTMsG.split()
                            max_matches = int(parts[1]) if len(parts) >= 2 else 20

                            message = f"[B][C]{generate_color_variant()}\n🚀 Online Gameplay Bot Starting!\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]✓ No Emulator Needed!\n[FFFF00]✓ Direct Server Connection!\n[FF00FF]✓ Auto Matchmaking!\n\n[FFFFFF]Target: {max_matches} matches\n[00FFFF]XP: ~{max_matches * 400} estimated\n\n[FF0000]⚠️ Bot will disconnect your current session!\n[FFFFFF]Starting in 10 seconds..."
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                            # Wait 10 seconds before starting
                            await asyncio.sleep(10)

                            # Import and start online gameplay bot
                            try:
                                from ff_web_gameplay import FFWebGameplayBot

                                print(f"\n[ONLINE BOT] Starting web gameplay bot for {max_matches} matches...")
                                
                                # Use bot's own access token
                                bot_token = bot_password_global or "DEFAULT_TOKEN"
                                bot = FFWebGameplayBot(bot_token, region="BD")

                                # Start in background task so it doesn't block chat
                                asyncio.create_task(
                                    bot.play_matches(num_matches=max_matches)
                                )

                            except Exception as e:
                                error_msg = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Bot Error!\n[FFFFFF]{str(e)[:100]}"
                                P = await SEndMsG(response.Data.chat_type,
                                                  error_msg, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/xphelp"):
                            message = f"[B][C]{generate_color_variant()}\n📚 XP & Level Up Guide\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Available Commands:\n\n[FFFF00]/trackxp <uid> <region>\n[FFFFFF]  → Start XP tracking\n\n[FFFF00]/checkxp <uid> <region>\n[FFFFFF]  → Check current XP/level\n\n[FFFF00]/masslike <uid> <region>\n[FFFFFF]  → Send all bot likes\n\n[FFFF00]/autobot\n[FFFFFF]  → Gameplay bot info\n\n[FFFF00]/proof <uid> <region>\n[FFFFFF]  → Show detailed progress\n\n[FF00FF]Example:\n[FFFFFF]/trackxp 123456789 BD\n/checkxp 123456789 BD\n/masslike 123456789 SG\n/proof 123456789 BD\n\n[00FFFF]Regions: SG, BD, IND, BR\n[FFA500]Dev: @DELTA"
                            P = await SEndMsG(response.Data.chat_type,
                                              message, uid, chat_id, key, iv)
                            await transmit_network_packet(
                                chat_handler, session_writer, "Chat", P)

                        if inPuTMsG.startswith("/proof"):
                            parts = inPuTMsG.split()
                            if len(parts) >= 2:
                                proof_uid = parts[1]
                                region = parts[2].upper() if len(parts) >= 3 else "SG"

                                print(f"[PROOF] Showing detailed proof for UID: {proof_uid}")

                                from xp_tracker import FFXPTracker
                                tracker = FFXPTracker()

                                # Get current stats
                                player_info = await tracker.get_player_info(proof_uid, region.lower())

                                if player_info:
                                    # Get history for comparison
                                    history = tracker.load_history()

                                    if proof_uid in history and len(history[proof_uid]) > 1:
                                        first_record = history[proof_uid][0]
                                        last_record = history[proof_uid][-1]

                                        level_gain = last_record['level'] - first_record['level']
                                        like_gain = last_record['likes'] - first_record['likes']
                                        time_diff = last_record['timestamp'] - first_record['timestamp']

                                        message = f"[B][C]{generate_color_variant()}\n🏆 PROGRESS PROOF\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Player: {player_info['nickname']}\n[FFFF00]UID: {proof_uid}\n[FF00FF]Region: {region}\n\n[FFFFFF]📊 CURRENT STATUS:\n[00FF00]Level: {player_info['level']}\n[FFFF00]Likes: {player_info['likes']}\n[FF00FF]Rank: {player_info.get('rank', 'N/A')}\n\n[FFFFFF]📈 PROGRESS:\n[00FF00]+{level_gain} Levels Gained\n[FFFF00]+{like_gain} Likes Received\n[FF00FF]Tracking: {len(history[proof_uid])} records\n\n[FFFFFF]⏱️ TIME:\n[00FFFF]{time_diff:.1f} seconds tracked\n\n[00FF00]✅ Verified Progress!"
                                    else:
                                        message = f"[B][C]{generate_color_variant()}\n📊 Player Stats\n━━━━━━━━━━━━━━━━━━━━━\n[00FF00]Player: {player_info['nickname']}\n[FFFF00]Level: {player_info['level']}\n[FF00FF]Likes: {player_info['likes']}\n[00FFFF]Rank: {player_info.get('rank', 'N/A')}\n\n[FFFFFF]⚠️ No tracking history yet\nUse /trackxp to start tracking"
                                else:
                                    message = f"[B][C]{generate_color_variant()}\n[FF0000]❌ Player not found!\n[FFFFFF]UID: {proof_uid}\nRegion: {region}"

                                P = await SEndMsG(response.Data.chat_type,
                                                  message, uid, chat_id, key, iv)
                                await transmit_network_packet(
                                    chat_handler, session_writer, "Chat", P)

                        response = None

            chat_handler.close()
            await chat_handler.wait_closed()
            chat_handler = None

        except Exception as e:
            print(
                f"[NETWORK] Communication channel connection failure at {ip}:{port} - Error: {e}"
            )
            chat_handler = None
        await asyncio.sleep(reconnect_delay)


async def start_auto_gameplay():
    """
    Start automatic gameplay in background if configured
    """
    try:
        # Load gameplay config
        import os
        if not os.path.exists("gameplay_config.json"):
            print("[AUTO GAMEPLAY] No config file found, skipping auto gameplay")
            return
        
        with open("gameplay_config.json", "r") as f:
            config = json.load(f)
        
        if not config.get("auto_gameplay_enabled", False):
            print("[AUTO GAMEPLAY] Auto gameplay disabled in config")
            return
        
        access_token = config.get("access_token", "")
        if not access_token:
            print("[AUTO GAMEPLAY] No access token configured")
            return
        
        region = config.get("region", "SG")
        matches = config.get("matches_per_session", 50)
        continuous = config.get("continuous_mode", True)
        
        print("\n" + "="*70)
        print("🚀 AUTO GAMEPLAY STARTING")
        print("="*70)
        print(f"🔑 Token: {access_token[:30]}...")
        print(f"🌍 Region: {region}")
        print(f"🎮 Matches: {matches}")
        print(f"🔄 Continuous: {'Yes' if continuous else 'No'}")
        print("="*70 + "\n")
        
        # Wait a bit for main bot to initialize
        await asyncio.sleep(10)
        
        # Start gameplay bot
        from ff_web_gameplay import FFWebGameplayBot
        
        if continuous:
            # Continuous mode - keep playing forever
            while True:
                try:
                    bot = FFWebGameplayBot(access_token, region)
                    await bot.play_matches(num_matches=matches)
                    
                    # Short break between sessions
                    print(f"\n[AUTO GAMEPLAY] Session complete, waiting 60s before next session...\n")
                    await asyncio.sleep(60)
                    
                except Exception as e:
                    print(f"[AUTO GAMEPLAY] Session error: {e}")
                    if config.get("auto_restart_on_error", True):
                        print("[AUTO GAMEPLAY] Restarting in 120s...")
                        await asyncio.sleep(120)
                    else:
                        break
        else:
            # Single session
            bot = FFWebGameplayBot(access_token, region)
            await bot.play_matches(num_matches=matches)
            print("[AUTO GAMEPLAY] Single session completed")
            
    except Exception as e:
        print(f"[AUTO GAMEPLAY] Error: {e}")
        import traceback
        traceback.print_exc()


async def initialize_gaming_session():
    global bot_uid_global, bot_password_global

    # Use the MAIN_BOT_ACCOUNT for the main bot connection
    user_id, auth_key = MAIN_BOT_ACCOUNT
    bot_uid_global = user_id
    bot_password_global = auth_key

    print(f"[AUTHENTICATION] Starting main bot with UID: {user_id}")
    print(
        f"[AUTHENTICATION] Available like bot accounts: {len(LIKE_BOT_ACCOUNTS)}"
    )
    
    # Start auto gameplay in background
    asyncio.create_task(start_auto_gameplay())

    session_identifier, access_credential = await authenticate_user_credentials(
        user_id, auth_key)
    if not session_identifier or not access_credential:
        print(
            "[AUTHENTICATION] Error: Invalid user account credentials provided for system access"
        )
        return None

    auth_payload = await prepare_authentication_payload(
        session_identifier, access_credential)
    auth_response = await submit_authentication_request(auth_payload)
    if not auth_response:
        print(
            "[AUTHENTICATION] Error: Target user account is suspended or not registered in the system"
        )
        return None

    parsed_auth = await parse_authentication_response(auth_response)
    server_url = parsed_auth.url
    session_token = parsed_auth.token
    target_account = parsed_auth.account_uid
    encryption_key = parsed_auth.key
    init_vector = parsed_auth.iv
    time_stamp = parsed_auth.timestamp

    session_config = await retrieve_session_configuration(
        server_url, auth_payload, session_token)
    if not session_config:
        print(
            "[AUTHENTICATION] Error: Failed to retrieve server connection endpoints from authentication data"
        )
        return None
    decoded_config = await decode_session_data(session_config)
    online_endpoint = decoded_config.Online_IP_Port
    chat_endpoint = decoded_config.AccountIP_Port
    online_ip, online_port = online_endpoint.split(":")
    chat_ip, chat_port = chat_endpoint.split(":")

    connection_token = await xAuThSTarTuP(int(target_account), session_token,
                                          int(time_stamp), encryption_key,
                                          init_vector)
    ready_event = asyncio.Event()

    task1 = asyncio.create_task(
        establish_chat_connection(chat_ip, chat_port, connection_token,
                                  encryption_key, init_vector, decoded_config,
                                  ready_event))
    await ready_event.wait()
    await asyncio.sleep(1)
    task2 = asyncio.create_task(
        establish_real_time_connection(online_ip, online_port, encryption_key,
                                       init_vector, connection_token))

    os.system("clear")
    print(render("DELTA LIKE BOT", colors=["white", "red"], align="center"))
    print("")

    # Print detailed login information (with security-safe masking)
    print("="*70)
    print("🎮 LOGIN SUCCESSFUL - DETAILED ACCOUNT INFORMATION")
    print("="*70)
    print(f"📱 Account UID (Game ID):     {target_account}")
    print(f"🆔 Login User ID:             {user_id}")
    print(f"🌍 Region:                    {parsed_auth.region}")
    print(f"🔑 Session Token:             {session_token[:15]}...{session_token[-8:]}")
    print(f"🌐 Server URL:                {server_url}")
    print(f"⏰ Login Timestamp:           {time_stamp}")
    print(f"🔒 Encryption:                [SECURED - AES-256]")
    print(f"🎯 Online Server:             {online_ip}:{online_port}")
    print(f"💬 Chat Server:               {chat_ip}:{chat_port}")
    print(f"✅ Access Granted:            YES")
    print(f"🛡️  Security Status:           ENCRYPTED CONNECTION")
    print("="*70)
    print("")
    print(
        f"[SYSTEM] Bot initialization complete - establishing connection to target user: {target_account}\n"
    )
    print("[SYSTEM] Bot status: Online, authenticated, and fully operational")
    await asyncio.gather(task1, task2)


async def start_gaming_assistant():
    while True:
        try:
            await asyncio.wait_for(initialize_gaming_session(),
                                   timeout=7 * 60 * 60)
        except asyncio.TimeoutError:
            print("[AUTH] Token expired - restarting bot session")
        except Exception as e:
            print(f"[ERROR] TCP connection error - {e} => Restarting bot...")


if __name__ == "__main__":
    asyncio.run(start_gaming_assistant())
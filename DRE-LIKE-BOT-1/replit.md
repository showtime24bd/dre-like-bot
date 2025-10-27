# Free Fire TCP Bot - Emote, Like & Level Up Automation System

## Overview

This project is a comprehensive Python-based automation system designed for the mobile game Free Fire. It automates in-game actions such as emotes, chat interactions, squad management, and player 'liking'. A significant recent addition is a complete Level Up Automation System focused on XP farming, player tracking, and multi-account management. The system aims to provide tools for automating various Free Fire functionalities for educational and research purposes.

## Recent Changes

**October 25, 2025 (Latest):**
-   **Advanced Dashboard UI Redesign**: Complete overhaul of web dashboard with modern, professional design:
    -   Implemented beautiful gradient backgrounds and Poppins font family
    -   Added Before/After like count display with animated comparison
    -   Created real-time progress bar with shimmer effects during like sending
    -   Added success/failure statistics cards with hover animations
    -   Implemented "Likes Gained" badge with bounce animation
    -   Responsive design with mobile support
    -   Enhanced form layouts with proper labels and input styling
    -   Modern button designs with gradient backgrounds and hover effects
-   **Backend API Enhancement**: Updated API to return detailed like statistics:
    -   Returns initial_likes (before sending)
    -   Returns final_likes (after sending)
    -   Returns likes_gained (difference)
    -   Returns total_attempts, successful, and failed counts
    -   Returns target_uid and region for confirmation
-   **Account Manager Update**: Modified `send_mass_likes()` to return detailed result dictionary instead of just printing to console

**October 25, 2025 (Earlier):**
-   **Fixed Critical Import Error**: Corrected syntax error on line 1 of `main.py` (changed 'during' to 'import')
-   **Added Login Details Display**: Implemented comprehensive login information display feature
-   **Security Enhancement**: All sensitive cryptographic material properly masked
-   **Updated Emote System**: Complete overhaul of emote functionality with 4 packet variations
-   **Verified Bot Functionality**: All components tested and working without errors

## User Preferences

None set yet. Add any coding style preferences or workflow preferences here.

## System Architecture

The project is structured around two main components: the original TCP Bot and a newly integrated Level Up Automation System.

**Core Components (TCP Bot):**
-   **main.py**: Handles core bot logic, including authentication, TCP connection management, encrypted communication, chat command processing, emote triggering, and squad functionalities.
-   **network_utils.py**: Manages network communication, specifically AES encryption/decryption and Protocol Buffer encoding/decoding.
-   **like_utils.py**: Provides utilities for player search, sending likes, and JWT authentication.
-   **generated_proto/** and **proto/**: Contain compiled and source Protocol Buffer definitions for Free Fire's communication protocols.

**Level Up Automation System Components:**
-   **launcher.py**: A central menu for accessing all automation tools.
-   **auto_gameplay_bot.py**: Automates gameplay for XP farming, typically on an Android emulator.
-   **xp_tracker.py**: Monitors player level, rank, and likes using public APIs.
-   **account_manager.py**: Facilitates multi-account management and mass like sending.
-   **web_dashboard.py**: A Flask-based web interface for browser-based control and monitoring, accessible at `http://0.0.0.0:5000`.

**UI/UX Decisions:**
The system offers both command-line interaction and a web-based dashboard for ease of use. The web dashboard aims for a beautiful, responsive UI to track player stats, send likes, and view bot statistics. In-game messages and console logs are designed to be clear, informative, and colorized for better user experience.

**Technical Implementations & Features:**
-   **Authentication**: OAuth-based authentication via Garena's system.
-   **TCP Connection**: Direct server communication with automatic reconnection and AES-encrypted messages.
-   **Chat Bot**: Responds to in-game chat commands for emotes, squad management, player search (`/search <UID> [region]`), like sending (`/like <UID> [region]`), and like count checking (`/likecount <UID> [region]`).
-   **Region Support**: Commands support various Free Fire regions (BD, IND, PK, BR, US, SG, ID, TH, VN, MY), with BD as the default.
-   **Automated Workflow**: The bot is configured for automatic execution and restart within the Replit environment upon credential setup.
-   **Mass Like System**: Optimized for performance with background processing, parallel execution across multiple bot accounts, and robust error handling for rate limiting and daily like limits.

**Configuration:**
-   Main bot credentials (UID and encrypted password) are set in `main.py`.
-   Additional bot accounts for mass liking are configured in `like_bot_accounts.py`.

## External Dependencies

-   **Python 3.11**: Primary programming language.
-   **asyncio**: For asynchronous I/O operations.
-   **aiohttp**: Asynchronous HTTP client for API requests.
-   **httpx**: Modern async HTTP client, specifically used for like API requests.
-   **pycryptodome**: Used for AES encryption in secure server communication.
-   **protobuf**: For Protocol Buffer serialization and deserialization of game messages.
-   **cfonts**: For stylized terminal text rendering.
-   **Flask**: Web framework for the `web_dashboard.py`.
-   **Garena's Authentication System**: For OAuth-based authentication.
-   **Free Fire Public APIs**: For player data retrieval (level, rank, likes).
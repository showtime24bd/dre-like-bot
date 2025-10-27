"""
Web Dashboard for Free Fire Automation System
Real-time monitoring and control panel
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import json
import os
import asyncio
from datetime import datetime
from xp_tracker import FFXPTracker
from account_manager import AccountManager

app = Flask(__name__)
CORS(app)

tracker = FFXPTracker()
manager = AccountManager()

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/history/<uid>')
def get_history(uid):
    history = tracker.load_history()
    if uid in history:
        return jsonify(history[uid])
    return jsonify([])

@app.route('/api/accounts')
def get_accounts():
    accounts = manager.get_active_accounts()
    return jsonify(accounts)

@app.route('/api/send_likes', methods=['POST'])
def send_likes():
    data = request.json
    target_uid = data.get('target_uid') if data else None
    region = data.get('region', 'BD') if data else 'BD'
    max_accounts = data.get('max_accounts') if data else 100  # Default to 100
    
    if not target_uid:
        return jsonify({"error": "Missing target_uid"}), 400
    
    try:
        result = asyncio.run(manager.send_mass_likes(target_uid, region, max_accounts))
        if result and result.get('success'):
            return jsonify(result)
        else:
            return jsonify(result or {"error": "Unknown error occurred"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/player_info/<uid>')
def get_player_info(uid):
    region = request.args.get('region', 'BD')
    try:
        player_data = asyncio.run(tracker.get_player_info(uid, region))
        if player_data:
            return jsonify(player_data)
        else:
            return jsonify({"error": "Player not found or API unavailable"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/bot_stats')
def bot_stats():
    stats_file = "bot_stats.json"
    if os.path.exists(stats_file):
        with open(stats_file, 'r') as f:
            return jsonify(json.load(f))
    return jsonify({})

if __name__ == '__main__':
    os.makedirs('templates', exist_ok=True)
    
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║        FREE FIRE AUTOMATION WEB DASHBOARD                 ║
    ║                                                           ║
    ║   Dashboard starting on http://0.0.0.0:5000               ║
    ║   Access from any device on your network                  ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    app.run(host='0.0.0.0', port=5000, debug=True)

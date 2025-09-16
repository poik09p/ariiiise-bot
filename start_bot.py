#!/usr/bin/env python3
"""
Safe bot starter that handles conflicts
"""
import os
import sys
import time
import requests
from config import Config

def clear_webhook():
    """Clear any existing webhook"""
    try:
        url = f"https://api.telegram.org/bot{Config.TELEGRAM_BOT_TOKEN}/deleteWebhook"
        response = requests.post(url)
        print(f"Webhook cleared: {response.json()}")
        time.sleep(2)
    except Exception as e:
        print(f"Error clearing webhook: {e}")

def main():
    print("Starting Ariiiiise Bot (Safe Mode)...")
    
    # Clear any existing webhooks
    clear_webhook()
    
    # Import and start bot
    try:
        from bot import AriiiiiseBot
        bot = AriiiiiseBot()
        print("Bot initialized successfully!")
        print("Bot is now running...")
        bot.run()
    except Exception as e:
        print(f"Error starting bot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

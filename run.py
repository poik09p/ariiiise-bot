#!/usr/bin/env python3
"""
Ariiiiise Bot - Multilingual AI Assistant
Run script with proper error handling and logging
"""

import sys
import os
import logging
from bot import AriiiiiseBot

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('bot.log', encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def check_requirements():
    """Check if all required files and configurations exist"""
    required_files = [
        '.env',
        'config.py',
        'language_manager.py',
        'ai_handler.py',
        'bot.py'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print(f"Missing required files: {', '.join(missing_files)}")
        print("Please ensure all files are present before running the bot.")
        return False
    
    # Check if languages directory exists
    if not os.path.exists('languages'):
        print("Languages directory not found. Generating language files...")
        try:
            from generate_languages import LanguageGenerator
            generator = LanguageGenerator()
            generator.generate_all_languages()
            print("Language files generated successfully!")
        except Exception as e:
            print(f"Error generating language files: {e}")
            return False
    
    return True

def main():
    """Main function to run the bot"""
    print("=" * 50)
    print("Ariiiiise Bot - Multilingual AI Assistant")
    print("=" * 50)
    
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    try:
        # Initialize and run bot
        logger.info("Initializing Ariiiiise Bot...")
        bot = AriiiiiseBot()
        
        logger.info("Starting bot...")
        bot.run()
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
        print("\nBot stopped gracefully!")
        
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"\nFatal error: {e}")
        print("Please check your configuration and try again.")
        sys.exit(1)

if __name__ == "__main__":
    main()

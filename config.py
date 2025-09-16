import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram Bot Configuration
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    
    # Bot Settings
    DEFAULT_LANGUAGE = os.getenv('DEFAULT_LANGUAGE', 'en')
    MAX_MESSAGE_LENGTH = int(os.getenv('MAX_MESSAGE_LENGTH', 4096))
    ENABLE_LANGUAGE_DETECTION = os.getenv('ENABLE_LANGUAGE_DETECTION', 'true').lower() == 'true'
    
    # Language Files Directory
    LANGUAGES_DIR = 'languages'
    
    # Supported Languages Count
    TOTAL_LANGUAGES = 50
    
    @staticmethod
    def validate():
        """Validate required configuration"""
        if not Config.TELEGRAM_BOT_TOKEN:
            raise ValueError("TELEGRAM_BOT_TOKEN is required")
        if not Config.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required")
        return True

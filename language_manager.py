import json
import os
import json
import logging
from langdetect import detect, DetectorFactory
from typing import Dict, Optional
from config import Config
from top_languages import get_top_languages, is_supported_language, get_language_name as get_top_lang_name

class LanguageManager:
    def __init__(self):
        self.languages_dir = Config.LANGUAGES_DIR
        self.loaded_languages = {}
        self.ensure_languages_directory()
    
    def ensure_languages_directory(self):
        """Create languages directory if it doesn't exist"""
        if not os.path.exists(self.languages_dir):
            os.makedirs(self.languages_dir)
    
    def get_language_file_path(self, language_code: str) -> str:
        """Get the file path for a specific language"""
        return os.path.join(self.languages_dir, f"{language_code}.json")
    
    def load_language(self, language_code: str) -> Dict:
        """Load language file or create default if not exists"""
        if language_code in self.loaded_languages:
            return self.loaded_languages[language_code]
        
        file_path = self.get_language_file_path(language_code)
        
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                language_data = json.load(f)
        else:
            language_data = self.create_default_language_file(language_code)
        
        self.loaded_languages[language_code] = language_data
        return language_data
    
    def create_default_language_file(self, language_code: str) -> Dict:
        """Create a default language file with basic translations"""
        default_messages = {
            "welcome": "Welcome to the AI Assistant Bot! I can help you with various tasks.",
            "help": "I'm an AI assistant that can help you with questions, translations, and conversations in multiple languages.",
            "language_changed": "Language changed successfully!",
            "language_detected": "I detected you're speaking in {language}. Would you like me to respond in this language?",
            "error": "Sorry, an error occurred. Please try again.",
            "thinking": "Let me think about that...",
            "processing": "Processing your request...",
            "language_not_supported": "This language is not yet supported, but I'll try my best to help you.",
            "choose_language": "Please choose your preferred language:",
            "current_language": "Current language: {language}",
            "available_commands": "Available commands:\n/start - Start the bot\n/help - Show help\n/language - Change language\n/detect - Auto-detect language"
        }
        
        # Try to translate to target language if not English
        if language_code != 'en':
            try:
                translated_messages = {}
                for key, message in default_messages.items():
                    try:
                        translator = GoogleTranslator(source='en', target=language_code)
                        translated_text = translator.translate(message)
                        translated_messages[key] = translated_text
                    except:
                        translated_messages[key] = message  # Fallback to English
                default_messages = translated_messages
            except:
                pass  # Keep English if translation fails
        
        language_data = {
            "code": language_code,
            "name": self.get_language_name(language_code),
            "messages": default_messages
        }
        
        # Save the file
        file_path = self.get_language_file_path(language_code)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(language_data, f, ensure_ascii=False, indent=2)
        
        return language_data
    
    def get_language_name(self, language_code: str) -> str:
        """Get the full name of a language from its code"""
        # Use top 130 languages first
        top_lang_name = get_top_lang_name(language_code)
        if top_lang_name != 'Unknown Language':
            return top_lang_name
        
        # Fallback to basic names
        language_names = {
            'en': 'English', 'ar': 'العربية', 'es': 'Español', 'fr': 'Français',
            'de': 'Deutsch', 'it': 'Italiano', 'pt': 'Português', 'ru': 'Русский',
            'ja': '日本語', 'ko': '한국어', 'zh': '中文', 'hi': 'हिन्दी',
            'tr': 'Türkçe', 'nl': 'Nederlands'
        }
        return language_names.get(language_code, language_code.upper())
    
    def detect_language(self, text: str) -> Optional[str]:
        """Detect the language of the given text"""
        try:
            detected_lang = detect(text)
            # Only return if it's in our supported top 130 languages
            if is_supported_language(detected_lang):
                return detected_lang
            else:
                # Return English as fallback for unsupported languages
                return 'en'
        except:
            return None
    
    def get_message(self, language_code: str, key: str, **kwargs) -> str:
        """Get a translated message for a specific language"""
        language_data = self.load_language(language_code)
        message = language_data.get('messages', {}).get(key, key)
        
        # Format message with provided arguments
        try:
            return message.format(**kwargs)
        except:
            return message
    
    def translate_text(self, text: str, target_language: str, source_language: str = 'auto') -> str:
        """Translate text to target language"""
        try:
            if source_language == 'auto':
                translator = GoogleTranslator(target=target_language)
            else:
                translator = GoogleTranslator(source=source_language, target=target_language)
            return translator.translate(text)
        except:
            return text  # Return original if translation fails

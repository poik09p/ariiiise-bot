import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from config import Config
from language_manager import LanguageManager
from ai_handler import AIHandler
from admin_commands import AdminCommands
from translation_service import TranslationService
import json
import os

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class AriiiiiseBot:
    def __init__(self):
        Config.validate()
        self.language_manager = LanguageManager()
        self.ai_handler = AIHandler()
        self.admin_commands = AdminCommands()
        self.translation_service = TranslationService()
        self.user_languages = {}  # Store user language preferences
        self.load_user_preferences()
    
    def load_user_preferences(self):
        """Load user language preferences from file"""
        try:
            if os.path.exists('user_preferences.json'):
                with open('user_preferences.json', 'r', encoding='utf-8') as f:
                    self.user_languages = json.load(f)
        except:
            self.user_languages = {}
    
    def save_user_preferences(self):
        """Save user language preferences to file"""
        try:
            with open('user_preferences.json', 'w', encoding='utf-8') as f:
                json.dump(self.user_languages, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Error saving user preferences: {e}")
    
    def get_user_language(self, user_id: int) -> str:
        """Get user's preferred language"""
        return self.user_languages.get(str(user_id), Config.DEFAULT_LANGUAGE)
    
    def set_user_language(self, user_id: int, language_code: str):
        """Set user's preferred language"""
        self.user_languages[str(user_id)] = language_code
        self.save_user_preferences()
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user_id = update.effective_user.id
        
        # Auto-detect language from the /start command or set to auto
        self.set_user_language(user_id, 'auto')
        
        # Detect language from user's message if available
        detected_language = 'en'  # Default fallback
        if update.message.from_user.language_code:
            detected_language = update.message.from_user.language_code
        
        welcome_message = self.language_manager.get_message(detected_language, 'welcome')
        available_commands = self.language_manager.get_message(detected_language, 'available_commands')
        
        message = f"{welcome_message}\n\n{available_commands}\n\n🤖 سأكتشف لغتك تلقائياً من رسائلك!"
        
        await update.message.reply_text(message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        user_id = update.effective_user.id
        user_language = self.get_user_language(user_id)
        
        help_message = self.language_manager.get_message(user_language, 'help')
        available_commands = self.language_manager.get_message(user_language, 'available_commands')
        system_info = self.ai_handler.get_system_info()
        
        message = f"{help_message}\n\n{available_commands}\n\n{system_info}"
        await update.message.reply_text(message)
    
    async def language_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /language command - now shows current detected language"""
        user_id = update.effective_user.id
        user_language = self.get_user_language(user_id)
        
        if user_language == 'auto':
            user_language = Config.DEFAULT_LANGUAGE
        
        current_lang_name = self.language_manager.get_language_name(user_language)
        
        message = f"🔍 الكشف التلقائي للغة مفعل\n\nاللغة المكتشفة حالياً: {current_lang_name} ({user_language})\n\nسأكتشف لغتك تلقائياً من كل رسالة ترسلها!"
        
        await update.message.reply_text(message)
    
    async def detect_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /detect command - now always enabled"""
        message = "🔍 الكشف التلقائي للغة مفعل دائماً!\nأرسل أي رسالة وسأكتشف لغتك تلقائياً وأرد بنفس اللغة."
        await update.message.reply_text(message)
    
    async def translate_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /translate command"""
        if len(context.args) < 2:
            await update.message.reply_text(
                "🔄 **Translation Service**\n\n"
                "Usage: `/translate <target_language> <text>`\n"
                "Example: `/translate ar Hello world`\n"
                "Example: `/translate es How are you?`",
                parse_mode='Markdown'
            )
            return
        
        target_lang = context.args[0]
        text_to_translate = " ".join(context.args[1:])
        
        # Removed typing indicator for instant response
        
        try:
            result = await self.translation_service.translate_text(text_to_translate, target_lang)
            
            if 'error' in result:
                await update.message.reply_text(f"❌ Translation error: {result['error']}")
                return
            
            message = (
                f"🔄 **Translation Result**\n\n"
                f"**Original** ({result['source_language']}):\n{result['original_text']}\n\n"
                f"**Translated** ({result['target_language']}):\n{result['translated_text']}"
            )
            
            if result.get('from_cache'):
                message += "\n\n💾 *From cache*"
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Translation error: {e}")
            await update.message.reply_text("❌ Translation service temporarily unavailable.")
    
    async def language_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle language selection callbacks"""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        language_code = query.data.replace('lang_', '')
        
        if language_code == 'auto':
            self.set_user_language(user_id, 'auto')
            message = "🔍 Language auto-detection enabled!"
        else:
            self.set_user_language(user_id, language_code)
            language_name = self.language_manager.get_language_name(language_code)
            changed_message = self.language_manager.get_message(language_code, 'language_changed')
            message = f"{changed_message} ({language_name})"
        
        await query.edit_message_text(message)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle regular messages"""
        user_id = update.effective_user.id
        user_message = update.message.text
        
        # Always auto-detect language from user message
        detected_lang = self.language_manager.detect_language(user_message)
        if detected_lang:
            user_language = detected_lang
            # Save detected language for this user
            self.set_user_language(user_id, detected_lang)
        else:
            # Fallback to saved language or default
            user_language = self.get_user_language(user_id)
            if user_language == 'auto':
                user_language = Config.DEFAULT_LANGUAGE
        
        # Removed typing indicator for instant response
        
        try:
            # Generate AI response
            ai_response = self.ai_handler.generate_response(
                user_message, user_id, user_language
            )
            
            # Split long messages if needed
            if len(ai_response) > Config.MAX_MESSAGE_LENGTH:
                chunks = [ai_response[i:i+Config.MAX_MESSAGE_LENGTH] 
                         for i in range(0, len(ai_response), Config.MAX_MESSAGE_LENGTH)]
                for chunk in chunks:
                    await update.message.reply_text(chunk)
            else:
                await update.message.reply_text(ai_response)
                
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            error_message = self.language_manager.get_message(user_language, 'error')
            await update.message.reply_text(error_message)
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors"""
        logger.error(f"Update {update} caused error {context.error}")
    
    def run(self):
        """Run the bot"""
        # Create application
        application = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).build()
        
        # Add handlers
        application.add_handler(CommandHandler("start", self.start_command))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(CommandHandler("language", self.language_command))
        application.add_handler(CommandHandler("detect", self.detect_command))
        application.add_handler(CommandHandler("translate", self.translate_command))
        application.add_handler(CallbackQueryHandler(self.language_callback, pattern="^lang_"))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        application.add_error_handler(self.error_handler)
        
        # Add admin handlers
        for handler in self.admin_commands.get_handlers():
            application.add_handler(handler)
        
        # Start the bot
        print("Ariiiiise Bot is starting...")
        print(f"Supporting {Config.TOTAL_LANGUAGES} languages")
        print("Bot is running! Press Ctrl+C to stop.")
        
        application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    bot = AriiiiiseBot()
    bot.run()

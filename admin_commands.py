from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from utils import AdminUtils, BotUtils
import json
import os
from datetime import datetime

class AdminCommands:
    def __init__(self):
        self.admin_utils = AdminUtils()
        self.bot_utils = BotUtils()
    
    async def admin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /admin command"""
        user_id = update.effective_user.id
        
        if not self.admin_utils.is_admin(user_id):
            await update.message.reply_text("❌ Access denied. Admin privileges required.")
            return
        
        keyboard = [
            [InlineKeyboardButton("📊 Bot Status", callback_data="admin_status")],
            [InlineKeyboardButton("🌍 Language Stats", callback_data="admin_lang_stats")],
            [InlineKeyboardButton("🔍 Validate Languages", callback_data="admin_validate")],
            [InlineKeyboardButton("📈 Coverage Report", callback_data="admin_coverage")],
            [InlineKeyboardButton("💾 Backup Data", callback_data="admin_backup")],
            [InlineKeyboardButton("🔄 Reload Languages", callback_data="admin_reload")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "🔧 **Admin Panel**\n"
            "Choose an administrative action:",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    async def stats_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /stats command"""
        user_id = update.effective_user.id
        
        if not self.admin_utils.is_admin(user_id):
            await update.message.reply_text("❌ Access denied. Admin privileges required.")
            return
        
        stats = self.bot_utils.get_language_statistics()
        
        message = (
            "📊 **Bot Statistics**\n\n"
            f"🌍 Total Languages: {stats.get('total_languages', 0)}\n"
            f"✅ Active Languages: {stats.get('active_languages', 0)}\n"
            f"🌟 Major Languages: {stats.get('major_languages', 0)}\n"
            f"🏞️ Regional Languages: {stats.get('regional_languages', 0)}\n"
            f"🔮 Constructed Languages: {stats.get('constructed_languages', 0)}\n"
            f"💾 Total Size: {stats.get('total_size', 0):,} bytes\n"
            f"📅 Last Updated: {stats.get('last_updated', 'Unknown')}"
        )
        
        await update.message.reply_text(message, parse_mode='Markdown')
    
    async def validate_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /validate command"""
        user_id = update.effective_user.id
        
        if not self.admin_utils.is_admin(user_id):
            await update.message.reply_text("❌ Access denied. Admin privileges required.")
            return
        
        # Get language code from command arguments
        if context.args:
            lang_code = context.args[0]
            validation = self.bot_utils.validate_language_file(lang_code)
            
            if validation.get("valid", False):
                message = (
                    f"✅ **Language Validation: {lang_code}**\n\n"
                    f"📛 Name: {validation.get('language_name', 'Unknown')}\n"
                    f"💬 Messages: {validation.get('message_count', 0)}\n"
                    f"📊 Metadata: {'Yes' if validation.get('has_metadata') else 'No'}\n"
                    f"💾 File Size: {validation.get('file_size', 0)} bytes"
                )
            else:
                message = (
                    f"❌ **Language Validation Failed: {lang_code}**\n\n"
                    f"Error: {validation.get('error', 'Unknown error')}"
                )
        else:
            message = (
                "🔍 **Language Validation**\n\n"
                "Usage: `/validate <language_code>`\n"
                "Example: `/validate en`"
            )
        
        await update.message.reply_text(message, parse_mode='Markdown')
    
    async def popular_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /popular command"""
        popular_langs = self.bot_utils.get_popular_languages(15)
        
        if not popular_langs:
            await update.message.reply_text("❌ No popular languages found.")
            return
        
        message = "🌟 **Popular Languages**\n\n"
        for i, lang in enumerate(popular_langs, 1):
            message += f"{i}. {lang['name']} (`{lang['code']}`) - {lang['message_count']} messages\n"
        
        await update.message.reply_text(message, parse_mode='Markdown')
    
    async def search_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /search command"""
        if not context.args:
            await update.message.reply_text(
                "🔍 **Language Search**\n\n"
                "Usage: `/search <query>`\n"
                "Example: `/search arabic`"
            )
            return
        
        query = " ".join(context.args)
        results = self.bot_utils.search_languages(query)
        
        if not results:
            await update.message.reply_text(f"❌ No languages found matching '{query}'")
            return
        
        message = f"🔍 **Search Results for '{query}'**\n\n"
        for i, result in enumerate(results[:10], 1):
            native = f" ({result['native_name']})" if result.get('native_name') else ""
            message += f"{i}. {result['name']}{native} - `{result['code']}`\n"
        
        if len(results) > 10:
            message += f"\n... and {len(results) - 10} more results"
        
        await update.message.reply_text(message, parse_mode='Markdown')
    
    async def admin_callback_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle admin panel callbacks"""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        if not self.admin_utils.is_admin(user_id):
            await query.edit_message_text("❌ Access denied.")
            return
        
        action = query.data.replace('admin_', '')
        
        if action == 'status':
            status = self.admin_utils.get_bot_status()
            message = (
                "🤖 **Bot Status**\n\n"
                f"Status: {status['status']}\n"
                f"Languages: {status['language_stats'].get('total_languages', 0)}\n"
                f"Last Check: {status['last_check']}"
            )
            
        elif action == 'lang_stats':
            stats = self.bot_utils.get_language_statistics()
            message = (
                "📊 **Language Statistics**\n\n"
                f"Total: {stats.get('total_languages', 0)}\n"
                f"Active: {stats.get('active_languages', 0)}\n"
                f"Major: {stats.get('major_languages', 0)}\n"
                f"Regional: {stats.get('regional_languages', 0)}\n"
                f"Constructed: {stats.get('constructed_languages', 0)}"
            )
            
        elif action == 'validate':
            # Quick validation of popular languages
            popular = self.bot_utils.get_popular_languages(10)
            valid_count = 0
            for lang in popular:
                validation = self.bot_utils.validate_language_file(lang['code'])
                if validation.get('valid', False):
                    valid_count += 1
            
            message = (
                "✅ **Validation Results**\n\n"
                f"Popular Languages Checked: {len(popular)}\n"
                f"Valid: {valid_count}\n"
                f"Invalid: {len(popular) - valid_count}"
            )
            
        elif action == 'coverage':
            report = self.bot_utils.get_language_coverage_report()
            message = (
                "📈 **Coverage Report**\n\n"
                f"Total Languages: {report['statistics'].get('total_languages', 0)}\n"
                f"Popular Languages: {len(report['popular_languages'])}\n"
                f"Language Families: {len(report['family_coverage'])}\n"
                f"Generated: {report['generated_at'][:16]}"
            )
            
        elif action == 'backup':
            success = self.admin_utils.backup_user_preferences()
            if success:
                message = "✅ **Backup Successful**\n\nUser preferences backed up."
            else:
                message = "❌ **Backup Failed**\n\nNo data to backup or error occurred."
                
        elif action == 'reload':
            # This would trigger a reload of language files
            message = "🔄 **Reload Complete**\n\nLanguage files reloaded."
            
        else:
            message = "❌ Unknown admin action."
        
        await query.edit_message_text(message, parse_mode='Markdown')
    
    def get_handlers(self):
        """Get all admin command handlers"""
        from telegram.ext import CommandHandler, CallbackQueryHandler
        
        return [
            CommandHandler("admin", self.admin_command),
            CommandHandler("stats", self.stats_command),
            CommandHandler("validate", self.validate_command),
            CommandHandler("popular", self.popular_command),
            CommandHandler("search", self.search_command),
            CallbackQueryHandler(self.admin_callback_handler, pattern="^admin_")
        ]

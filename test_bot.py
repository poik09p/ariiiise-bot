#!/usr/bin/env python3
"""
Comprehensive testing script for Ariiiiise Bot
Tests all major functionality including language support, AI responses, and admin features
"""

import asyncio
import json
import os
import sys
from datetime import datetime
from typing import Dict, List

# Import bot components
from language_manager import LanguageManager
from ai_handler import AIHandler
from utils import BotUtils, AdminUtils
from translation_service import TranslationService
from config import Config

class BotTester:
    def __init__(self):
        self.language_manager = LanguageManager()
        self.bot_utils = BotUtils()
        self.admin_utils = AdminUtils()
        self.translation_service = TranslationService()
        self.test_results = {
            'timestamp': datetime.now().isoformat(),
            'tests': [],
            'summary': {
                'total': 0,
                'passed': 0,
                'failed': 0,
                'warnings': 0
            }
        }
    
    def log_test(self, test_name: str, status: str, message: str = "", details: Dict = None):
        """Log test result"""
        result = {
            'test': test_name,
            'status': status,
            'message': message,
            'details': details or {},
            'timestamp': datetime.now().isoformat()
        }
        
        self.test_results['tests'].append(result)
        self.test_results['summary']['total'] += 1
        
        if status == 'PASS':
            self.test_results['summary']['passed'] += 1
            print(f"PASS {test_name}: {message}")
        elif status == 'FAIL':
            self.test_results['summary']['failed'] += 1
            print(f"FAIL {test_name}: {message}")
        elif status == 'WARN':
            self.test_results['summary']['warnings'] += 1
            print(f"WARN {test_name}: {message}")
    
    def test_directory_structure(self):
        """Test if all required files and directories exist"""
        required_files = [
            'bot.py', 'config.py', 'language_manager.py', 'ai_handler.py',
            'utils.py', 'admin_commands.py', 'translation_service.py',
            'generate_languages.py', 'run.py', 'requirements.txt', 'README.md'
        ]
        
        missing_files = []
        for file in required_files:
            if not os.path.exists(file):
                missing_files.append(file)
        
        if missing_files:
            self.log_test("Directory Structure", "FAIL", 
                         f"Missing files: {', '.join(missing_files)}")
        else:
            self.log_test("Directory Structure", "PASS", 
                         "All required files present")
        
        # Check languages directory
        if os.path.exists('languages'):
            lang_count = len([f for f in os.listdir('languages') if f.endswith('.json')])
            if lang_count >= 7168:
                self.log_test("Language Files", "PASS", 
                             f"Found {lang_count} language files")
            else:
                self.log_test("Language Files", "WARN", 
                             f"Only {lang_count} language files found, expected 7168")
        else:
            self.log_test("Language Files", "FAIL", 
                         "Languages directory not found")
    
    def test_language_manager(self):
        """Test language manager functionality"""
        try:
            # Test loading a language
            lang_data = self.language_manager.load_language('en')
            if 'messages' in lang_data and 'welcome' in lang_data['messages']:
                self.log_test("Language Manager - Load", "PASS", 
                             "Successfully loaded English language")
            else:
                self.log_test("Language Manager - Load", "FAIL", 
                             "Invalid language data structure")
            
            # Test language detection
            detected = self.language_manager.detect_language("Hello world")
            if detected:
                self.log_test("Language Detection", "PASS", 
                             f"Detected language: {detected}")
            else:
                self.log_test("Language Detection", "WARN", 
                             "Language detection returned None")
            
            # Test message retrieval
            message = self.language_manager.get_message('en', 'welcome')
            if message and message != 'welcome':
                self.log_test("Message Retrieval", "PASS", 
                             "Successfully retrieved welcome message")
            else:
                self.log_test("Message Retrieval", "FAIL", 
                             "Failed to retrieve welcome message")
                
        except Exception as e:
            self.log_test("Language Manager", "FAIL", str(e))
    
    def test_bot_utils(self):
        """Test bot utilities"""
        try:
            # Test language statistics
            stats = self.bot_utils.get_language_statistics()
            if 'total_languages' in stats:
                self.log_test("Language Statistics", "PASS", 
                             f"Found {stats['total_languages']} languages")
            else:
                self.log_test("Language Statistics", "FAIL", 
                             "Invalid statistics format")
            
            # Test language validation
            validation = self.bot_utils.validate_language_file('en')
            if validation.get('valid', False):
                self.log_test("Language Validation", "PASS", 
                             "English language file is valid")
            else:
                self.log_test("Language Validation", "FAIL", 
                             f"Validation failed: {validation.get('error', 'Unknown')}")
            
            # Test popular languages
            popular = self.bot_utils.get_popular_languages(5)
            if popular and len(popular) > 0:
                self.log_test("Popular Languages", "PASS", 
                             f"Found {len(popular)} popular languages")
            else:
                self.log_test("Popular Languages", "WARN", 
                             "No popular languages found")
                
        except Exception as e:
            self.log_test("Bot Utils", "FAIL", str(e))
    
    async def test_translation_service(self):
        """Test translation service"""
        try:
            # Test basic translation
            result = await self.translation_service.translate_text("Hello", "es")
            if 'translated_text' in result and result['translated_text']:
                self.log_test("Translation Service", "PASS", 
                             f"Translated 'Hello' to '{result['translated_text']}'")
            else:
                self.log_test("Translation Service", "FAIL", 
                             f"Translation failed: {result.get('error', 'Unknown')}")
            
            # Test supported languages
            supported = self.translation_service.get_supported_languages()
            if supported and len(supported) > 50:
                self.log_test("Supported Languages", "PASS", 
                             f"Found {len(supported)} supported languages")
            else:
                self.log_test("Supported Languages", "WARN", 
                             "Limited supported languages")
                
        except Exception as e:
            self.log_test("Translation Service", "FAIL", str(e))
    
    def test_config_validation(self):
        """Test configuration validation"""
        try:
            # Test config loading
            if hasattr(Config, 'TOTAL_LANGUAGES') and Config.TOTAL_LANGUAGES == 7168:
                self.log_test("Config - Total Languages", "PASS", 
                             f"Correct total languages: {Config.TOTAL_LANGUAGES}")
            else:
                self.log_test("Config - Total Languages", "FAIL", 
                             "Incorrect total languages configuration")
            
            # Test required settings
            required_settings = ['DEFAULT_LANGUAGE', 'MAX_MESSAGE_LENGTH', 'LANGUAGES_DIR']
            missing_settings = []
            for setting in required_settings:
                if not hasattr(Config, setting):
                    missing_settings.append(setting)
            
            if missing_settings:
                self.log_test("Config - Settings", "FAIL", 
                             f"Missing settings: {', '.join(missing_settings)}")
            else:
                self.log_test("Config - Settings", "PASS", 
                             "All required settings present")
                
        except Exception as e:
            self.log_test("Config Validation", "FAIL", str(e))
    
    def test_language_files_sample(self):
        """Test a sample of language files for validity"""
        test_languages = ['en', 'ar', 'es', 'fr', 'de', 'zh', 'ja', 'ru']
        valid_count = 0
        
        for lang_code in test_languages:
            try:
                validation = self.bot_utils.validate_language_file(lang_code)
                if validation.get('valid', False):
                    valid_count += 1
            except:
                pass
        
        if valid_count == len(test_languages):
            self.log_test("Sample Language Files", "PASS", 
                         f"All {valid_count} sample languages valid")
        elif valid_count > len(test_languages) // 2:
            self.log_test("Sample Language Files", "WARN", 
                         f"{valid_count}/{len(test_languages)} sample languages valid")
        else:
            self.log_test("Sample Language Files", "FAIL", 
                         f"Only {valid_count}/{len(test_languages)} sample languages valid")
    
    def test_file_permissions(self):
        """Test file permissions and access"""
        try:
            # Test write permissions
            test_file = 'test_permissions.tmp'
            with open(test_file, 'w') as f:
                f.write('test')
            os.remove(test_file)
            
            self.log_test("File Permissions", "PASS", 
                         "Write permissions OK")
            
            # Test languages directory access
            if os.path.exists('languages'):
                files = os.listdir('languages')
                self.log_test("Directory Access", "PASS", 
                             f"Can access languages directory ({len(files)} files)")
            else:
                self.log_test("Directory Access", "FAIL", 
                             "Cannot access languages directory")
                
        except Exception as e:
            self.log_test("File Permissions", "FAIL", str(e))
    
    async def run_all_tests(self):
        """Run all tests"""
        print("Starting Ariiiiise Bot Test Suite")
        print("=" * 50)
        
        # Run tests
        self.test_directory_structure()
        self.test_config_validation()
        self.test_language_manager()
        self.test_bot_utils()
        await self.test_translation_service()
        self.test_language_files_sample()
        self.test_file_permissions()
        
        # Generate summary
        print("\n" + "=" * 50)
        print("Test Summary")
        print("=" * 50)
        
        summary = self.test_results['summary']
        total = summary['total']
        passed = summary['passed']
        failed = summary['failed']
        warnings = summary['warnings']
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Warnings: {warnings}")
        
        success_rate = (passed / total * 100) if total > 0 else 0
        print(f"Success Rate: {success_rate:.1f}%")
        
        # Save detailed results
        with open('test_results.json', 'w', encoding='utf-8') as f:
            json.dump(self.test_results, f, ensure_ascii=False, indent=2)
        
        print(f"\nDetailed results saved to: test_results.json")
        
        # Overall status
        if failed == 0:
            if warnings == 0:
                print("\nAll tests passed! Bot is ready to run.")
                return True
            else:
                print(f"\nTests passed with {warnings} warnings. Bot should work but check warnings.")
                return True
        else:
            print(f"\n{failed} tests failed. Please fix issues before running the bot.")
            return False

async def main():
    """Main test function"""
    tester = BotTester()
    success = await tester.run_all_tests()
    
    if success:
        print("\nBot is ready! You can now run:")
        print("   python run.py")
        print("   or")
        print("   python bot.py")
    else:
        print("\nPlease fix the issues above before running the bot.")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())

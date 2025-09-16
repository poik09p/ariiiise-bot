import json
import os
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import asyncio
from language_manager import LanguageManager

class BotUtils:
    def __init__(self):
        self.language_manager = LanguageManager()
    
    def get_language_statistics(self) -> Dict:
        """Get statistics about supported languages"""
        languages_dir = "languages"
        if not os.path.exists(languages_dir):
            return {"error": "Languages directory not found"}
        
        stats = {
            "total_languages": 0,
            "active_languages": 0,
            "major_languages": 0,
            "regional_languages": 0,
            "constructed_languages": 0,
            "file_sizes": [],
            "last_updated": datetime.now().isoformat()
        }
        
        major_lang_codes = [
            "en", "ar", "zh", "es", "fr", "de", "it", "pt", "ru", "ja", "ko", "hi"
        ]
        
        constructed_lang_codes = [
            "eo", "ia", "ie", "vo", "jbo", "tlh", "na-vi", "dot", "val", "qya", "sjn"
        ]
        
        for filename in os.listdir(languages_dir):
            if filename.endswith('.json') and filename != 'index.json':
                file_path = os.path.join(languages_dir, filename)
                file_size = os.path.getsize(file_path)
                stats["file_sizes"].append(file_size)
                stats["total_languages"] += 1
                
                lang_code = filename.replace('.json', '')
                
                if lang_code in major_lang_codes:
                    stats["major_languages"] += 1
                elif lang_code in constructed_lang_codes:
                    stats["constructed_languages"] += 1
                else:
                    stats["regional_languages"] += 1
                
                # Check if language is active
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        lang_data = json.load(f)
                        if lang_data.get('metadata', {}).get('status') == 'active':
                            stats["active_languages"] += 1
                except:
                    pass
        
        if stats["file_sizes"]:
            stats["average_file_size"] = sum(stats["file_sizes"]) / len(stats["file_sizes"])
            stats["total_size"] = sum(stats["file_sizes"])
        
        return stats
    
    def validate_language_file(self, language_code: str) -> Dict:
        """Validate a specific language file"""
        file_path = os.path.join("languages", f"{language_code}.json")
        
        if not os.path.exists(file_path):
            return {"valid": False, "error": "File not found"}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            required_fields = ["code", "name", "messages"]
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                return {
                    "valid": False, 
                    "error": f"Missing fields: {', '.join(missing_fields)}"
                }
            
            required_messages = [
                "welcome", "help", "language_changed", "error", 
                "choose_language", "available_commands"
            ]
            
            missing_messages = [
                msg for msg in required_messages 
                if msg not in data.get("messages", {})
            ]
            
            validation_result = {
                "valid": len(missing_messages) == 0,
                "language_code": language_code,
                "language_name": data.get("name", "Unknown"),
                "message_count": len(data.get("messages", {})),
                "has_metadata": "metadata" in data,
                "file_size": os.path.getsize(file_path)
            }
            
            if missing_messages:
                validation_result["missing_messages"] = missing_messages
            
            return validation_result
            
        except json.JSONDecodeError:
            return {"valid": False, "error": "Invalid JSON format"}
        except Exception as e:
            return {"valid": False, "error": str(e)}
    
    def get_popular_languages(self, limit: int = 20) -> List[Dict]:
        """Get list of most popular/common languages"""
        popular_codes = [
            "en", "ar", "zh", "zh-tw", "es", "fr", "de", "it", "pt", "ru",
            "ja", "ko", "hi", "bn", "ur", "tr", "fa", "he", "th", "vi",
            "id", "ms", "tl", "sw", "nl", "sv", "da", "no", "fi", "pl"
        ]
        
        popular_languages = []
        for code in popular_codes[:limit]:
            validation = self.validate_language_file(code)
            if validation.get("valid", False):
                popular_languages.append({
                    "code": code,
                    "name": validation.get("language_name", code.upper()),
                    "message_count": validation.get("message_count", 0)
                })
        
        return popular_languages
    
    def search_languages(self, query: str) -> List[Dict]:
        """Search for languages by name or code"""
        results = []
        languages_dir = "languages"
        
        if not os.path.exists(languages_dir):
            return results
        
        query_lower = query.lower()
        
        for filename in os.listdir(languages_dir):
            if filename.endswith('.json') and filename != 'index.json':
                lang_code = filename.replace('.json', '')
                
                if query_lower in lang_code.lower():
                    validation = self.validate_language_file(lang_code)
                    if validation.get("valid", False):
                        results.append({
                            "code": lang_code,
                            "name": validation.get("language_name", lang_code.upper()),
                            "match_type": "code"
                        })
                        continue
                
                # Search in language name
                try:
                    file_path = os.path.join(languages_dir, filename)
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        lang_name = data.get("name", "").lower()
                        native_name = data.get("native_name", "").lower()
                        
                        if (query_lower in lang_name or query_lower in native_name):
                            results.append({
                                "code": lang_code,
                                "name": data.get("name", lang_code.upper()),
                                "native_name": data.get("native_name", ""),
                                "match_type": "name"
                            })
                except:
                    continue
        
        return results[:50]  # Limit results
    
    async def batch_validate_languages(self, language_codes: List[str]) -> Dict:
        """Validate multiple language files in batch"""
        results = {
            "total": len(language_codes),
            "valid": 0,
            "invalid": 0,
            "details": []
        }
        
        for code in language_codes:
            validation = self.validate_language_file(code)
            results["details"].append(validation)
            
            if validation.get("valid", False):
                results["valid"] += 1
            else:
                results["invalid"] += 1
        
        return results
    
    def get_language_coverage_report(self) -> Dict:
        """Generate a comprehensive language coverage report"""
        stats = self.get_language_statistics()
        popular = self.get_popular_languages(50)
        
        # Check coverage of major language families
        language_families = {
            "Indo-European": ["en", "es", "fr", "de", "it", "pt", "ru", "hi", "bn", "ur"],
            "Sino-Tibetan": ["zh", "zh-tw", "my"],
            "Afroasiatic": ["ar", "he", "am"],
            "Niger-Congo": ["sw", "yo", "ig", "zu", "xh"],
            "Austronesian": ["id", "ms", "tl"],
            "Trans-New Guinea": ["huli", "enga"],
            "Japonic": ["ja"],
            "Koreanic": ["ko"],
            "Tai-Kadai": ["th"],
            "Austroasiatic": ["vi"]
        }
        
        family_coverage = {}
        for family, codes in language_families.items():
            covered = 0
            for code in codes:
                if self.validate_language_file(code).get("valid", False):
                    covered += 1
            family_coverage[family] = {
                "total": len(codes),
                "covered": covered,
                "percentage": (covered / len(codes)) * 100 if codes else 0
            }
        
        return {
            "statistics": stats,
            "popular_languages": popular,
            "family_coverage": family_coverage,
            "generated_at": datetime.now().isoformat()
        }

class AdminUtils:
    def __init__(self):
        self.bot_utils = BotUtils()
    
    def is_admin(self, user_id: int) -> bool:
        """Check if user is admin (you can customize this)"""
        admin_ids = [123456789]  # Add your admin user IDs here
        return user_id in admin_ids
    
    def get_bot_status(self) -> Dict:
        """Get comprehensive bot status"""
        return {
            "status": "running",
            "uptime": "N/A",  # You can implement uptime tracking
            "language_stats": self.bot_utils.get_language_statistics(),
            "memory_usage": "N/A",  # You can implement memory tracking
            "last_check": datetime.now().isoformat()
        }
    
    def backup_user_preferences(self) -> bool:
        """Backup user preferences"""
        try:
            if os.path.exists("user_preferences.json"):
                backup_name = f"user_preferences_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                os.rename("user_preferences.json", backup_name)
                return True
        except:
            pass
        return False

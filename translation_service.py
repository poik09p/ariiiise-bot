import asyncio
from typing import Dict, List, Optional, Tuple
from deep_translator import GoogleTranslator
import json
import os
from datetime import datetime

class TranslationService:
    def __init__(self):
        self.translation_cache = {}
        self.load_cache()
    
    def load_cache(self):
        """Load translation cache from file"""
        try:
            if os.path.exists('translation_cache.json'):
                with open('translation_cache.json', 'r', encoding='utf-8') as f:
                    self.translation_cache = json.load(f)
        except:
            self.translation_cache = {}
    
    def save_cache(self):
        """Save translation cache to file"""
        try:
            with open('translation_cache.json', 'w', encoding='utf-8') as f:
                json.dump(self.translation_cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving translation cache: {e}")
    
    def get_cache_key(self, text: str, source: str, target: str) -> str:
        """Generate cache key for translation"""
        return f"{source}_{target}_{hash(text)}"
    
    async def translate_text(self, text: str, target_lang: str, source_lang: str = 'auto') -> Dict:
        """Translate text with caching"""
        cache_key = self.get_cache_key(text, source_lang, target_lang)
        
        # Check cache first
        if cache_key in self.translation_cache:
            cached = self.translation_cache[cache_key]
            cached['from_cache'] = True
            return cached
        
        try:
            # Perform translation using deep-translator
            if source_lang == 'auto':
                translator = GoogleTranslator(target=target_lang)
                translated_text = translator.translate(text)
                detected_lang = 'auto'
            else:
                translator = GoogleTranslator(source=source_lang, target=target_lang)
                translated_text = translator.translate(text)
                detected_lang = source_lang
            
            translation_result = {
                'original_text': text,
                'translated_text': translated_text,
                'source_language': detected_lang,
                'target_language': target_lang,
                'timestamp': datetime.now().isoformat(),
                'from_cache': False
            }
            
            # Cache the result
            self.translation_cache[cache_key] = translation_result
            self.save_cache()
            
            return translation_result
            
        except Exception as e:
            return {
                'error': str(e),
                'original_text': text,
                'source_language': source_lang,
                'target_language': target_lang,
                'from_cache': False
            }
    
    async def batch_translate(self, texts: List[str], target_lang: str, source_lang: str = 'auto') -> List[Dict]:
        """Translate multiple texts in batch"""
        results = []
        
        for text in texts:
            result = await self.translate_text(text, target_lang, source_lang)
            results.append(result)
            
            # Small delay to avoid rate limiting
            await asyncio.sleep(0.1)
        
        return results
    
    async def translate_language_file(self, source_lang: str, target_lang: str) -> Dict:
        """Translate an entire language file to another language"""
        source_file = f"languages/{source_lang}.json"
        target_file = f"languages/{target_lang}.json"
        
        if not os.path.exists(source_file):
            return {'error': f'Source language file {source_lang} not found'}
        
        try:
            with open(source_file, 'r', encoding='utf-8') as f:
                source_data = json.load(f)
            
            # Create target language data structure
            target_data = {
                'code': target_lang,
                'name': f'Auto-translated from {source_lang}',
                'native_name': target_lang.upper(),
                'messages': {},
                'metadata': {
                    'created': datetime.now().isoformat(),
                    'version': '1.0',
                    'status': 'auto-translated',
                    'source_language': source_lang
                }
            }
            
            # Translate all messages
            messages = source_data.get('messages', {})
            translated_count = 0
            
            for key, message in messages.items():
                try:
                    translator = GoogleTranslator(source=source_lang, target=target_lang)
                    translated_text = translator.translate(message)
                    target_data['messages'][key] = translated_text
                    translated_count += 1
                except:
                    target_data['messages'][key] = message  # Keep original if translation fails
                
                # Small delay to avoid rate limiting
                await asyncio.sleep(0.1)
            
            # Save translated file
            with open(target_file, 'w', encoding='utf-8') as f:
                json.dump(target_data, f, ensure_ascii=False, indent=2)
            
            return {
                'success': True,
                'source_language': source_lang,
                'target_language': target_lang,
                'translated_messages': translated_count,
                'total_messages': len(messages),
                'output_file': target_file
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def get_supported_languages(self) -> Dict:
        """Get list of supported languages for translation"""
        # Google Translate supported languages
        supported = {
            'af': 'Afrikaans', 'sq': 'Albanian', 'am': 'Amharic', 'ar': 'Arabic',
            'hy': 'Armenian', 'az': 'Azerbaijani', 'eu': 'Basque', 'be': 'Belarusian',
            'bn': 'Bengali', 'bs': 'Bosnian', 'bg': 'Bulgarian', 'ca': 'Catalan',
            'ceb': 'Cebuano', 'ny': 'Chichewa', 'zh': 'Chinese', 'co': 'Corsican',
            'hr': 'Croatian', 'cs': 'Czech', 'da': 'Danish', 'nl': 'Dutch',
            'en': 'English', 'eo': 'Esperanto', 'et': 'Estonian', 'tl': 'Filipino',
            'fi': 'Finnish', 'fr': 'French', 'fy': 'Frisian', 'gl': 'Galician',
            'ka': 'Georgian', 'de': 'German', 'el': 'Greek', 'gu': 'Gujarati',
            'ht': 'Haitian Creole', 'ha': 'Hausa', 'haw': 'Hawaiian', 'he': 'Hebrew',
            'hi': 'Hindi', 'hmn': 'Hmong', 'hu': 'Hungarian', 'is': 'Icelandic',
            'ig': 'Igbo', 'id': 'Indonesian', 'ga': 'Irish', 'it': 'Italian',
            'ja': 'Japanese', 'jw': 'Javanese', 'kn': 'Kannada', 'kk': 'Kazakh',
            'km': 'Khmer', 'ko': 'Korean', 'ku': 'Kurdish', 'ky': 'Kyrgyz',
            'lo': 'Lao', 'la': 'Latin', 'lv': 'Latvian', 'lt': 'Lithuanian',
            'lb': 'Luxembourgish', 'mk': 'Macedonian', 'mg': 'Malagasy',
            'ms': 'Malay', 'ml': 'Malayalam', 'mt': 'Maltese', 'mi': 'Maori',
            'mr': 'Marathi', 'mn': 'Mongolian', 'my': 'Myanmar', 'ne': 'Nepali',
            'no': 'Norwegian', 'ps': 'Pashto', 'fa': 'Persian', 'pl': 'Polish',
            'pt': 'Portuguese', 'pa': 'Punjabi', 'ro': 'Romanian', 'ru': 'Russian',
            'sm': 'Samoan', 'gd': 'Scots Gaelic', 'sr': 'Serbian', 'st': 'Sesotho',
            'sn': 'Shona', 'sd': 'Sindhi', 'si': 'Sinhala', 'sk': 'Slovak',
            'sl': 'Slovenian', 'so': 'Somali', 'es': 'Spanish', 'su': 'Sundanese',
            'sw': 'Swahili', 'sv': 'Swedish', 'tg': 'Tajik', 'ta': 'Tamil',
            'te': 'Telugu', 'th': 'Thai', 'tr': 'Turkish', 'uk': 'Ukrainian',
            'ur': 'Urdu', 'uz': 'Uzbek', 'vi': 'Vietnamese', 'cy': 'Welsh',
            'xh': 'Xhosa', 'yi': 'Yiddish', 'yo': 'Yoruba', 'zu': 'Zulu'
        }
        
        return supported
    
    def clear_cache(self):
        """Clear translation cache"""
        self.translation_cache = {}
        if os.path.exists('translation_cache.json'):
            os.remove('translation_cache.json')
    
    def get_cache_stats(self) -> Dict:
        """Get translation cache statistics"""
        return {
            'total_cached_translations': len(self.translation_cache),
            'cache_file_exists': os.path.exists('translation_cache.json'),
            'cache_size_bytes': os.path.getsize('translation_cache.json') if os.path.exists('translation_cache.json') else 0
        }

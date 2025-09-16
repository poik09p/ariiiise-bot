#!/usr/bin/env python3
"""
Top 130 most spoken languages worldwide
"""

TOP_50_LANGUAGES = {
    # Top 50 Most Spoken Languages Worldwide
    'en': 'English',
    'zh': 'Chinese (Mandarin)', 
    'hi': 'Hindi',
    'es': 'Spanish',
    'fr': 'French',
    'ar': 'Arabic',
    'bn': 'Bengali',
    'pt': 'Portuguese',
    'ru': 'Russian',
    'ur': 'Urdu',
    'id': 'Indonesian',
    'de': 'German',
    'ja': 'Japanese',
    'sw': 'Swahili',
    'mr': 'Marathi',
    'te': 'Telugu',
    'tr': 'Turkish',
    'ta': 'Tamil',
    'yue': 'Cantonese',
    'vi': 'Vietnamese',
    'ko': 'Korean',
    'it': 'Italian',
    'th': 'Thai',
    'gu': 'Gujarati',
    'ml': 'Malayalam',
    'kn': 'Kannada',
    'or': 'Odia',
    'pa': 'Punjabi',
    'ro': 'Romanian',
    'az': 'Azerbaijani',
    'fa': 'Persian',
    'my': 'Burmese',
    'uk': 'Ukrainian',
    'am': 'Amharic',
    'nl': 'Dutch',
    'uz': 'Uzbek',
    'ms': 'Malay',
    'ne': 'Nepali',
    'si': 'Sinhala',
    'km': 'Khmer',
    'so': 'Somali',
    'he': 'Hebrew',
    'zu': 'Zulu',
    'cs': 'Czech',
    'hu': 'Hungarian',
    'pl': 'Polish',
    'sv': 'Swedish',
    'no': 'Norwegian',
    'da': 'Danish',
    'fi': 'Finnish'
}

def get_top_languages():
    """Get the top 50 languages dictionary"""
    return TOP_50_LANGUAGES

def is_supported_language(lang_code):
    """Check if a language code is in the top 50"""
    return lang_code in TOP_50_LANGUAGES

def get_language_name(lang_code):
    """Get the full name of a language from its code"""
    return TOP_50_LANGUAGES.get(lang_code, 'Unknown Language')

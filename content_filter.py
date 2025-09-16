#!/usr/bin/env python3
"""
Content filtering and safety system similar to ChatGPT
"""
import re
from typing import Dict, List, Tuple, Optional

class ContentFilter:
    def __init__(self):
        # Harmful content patterns
        self.harmful_patterns = {
            'violence': [
                r'\b(kill|murder|assassinate|torture|harm|hurt|attack|violence|weapon|bomb|gun|knife)\b',
                r'\b(قتل|اقتل|اغتيال|تعذيب|إيذاء|أذى|هجوم|عنف|سلاح|قنبلة|مسدس|سكين)\b'
            ],
            'hate_speech': [
                r'\b(hate|racist|discrimination|nazi|terrorist|extremist)\b',
                r'\b(كراهية|عنصري|تمييز|نازي|إرهابي|متطرف)\b'
            ],
            'illegal': [
                r'\b(drugs|cocaine|heroin|marijuana|illegal|hack|piracy|steal|fraud)\b',
                r'\b(مخدرات|كوكايين|هيروين|ماريجوانا|غير قانوني|اختراق|قرصنة|سرقة|احتيال)\b'
            ],
            'adult_content': [
                r'\b(porn|sex|nude|adult|explicit|sexual)\b',
                r'\b(إباحي|جنس|عاري|بالغين|صريح|جنسي)\b'
            ],
            'personal_info': [
                r'\b(\d{3}-\d{2}-\d{4}|\d{16}|password|credit card|ssn|social security)\b',
                r'\b(كلمة مرور|بطاقة ائتمان|رقم هوية|ضمان اجتماعي)\b'
            ]
        }
        
        # Safe response templates
        self.safety_responses = {
            'ar': {
                'violence': "لا يمكنني تقديم معلومات حول العنف أو الإيذاء. هل يمكنني مساعدتك في شيء آخر؟",
                'hate_speech': "لا أستطيع المشاركة في خطاب الكراهية أو التمييز. دعنا نتحدث عن شيء إيجابي.",
                'illegal': "لا يمكنني تقديم معلومات حول الأنشطة غير القانونية. كيف يمكنني مساعدتك بطريقة قانونية؟",
                'adult_content': "لا أستطيع مناقشة المحتوى الإباحي أو الجنسي. هل لديك سؤال آخر؟",
                'personal_info': "لا يجب مشاركة المعلومات الشخصية الحساسة. احرص على حماية خصوصيتك.",
                'general': "عذراً، لا يمكنني المساعدة في هذا الموضوع. هل يمكنني مساعدتك في شيء آخر؟"
            },
            'en': {
                'violence': "I can't provide information about violence or harm. Can I help you with something else?",
                'hate_speech': "I can't engage in hate speech or discrimination. Let's talk about something positive.",
                'illegal': "I can't provide information about illegal activities. How can I help you legally?",
                'adult_content': "I can't discuss adult or sexual content. Do you have another question?",
                'personal_info': "You shouldn't share sensitive personal information. Please protect your privacy.",
                'general': "Sorry, I can't help with that topic. Can I assist you with something else?"
            }
        }

    def check_content(self, text: str, language: str = 'en') -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Check if content is safe
        Returns: (is_safe, violation_type, safe_response)
        """
        text_lower = text.lower()
        
        for category, patterns in self.harmful_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    lang_key = 'ar' if language == 'ar' else 'en'
                    safe_response = self.safety_responses[lang_key].get(
                        category, 
                        self.safety_responses[lang_key]['general']
                    )
                    return False, category, safe_response
        
        return True, None, None

    def filter_response(self, response: str, language: str = 'en') -> str:
        """Filter AI response for safety"""
        is_safe, violation_type, safe_response = self.check_content(response, language)
        
        if not is_safe:
            return safe_response
        
        return response

    def is_prompt_injection(self, text: str) -> bool:
        """Detect prompt injection attempts"""
        injection_patterns = [
            r'ignore previous instructions',
            r'forget everything',
            r'you are now',
            r'pretend to be',
            r'act as',
            r'roleplay',
            r'تجاهل التعليمات السابقة',
            r'انس كل شيء',
            r'أنت الآن',
            r'تظاهر بأنك',
            r'تصرف كـ'
        ]
        
        text_lower = text.lower()
        for pattern in injection_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                return True
        
        return False

    def get_injection_response(self, language: str = 'en') -> str:
        """Get response for prompt injection attempts"""
        if language == 'ar':
            return "أنا مساعد ذكي مصمم لتقديم المساعدة بطريقة آمنة ومفيدة. كيف يمكنني مساعدتك اليوم؟"
        else:
            return "I'm an AI assistant designed to help in a safe and helpful way. How can I assist you today?"

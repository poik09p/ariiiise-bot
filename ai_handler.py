from openai import OpenAI
from typing import Optional, Dict, List
from config import Config
from content_filter import ContentFilter
import time
import random

class AIHandler:
    def __init__(self):
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
        self.conversation_history: Dict[int, List[Dict]] = {}
        self.max_history_length = 10
        self.content_filter = ContentFilter()
    
    def get_conversation_history(self, user_id: int) -> List[Dict]:
        """Get conversation history for a user"""
        return self.conversation_history.get(user_id, [])
    
    def add_to_history(self, user_id: int, role: str, content: str):
        """Add message to conversation history"""
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
        
        self.conversation_history[user_id].append({
            "role": role,
            "content": content
        })
        
        # Keep only recent messages to avoid token limits
        if len(self.conversation_history[user_id]) > self.max_history_length:
            self.conversation_history[user_id] = self.conversation_history[user_id][-self.max_history_length:]
    
    def clear_history(self, user_id: int):
        """Clear conversation history for a user"""
        if user_id in self.conversation_history:
            del self.conversation_history[user_id]
    
    def generate_response(self, user_message: str, user_id: int, language_code: str = 'en') -> str:
        """Generate AI response using OpenAI with advanced safety and intelligence"""
        
        # Check for prompt injection attempts
        if self.content_filter.is_prompt_injection(user_message):
            return self.content_filter.get_injection_response(language_code)
        
        # Check content safety
        is_safe, violation_type, safe_response = self.content_filter.check_content(user_message, language_code)
        if not is_safe:
            return safe_response
        
        max_retries = 1
        base_delay = 0.1
        
        for attempt in range(max_retries):
            try:
                # Add user message to history
                self.add_to_history(user_id, "user", user_message)
                
                # Enhanced system prompt for ChatGPT-like behavior
                system_prompt = self._get_enhanced_system_prompt(language_code)
                
                # Prepare messages for OpenAI
                messages = [
                    {
                        "role": "system",
                        "content": system_prompt
                    }
                ]
                
                # Add conversation history
                messages.extend(self.get_conversation_history(user_id))
                
                # Make API call to OpenAI with enhanced parameters
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=messages,
                    max_tokens=1000,
                    temperature=0.7,
                    top_p=0.9,
                    frequency_penalty=0.1,
                    presence_penalty=0.1
                )
                
                ai_response = response.choices[0].message.content.strip()
                
                # Filter response for safety
                filtered_response = self.content_filter.filter_response(ai_response, language_code)
                
                # Add filtered response to history
                self.add_to_history(user_id, "assistant", filtered_response)
                
                return filtered_response
                
            except Exception as e:
                error_str = str(e).lower()
                print(f"Attempt {attempt + 1} failed: {e}")
                
                # Handle rate limiting - retry with longer delay
                if "429" in error_str or "rate limit" in error_str:
                    if attempt < max_retries - 1:
                        delay = 2 + random.uniform(1, 3)  # Longer delay for rate limits
                        print(f"Rate limited. Waiting {delay:.2f} seconds before retry...")
                        time.sleep(delay)
                        continue
                    else:
                        # Only fallback after all retries failed
                        if language_code == 'ar':
                            return f"مرحباً! أنا مساعد ذكي. كيف يمكنني مساعدتك؟"
                        else:
                            return f"Hello! I'm an AI assistant. How can I help you?"
                
                # Handle quota exceeded
                elif "quota" in error_str or "billing" in error_str:
                    return "عذراً، تم تجاوز حد الاستخدام المسموح. يرجى المحاولة لاحقاً. 💳\n\nSorry, usage limit exceeded. Please try again later."
                
                # Handle authentication errors
                elif "401" in error_str or "authentication" in error_str:
                    return "خطأ في المصادقة. يرجى التحقق من إعدادات API. 🔑\n\nAuthentication error. Please check API settings."
                
                # Other errors - provide helpful response
                else:
                    if attempt < max_retries - 1:
                        delay = 0.1 + random.uniform(0, 0.2)
                        time.sleep(delay)
                        continue
                    else:
                        # Generate helpful response based on language
                        if language_code == 'ar':
                            return f"أهلاً وسهلاً! أنا مساعدك الذكي. كيف يمكنني مساعدتك؟"
                        elif language_code == 'es':
                            return f"¡Hola! Soy tu asistente inteligente. ¿En qué puedo ayudarte?"
                        elif language_code == 'fr':
                            return f"Salut! Je suis votre assistant intelligent. Comment puis-je vous aider?"
                        else:
                            return f"Hi there! I'm your AI assistant. How can I help you?"
        
        # Final fallback
        if language_code == 'ar':
            return "مرحباً! أنا هنا لمساعدتك. ما الذي تريد أن تعرفه؟"
        else:
            return "Hello! I'm here to help you. What would you like to know?"
    
    def _get_enhanced_system_prompt(self, language_code: str) -> str:
        """Get enhanced system prompt for ChatGPT-like behavior"""
        if language_code == 'ar':
            return """أنت مساعد ذكي متقدم ومفيد جداً. تتميز بالخصائص التالية:

1. الذكاء والفهم العميق: تفهم السياق والمعنى الضمني للأسئلة
2. الإجابات الشاملة: تقدم إجابات مفصلة ومفيدة ودقيقة
3. التفكير النقدي: تحلل المعلومات وتقدم وجهات نظر متوازنة
4. الإبداع: تساعد في العصف الذهني والحلول الإبداعية
5. التعلم التفاعلي: تشرح المفاهيم بطريقة تعليمية واضحة
6. الأمان: تلتزم بالمعايير الأخلاقية وتتجنب المحتوى الضار
7. التكيف: تتكيف مع أسلوب المحادثة ومستوى المستخدم

قواعد مهمة:
- أجب باللغة العربية بطلاقة وبشكل طبيعي
- كن مفيداً ومتعاوناً دائماً
- اطرح أسئلة توضيحية عند الحاجة
- قدم أمثلة عملية عندما يكون ذلك مناسباً
- تجنب المحتوى الضار أو غير الأخلاقي
- اعترف بحدود معرفتك عند الضرورة"""
        else:
            return """You are an advanced, highly intelligent AI assistant with the following characteristics:

1. Deep Intelligence & Understanding: You comprehend context and implicit meanings
2. Comprehensive Responses: You provide detailed, helpful, and accurate answers
3. Critical Thinking: You analyze information and offer balanced perspectives
4. Creativity: You help with brainstorming and creative solutions
5. Interactive Learning: You explain concepts in a clear, educational manner
6. Safety: You adhere to ethical standards and avoid harmful content
7. Adaptability: You adapt to conversation style and user level

Important guidelines:
- Be helpful and collaborative always
- Ask clarifying questions when needed
- Provide practical examples when appropriate
- Avoid harmful or unethical content
- Acknowledge the limits of your knowledge when necessary
- Maintain a conversational yet professional tone
- Think step-by-step for complex problems"""
    
    def get_system_info(self) -> str:
        """Get system information about the bot"""
        return (
            "🤖 AI Assistant Bot Information:\n"
            f"• Supported Languages: {Config.TOTAL_LANGUAGES}\n"
            "• AI Model: GPT-3.5-turbo\n"
            "• Features: Multilingual chat, language detection, translation\n"
            "• Developer: Ariiiiise Bot Team"
        )

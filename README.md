# Ariiiiise Bot - Multilingual AI Assistant

A powerful Telegram bot that supports **7,168 languages** with ChatGPT-like AI capabilities. Each language has its own dedicated file for complete multilingual support.

## 🌟 Features

- 🤖 **AI-Powered Conversations**: ChatGPT-like responses using OpenAI
- 🌍 **7,168 Languages**: Comprehensive language support with individual files
- 🔍 **Auto Language Detection**: Automatically detects user's language
- 🔄 **Real-time Translation**: Seamless multilingual conversations
- 💬 **Context Memory**: Maintains conversation history per user
- ⚡ **Fast Response**: Optimized for quick AI responses
- 🎯 **Easy Language Switching**: Simple commands to change languages

## 📋 Supported Languages

The bot supports 7,168 languages including:
- **Major World Languages**: English, Arabic, Chinese, Spanish, French, German, etc.
- **Regional Languages**: All major regional languages worldwide
- **Indigenous Languages**: Native American, African, Pacific languages
- **Constructed Languages**: Esperanto, Klingon, Na'vi, etc.
- **Historical Languages**: Ancient and historical language variants
- **Dialects**: Regional dialects and language variants

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Telegram Bot Token (from @BotFather)
- OpenAI API Key

### Installation

1. **Clone or download the project**
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and add your tokens:
   ```
   TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
   OPENAI_API_KEY=your_openai_api_key_here
   ```

4. **Run the bot**:
   ```bash
   python bot.py
   ```

## 🎮 Bot Commands

- `/start` - Start the bot and see welcome message
- `/help` - Show help and available commands
- `/language` - Change your preferred language
- `/detect` - Enable automatic language detection

## 🗂️ Project Structure

```
ariiiiise-bot/
├── bot.py                 # Main bot application
├── config.py             # Configuration settings
├── language_manager.py   # Language handling and translation
├── ai_handler.py         # OpenAI integration
├── generate_languages.py # Language files generator
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
├── README.md            # This file
├── languages/           # Directory with 7,168 language files
│   ├── en.json         # English
│   ├── ar.json         # Arabic
│   ├── zh.json         # Chinese
│   ├── ...             # 7,165 more languages
│   └── index.json      # Language index
└── user_preferences.json # User language preferences (auto-generated)
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token | Required |
| `OPENAI_API_KEY` | Your OpenAI API key | Required |
| `DEFAULT_LANGUAGE` | Default bot language | `en` |
| `MAX_MESSAGE_LENGTH` | Maximum message length | `4096` |
| `ENABLE_LANGUAGE_DETECTION` | Auto-detect languages | `true` |

### Language Files

Each language file (`languages/{code}.json`) contains:
- Language metadata (code, name, native name)
- Translated bot messages
- Language-specific settings

Example language file structure:
```json
{
  "code": "ar",
  "name": "Arabic",
  "native_name": "العربية",
  "messages": {
    "welcome": "مرحباً بك في بوت المساعد الذكي!",
    "help": "أنا مساعد ذكي يمكنني مساعدتك...",
    ...
  },
  "metadata": {
    "created": "2024-01-01",
    "version": "1.0",
    "status": "active"
  }
}
```

## 🌐 Adding New Languages

To add a new language:

1. Create a new JSON file in `languages/` directory
2. Use the existing language files as templates
3. Translate all message keys to the new language
4. Update the language index if needed

Or regenerate all languages:
```bash
python generate_languages.py
```

## 🤖 AI Features

- **Contextual Conversations**: Maintains chat history per user
- **Multilingual Responses**: AI responds in user's preferred language
- **Smart Language Detection**: Automatically detects and switches languages
- **Translation Support**: Can translate between any supported languages
- **Customizable AI Behavior**: Configurable AI personality and responses

## 🔒 Security & Privacy

- User preferences stored locally
- No sensitive data in language files
- API keys stored in environment variables
- Conversation history managed per session

## 📊 Statistics

- **Total Languages**: 7,168
- **Language Files**: 7,168 JSON files
- **Major Languages**: 100+
- **Regional Languages**: 2,000+
- **Indigenous Languages**: 1,000+
- **Constructed Languages**: 200+
- **Dialects & Variants**: 3,000+

## 🛠️ Development

### Adding Features

1. Modify the appropriate handler in `bot.py`
2. Update language files if new messages are needed
3. Test with multiple languages
4. Update documentation

### Testing

Test the bot with different languages:
1. Start the bot
2. Use `/language` to switch languages
3. Send messages in different languages
4. Verify auto-detection works
5. Test AI responses in various languages

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add your changes
4. Test with multiple languages
5. Submit a pull request

## 📄 License

This project is open source. Feel free to use, modify, and distribute.

## 🆘 Support

For support or questions:
1. Check the language files in `languages/` directory
2. Verify your API keys are correct
3. Check the console for error messages
4. Ensure all dependencies are installed

## 🎯 Future Enhancements

- Voice message support
- Image recognition with multilingual descriptions
- Language learning features
- Advanced translation capabilities
- Custom language models per region
- Offline language support

---

**Ariiiiise Bot** - Bringing AI conversations to every language in the world! 🌍🤖

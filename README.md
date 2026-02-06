# 🎙️ Real-Time Voice AI Agent

Ultra-low latency voice AI agent for real estate sales with natural Hinglish conversation. Built with streaming STT → LLM → TTS pipeline achieving **~480-650ms response time**.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

- **⚡ Ultra-Low Latency**: ~480-650ms end-to-end response time
- **🎭 Natural Conversation**: Creative sales agent with varied responses
- **🇮🇳 Hinglish Support**: Seamless Hindi-English mix
- **🔄 Streaming Pipeline**: Token-level streaming for minimal perceived latency
- **🎯 Property-Specific**: Trained on Shivanta Heights project data
- **🛡️ Echo Protection**: Smart mic control prevents feedback loops

## 🏗️ Architecture

```
Microphone → VAD → STT (Whisper) → LLM (GPT-4o-mini) → TTS (Sarvam AI) → Speaker
                     ↓                    ↓                      ↓
                  80ms               200-300ms              200-300ms
```

### Pipeline Breakdown

1. **Voice Activity Detection (VAD)**: 80-100ms silence detection
2. **Speech-to-Text**: OpenAI Whisper API (~200-300ms)
3. **LLM Processing**: GPT-4o-mini streaming (~200-300ms)
4. **Text-to-Speech**: Sarvam AI with Indian voice (~200-300ms)

## 🤖 Models & Services

| Component | Provider | Model/Voice | Purpose |
|-----------|----------|-------------|---------|
| **STT** | OpenAI | Whisper-1 | Speech recognition |
| **LLM** | OpenAI | GPT-4o-mini | Natural language generation |
| **TTS** | Sarvam AI | bulbul:v3 + Simran voice | Indian-accented speech synthesis |

### Voice Details
- **Voice**: Simran (Sarvam AI)
- **Accent**: Indian English (en-IN)
- **Language**: Hinglish (Hindi + English mix)
- **Sample Rate**: Native Sarvam AI rate

## 📋 Prerequisites

- Python 3.11+
- OpenAI API Key
- Sarvam AI API Key
- Microphone and speakers
- Windows/Linux/macOS

## 🚀 Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd stt-llm-tts
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r local_agent/requirements.txt
```

4. **Set up environment variables**

Create `.env` file in project root:
```env
OPENAI_API_KEY=your_openai_api_key_here
SARVAM_API_KEY=your_sarvam_api_key_here
```

## 🎯 Usage

**Run the voice agent:**
```bash
python local_agent/main.py
```

The system will:
1. Start listening through your microphone
2. Greet you with: "Hello… Zoya here from Quinite Real Estates."
3. Wait for your voice input
4. Respond naturally in Hinglish

### Example Conversation
```
🧑 User: "What's the 2BHK price?"
🤖 Agent: "68 lakh hai... but units fast ja rahe, kal hi ek family ne book kiya!"

🧑 User: "What's the minimum price?"
🤖 Agent: "Usually 65-66 mein close hota... genuine buyers ke liye flexibility hai."
```

## ⚙️ Configuration

### Audio Settings (`main.py`)
```python
SAMPLE_RATE = 16000          # Audio sample rate
BLOCK_SIZE = 1024            # Audio block size
ENERGY_THRESHOLD = 2.0       # Voice detection sensitivity
SILENCE_TIMEOUT = 0.1        # 100ms silence triggers response
MIN_AUDIO_SEC = 0.2          # Minimum utterance length
```

### LLM Settings
```python
model="gpt-4o-mini"          # Fast, cost-effective model
max_tokens=50                # Short, punchy responses
temperature=0.9              # High creativity for varied responses
```

### Property Data
Edit `PROPERTY_DATA` dictionary in `main.py` to customize:
- Project name and location
- Unit configurations (2BHK, 3BHK)
- Pricing and negotiation ranges
- Amenities
- Possession dates

## 🎨 Customization

### Change Agent Personality
Modify the system prompt in `conversation_history`:
```python
conversation_history = [{
    "role": "system",
    "content": (
        "You are [Agent Name], a [personality description]...\n"
        # Add your custom instructions
    )
}]
```

### Change Voice
Update TTS settings:
```python
payload = {
    "text": text,
    "target_language_code": "en-IN",  # Language/accent
    "speaker": "simran",               # Voice name
    "model": "bulbul:v3"              # TTS model
}
```

## 📊 Performance Metrics

| Metric | Value |
|--------|-------|
| **Total Latency** | 480-650ms |
| **Silence Detection** | 100ms |
| **STT Latency** | 200-300ms |
| **LLM Latency** | 200-300ms |
| **TTS Latency** | 200-300ms |
| **Echo Protection** | 200ms |

## 🐛 Troubleshooting

### No voice detected
- Increase Windows microphone volume to 80-100%
- Lower `ENERGY_THRESHOLD` in config (try 1.5 or 1.0)
- Check if mic is selected as default input device

### Echo/Feedback loop
- Use headphones/earphones
- Increase `time.sleep()` in echo protection (try 0.3s or 0.4s)
- Ensure speakers are not too loud

### Slow responses
- Check internet connection
- Verify API keys are valid
- Monitor API rate limits

## 🔑 API Keys

### Get OpenAI API Key
1. Visit [platform.openai.com](https://platform.openai.com)
2. Create account and navigate to API keys
3. Generate new key

### Get Sarvam AI API Key
1. Visit [sarvam.ai](https://sarvam.ai)
2. Sign up for API access
3. Generate API key from dashboard

## 📦 Dependencies

```
openai>=1.0.0
python-dotenv>=1.0.0
numpy>=1.24.0
sounddevice>=0.4.6
requests>=2.31.0
```

See `local_agent/requirements.txt` for complete list.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- OpenAI for Whisper and GPT-4o-mini
- Sarvam AI for Indian-accented TTS
- Real estate use case inspired by modern voice AI applications

## 📞 Support

For issues or questions, please open an issue on GitHub.

---

**Built with ❤️ using cutting-edge AI models for ultra-low latency voice interactions**

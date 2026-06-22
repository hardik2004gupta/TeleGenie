# 🤖 TeleGenie AI

<p align="center">
  <img src="architecture.png" alt="TeleGenie Architecture" width="100%">
</p>

<h1 align="center">TeleGenie AI</h1>

<p align="center">
  <strong>AI-Powered Telegram Assistant built with Python, Aiogram, and OpenAI APIs</strong>
</p>

<p align="center">
  Multi-Turn Memory • Personality Modes • Image Generation • Translation • Summarization • Quiz Generation
</p>

---

## 🚀 Overview

TeleGenie AI is a production-ready Telegram chatbot that combines OpenAI's language models with Telegram's Bot API to deliver intelligent, context-aware conversations.

The bot supports persistent memory, multiple personalities, AI image generation, document summarization, translation, quizzes, chat export, user analytics, and administrative controls.

---

## ✨ Features

### 💬 Conversational AI
- Multi-turn conversation memory (20-message context window)
- Per-user isolated histories
- Context-aware responses
- Persistent conversation storage

### 🎭 Personality Modes
- Default Assistant
- Teacher
- Coder
- Chef
- Therapist

### 🤖 AI Utilities
- 🎨 AI Image Generation (`/imagine`)
- 🌍 Translation (`/translate`)
- 📝 Text Summarization (`/summarize`)
- ❓ Quiz Generation (`/quiz`)

### 📊 Productivity Tools
- 📤 Export Chat History (`/export`)
- 📈 Usage Statistics (`/stats`)
- 🗑️ Clear Conversation (`/clear`)

### 🛡 Reliability & Safety
- Rate Limiting
- Long Response Splitting
- Exception Handling
- Persistent Storage
- File Size Limits

---

## 🏗️ System Architecture

The complete architecture is shown above in **architecture.png**.

### Architecture Layers

#### Layer 1 — Transport Layer
- Telegram Bot API
- HTTPS Communication
- Long Polling
- Bot Authentication

#### Layer 2 — Aiogram Dispatcher
- Update Routing
- Async Event Loop
- Command Filters
- Message Handlers

#### Layer 3 — Command Handlers
- `/start`
- `/help`
- `/clear`
- `/export`
- `/mode`
- `/imagine`
- `/translate`
- `/summarize`
- `/quiz`
- `/stats`
- `/broadcast`

#### Layer 4 — State Management
- histories
- user_modes
- rate_windows

#### Layer 5 — Persistence Layer
- JSON Storage
- Automatic Saving
- Recovery on Startup

#### Layer 6 — OpenAI Integration
- GPT Chat Completions
- DALL·E Image Generation
- Translation Engine
- Summarization Engine
- Quiz Generation

---

## 📂 Repository Structure

```text
TELEGRAM_BOT_ENHANCED/
│
├── handlers/
├── utils/
├── research/
│   └── echo_bot.py
│
├── .env.example
├── .gitignore
├── architecture.png
├── Dockerfile
├── main.py
├── README.md
└── requirements.txt
```

---

## ⚡ Quick Start

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/TELEGRAM_BOT_ENHANCED.git
cd TELEGRAM_BOT_ENHANCED
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Linux/macOS:

```bash
source venv/bin/activate
```

Windows:

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file:

```env
TELEGRAM_BOT_TOKEN=your_bot_token
OPENAI_API_KEY=your_openai_api_key
ADMIN_IDS=123456789
```

### 5. Run the Bot

```bash
python main.py
```

---

## 📋 Commands

| Command | Description |
|----------|------------|
| `/start` | Start TeleGenie |
| `/help` | Show help menu |
| `/clear` | Clear conversation history |
| `/export` | Export chat history |
| `/stats` | User statistics |
| `/mode` | Change personality |
| `/imagine` | Generate AI image |
| `/translate` | Translate text |
| `/summarize` | Summarize text |
| `/quiz` | Generate quiz |
| `/broadcast` | Admin-only broadcast |

---

## 🎭 Personality Modes

```text
/mode default
/mode teacher
/mode coder
/mode chef
/mode therapist
```

---

## 🔄 Data Flow

```text
User Message
      │
      ▼
Telegram Servers
      │
      ▼
Long Polling (getUpdates)
      │
      ▼
Aiogram Dispatcher
      │
      ▼
Handler Selection
      │
      ▼
Rate Limiter
      │
      ▼
OpenAI Request Builder
      │
      ▼
GPT / DALL·E API
      │
      ▼
Store Response
      │
      ▼
JSON Persistence
      │
      ▼
Telegram Reply
      │
      ▼
User Receives Response
```

---

## 💾 Persistence

Conversation histories are stored locally and automatically saved after each interaction.

```text
data/history.json
```

Benefits:

- Survives restarts
- Maintains conversation memory
- User-specific context retention

---

## 🐳 Docker Deployment

Build Docker image:

```bash
docker build -t telegenie .
```

Run container:

```bash
docker run -d   --name telegenie   --env-file .env   --restart unless-stopped   telegenie
```

---

## ☁️ Deployment Platforms

TeleGenie can run on:

- AWS EC2
- Google Cloud VM
- Azure VM
- Oracle Cloud Free Tier
- DigitalOcean
- Railway
- Render
- Linux VPS

---

## 🛠️ Tech Stack

### Backend
- Python
- Aiogram
- AsyncIO

### AI
- OpenAI GPT Models
- DALL·E

### Storage
- JSON Persistence

### Communication
- Telegram Bot API

### Deployment
- Docker
- Linux Services
- Cloud VPS

---

## 🔮 Future Roadmap

- RAG (Retrieval-Augmented Generation)
- Vector Database Memory
- Voice Conversations
- Function Calling
- Tool Calling
- Multi-Agent Workflows
- Web Search Integration

---

## 👨‍💻 Author

**Hardik Gupta**

AI/ML Engineer • Generative AI Enthusiast • Backend Developer

LinkedIn: www.linkedin.com/in/hardikguptaa

---

## ⭐ Support

If you found this project useful, consider giving it a ⭐ on GitHub and sharing it with others.

---

<p align="center">
Built with ❤️ using Python, Aiogram, Telegram Bot API, and OpenAI.
</p>

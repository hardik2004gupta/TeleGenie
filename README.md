# 🚀 Running the Telegram AI Chatbot

This guide explains how to run the bot locally and deploy it across different platforms.

## 📋 Prerequisites

- Python 3.10+
- Telegram Bot Token from @BotFather
- OpenAI API Key
- Configured `.env` file

Example:

```env
TELEGRAM_BOT_TOKEN=your_bot_token
OPENAI_API_KEY=your_openai_api_key
ADMIN_IDS=123456789
```

## 💻 Running Locally

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Start the Bot

```bash
python main.py
```

The bot uses long polling, so no public URL, SSL certificate, or domain is required.

## 🖥 Platform-Specific Deployment

### Windows

```powershell
python main.py
```

Use Task Scheduler or add a `.bat` file to Startup for auto-launch.

### macOS

```bash
python main.py
```

Run in background:

```bash
nohup python main.py > bot.log 2>&1 &
```

### Linux (Production)

Create:

```bash
sudo nano /etc/systemd/system/telebot.service
```

```ini
[Unit]
Description=Telegram AI Chatbot
After=network.target

[Service]
Type=simple
WorkingDirectory=/path/to/bot
ExecStart=/usr/bin/python3 main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable:

```bash
sudo systemctl daemon-reload
sudo systemctl enable telebot
sudo systemctl start telebot
```

## ☁️ Cloud Deployment

Works on:

- AWS EC2
- Google Cloud VM
- Azure VM
- DigitalOcean
- Railway
- Render
- Oracle Cloud Free Tier

## 📱 Android (Termux)

```bash
pkg update
pkg install python git
pip install -r requirements.txt
python main.py
```

## 🐳 Docker Deployment

```bash
docker build -t telegram-ai-bot .
```

```bash
docker run -d \
  --name telegram-ai-bot \
  --env-file .env \
  --restart unless-stopped \
  telegram-ai-bot
```

## 🛠 Troubleshooting

### Bot Doesn't Respond

Check:

- Telegram token
- OpenAI API key
- Internet connectivity
- Application logs

### Service Logs

```bash
journalctl -u telebot -f
```

## 📈 Recommended Setup

- Linux VPS
- systemd service
- Persistent storage
- Automatic restart policies
- Regular backups

This setup provides reliable 24/7 uptime with minimal maintenance.

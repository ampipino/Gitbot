# SPID3R-OS v1.0: The Ultimate Hacker Terminal

Created by **@spid_3r**, this is an "out of this world" Telegram bot hosting platform that combines a professional hacker aesthetic with deep GitHub integration and real-time resource monitoring.

## 🚀 Features
- **Hacker Terminal UI**: ASCII art banners, monospace system logs, and dynamic progress bars.
- **GitHub Nexus**: Link your GitHub account via Personal Access Token (PAT) to manage repositories directly from Telegram.
- **Repo Management**: List, search, and even **delete** GitHub repositories using interactive buttons.
- **Smart Deployment**: Support for GitHub URLs and ZIP file uploads with auto-detection of entry points (`main.py`, `bot.py`, etc.).
- **Real-time Resource Monitor**: Track CPU and RAM usage for every hosted project.
- **Matrix Log Streamer**: View live deployment logs with a "scrolling" terminal effect.
- **User Isolation**: Securely manage multiple users, each with their own projects and GitHub tokens.

## 🛠️ Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Configure Environment**:
   Create a `.env` file:
   ```
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   ```
3. **Initialize System**:
   ```bash
   python3 database.py
   ```
4. **Launch SPID3R-OS**:
   You need to run three components for the full experience:
   ```bash
   # Terminal 1: The Main Interface
   python3 main.py
   
   # Terminal 2: The Resource Monitor
   python3 monitor.py
   
   # Terminal 3: The GitHub Poller (Optional)
   python3 poller.py
   ```

## 🎮 Commands
- `/start`: Boot the SPID3R-OS terminal and access the main menu.
- All other functions are handled via **interactive buttons** for a seamless terminal experience.

---
**ADMINISTRATOR**: @spid_3r
**SYSTEM**: SPID3R-OS v1.0

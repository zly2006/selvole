"""Configuration management"""

import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(override=True)

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Claude SDK - Agent SDK uses ANTHROPIC_API_KEY from environment
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")

# Workspace
WORKSPACE_ROOT = Path(os.getenv("WORKSPACE_ROOT", "./workspace"))
WORKSPACE_ROOT.mkdir(parents=True, exist_ok=True)

# Android
ANDROID_SDK_DIR = os.getenv("ANDROID_SDK_DIR")

# Validation
MIN_PROMPT_LENGTH = 50
TELEGRAM_MAX_MESSAGE_LENGTH = 4096

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Repository
GITHUB_REPO = "https://github.com/zly2006/zhihu-plus-plus"

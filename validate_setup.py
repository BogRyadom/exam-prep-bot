#!/usr/bin/env python3
"""
Setup validation script: Check environment and dependencies.
Run this before starting the bot to catch configuration issues early.
"""

import os
import sys
import importlib
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv()

def check_python_version():
    """Check Python version >= 3.11."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print(f"❌ Python 3.11+ required (you have {version.major}.{version.minor})")
        return False
    print(f"✅ Python {version.major}.{version.minor} OK")
    return True


def check_dependencies():
    """Check all required packages are installed."""
    required = [
        'telegram',
        'anthropic',
        'supabase',
        'fastapi',
        'uvicorn',
        'dotenv',
        'pydantic'
    ]
    
    all_ok = True
    for package in required:
        try:
            importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - Install with: pip install -r requirements.txt")
            all_ok = False
    
    return all_ok


def check_environment_variables():
    """Check required environment variables."""
    required = {
        'TELEGRAM_BOT_TOKEN': 'Telegram bot token from @BotFather',
        'SUPABASE_URL': 'Database URL from https://supabase.com',
        'SUPABASE_KEY': 'API key from https://supabase.com'
    }
    alternative = {
        'ANTHROPIC_API_KEY': 'API key from https://console.anthropic.com',
        'GROQ_API_KEY': 'API key from Groq (required when not using Anthropic)'
    }
    
    all_ok = True
    for var, description in required.items():
        value = os.getenv(var)
        if value:
            masked = value[:10] + '*' * (len(value) - 15) if len(value) > 15 else '***'
            print(f"✅ {var}: {masked}")
        else:
            print(f"❌ {var} - {description}")
            print(f"   Set in .env file")
            all_ok = False
    
    if not (os.getenv('ANTHROPIC_API_KEY') or os.getenv('GROQ_API_KEY')):
        print("❌ Missing one of: ANTHROPIC_API_KEY or GROQ_API_KEY")
        print("   Set in .env file")
        all_ok = False
    else:
        for var, description in alternative.items():
            value = os.getenv(var)
            if value:
                masked = value[:10] + '*' * (len(value) - 15) if len(value) > 15 else '***'
                print(f"✅ {var}: {masked}")
    
    return all_ok


def check_project_structure():
    """Check project files exist."""
    required_dirs = [
        'bot',
        'bot/handlers',
        'core',
        'db',
        'db/migrations',
        'api'
    ]
    
    required_files = [
        'main.py',
        'start.py',
        'requirements.txt',
        '.env',
        'bot/messages.py',
        'bot/keyboards.py',
        'core/prompts.py',
        'core/ai_client.py',
        'db/client.py',
        'db/models.py',
        'db/migrations/001_init.sql',
        'api/main.py',
        'api/routes.py'
    ]
    
    all_ok = True
    
    for dir_path in required_dirs:
        if Path(dir_path).is_dir():
            print(f"✅ {dir_path}/")
        else:
            print(f"❌ {dir_path}/ - Directory missing")
            all_ok = False
    
    for file_path in required_files:
        if Path(file_path).is_file():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - File missing")
            all_ok = False
    
    return all_ok


def test_imports():
    """Test that main modules can be imported."""
    try:
        print("\nTesting imports...")
        from bot.messages import START_MESSAGE
        print("✅ bot.messages")
        
        from bot.keyboards import get_exam_selection_keyboard
        print("✅ bot.keyboards")
        
        from core.prompts import QUIZ_GENERATION_PROMPT
        print("✅ core.prompts")
        
        from core.ai_client import AIClient
        print("✅ core.ai_client")
        
        from core.quiz_engine import QuizEngine
        print("✅ core.quiz_engine")
        
        from db.client import DatabaseClient
        print("✅ db.client")
        
        from db.models import User
        print("✅ db.models")
        
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False


def main():
    """Run all checks."""
    print("=" * 60)
    print("Exam Prep Bot - Setup Validation")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Project Structure", check_project_structure),
        ("Dependencies", check_dependencies),
        ("Environment Variables", check_environment_variables),
        ("Module Imports", test_imports)
    ]
    
    all_passed = True
    
    for check_name, check_func in checks:
        print(f"\n📋 {check_name}:")
        print("-" * 40)
        try:
            if not check_func():
                all_passed = False
        except Exception as e:
            print(f"❌ Error: {e}")
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ All checks passed! Ready to run the bot.")
        print("\nStart with:")
        print("  python main.py              (Bot only)")
        print("  python start.py             (Bot + API)")
        return 0
    else:
        print("❌ Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  1. pip install -r requirements.txt")
        print("  2. cp .env.example .env && edit .env")
        print("  3. Run database migration in Supabase SQL editor")
        return 1


if __name__ == "__main__":
    sys.exit(main())

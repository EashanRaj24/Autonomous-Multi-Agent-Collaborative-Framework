#!/usr/bin/env python3
"""
Environment setup script for Multi-Agent AI System
Run this script to check your environment and guide you through setup
"""

import os
import sys
import subprocess
import importlib.util


def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True


def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'autogen_core',
        'autogen_agentchat', 
        'autogen_ext',
        'google.generativeai'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'google.generativeai':
                import google.generativeai
            else:
                importlib.import_module(package)
            print(f"✅ {package} is installed")
        except ImportError:
            print(f"❌ {package} is missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    return True


def check_gemini_api_key():
    """Check if Gemini API key is set"""
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY environment variable is not set")
        print("\nTo get your API key:")
        print("1. Visit https://ai.google.dev/")
        print("2. Create a new project or use existing one")
        print("3. Generate an API key")
        print("4. Set the environment variable:")
        print("   Windows: set GEMINI_API_KEY=your_api_key_here")
        print("   Linux/Mac: export GEMINI_API_KEY=your_api_key_here")
        return False
    
    print("✅ GEMINI_API_KEY is set")
    return True


def test_gemini_connection():
    """Test connection to Gemini API"""
    try:
        import google.generativeai as genai
        genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content("Hello, this is a test.")
        print("✅ Gemini API connection successful")
        return True
    except Exception as e:
        print(f"❌ Gemini API connection failed: {e}")
        return False


def main():
    """Main setup check"""
    print("🔧 Multi-Agent AI System Environment Check")
    print("=" * 50)
    
    checks = [
        check_python_version(),
        check_dependencies(),
        check_gemini_api_key(),
    ]
    
    if all(checks):
        print("\n🎉 All checks passed! Testing Gemini connection...")
        if test_gemini_connection():
            print("\n✅ Environment is ready!")
            print("You can now run: python world.py")
        else:
            print("\n❌ Gemini API test failed. Please check your API key.")
    else:
        print("\n❌ Some checks failed. Please fix the issues above.")
        sys.exit(1)


if __name__ == "__main__":
    main()

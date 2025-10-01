"""Quick demo runner for the customer support chatbot."""

import subprocess
import sys
import os

def check_requirements():
    """Check if all requirements are installed."""
    try:
        import streamlit
        import langchain
        import langgraph
        import chromadb
        import sentence_transformers
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists."""
    if os.path.exists(".env"):
        print("✅ .env file found")
        return True
    else:
        print("⚠️  .env file not found")
        print("Please copy .env.example to .env and add your API keys")
        return False

def main():
    """Run the demo."""
    print("🤖 Customer Support Chatbot Demo")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        return
    
    # Check environment file
    env_exists = check_env_file()
    
    print("\n🚀 Starting the Streamlit application...")
    print("The chatbot will be available at: http://localhost:8501")
    print("\nPress Ctrl+C to stop the application")
    
    try:
        # Run streamlit app
        subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py"])
    except KeyboardInterrupt:
        print("\n👋 Demo stopped by user")
    except Exception as e:
        print(f"\n❌ Error running demo: {e}")

if __name__ == "__main__":
    main()

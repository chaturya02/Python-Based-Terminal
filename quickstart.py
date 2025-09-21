#!/usr/bin/env python3
"""
Quick Start Script for Python Terminal on Vercel
Guides users through the complete setup process
"""

import os
import sys
import subprocess
import json
from pathlib import Path

def print_banner():
    """Print welcome banner"""
    print("""
🚀 Python Terminal on Vercel - Quick Start
==========================================

This script will guide you through deploying your Python Terminal
to Vercel with AI features powered by Google Gemini.

""")

def check_system_requirements():
    """Check if system has required tools"""
    print("🔍 Checking system requirements...")
    
    requirements = {
        'python': 'Python 3.7+',
        'git': 'Git version control',
        'node': 'Node.js (for Vercel CLI)',
        'npm': 'NPM package manager'
    }
    
    missing = []
    
    for tool, description in requirements.items():
        try:
            if tool == 'python':
                result = subprocess.run([sys.executable, '--version'], 
                                      capture_output=True, text=True)
            else:
                result = subprocess.run([tool, '--version'], 
                                      capture_output=True, text=True)
            
            if result.returncode == 0:
                version = result.stdout.strip().split('\n')[0]
                print(f"  ✅ {description}: {version}")
            else:
                missing.append((tool, description))
        except FileNotFoundError:
            missing.append((tool, description))
    
    if missing:
        print("\n❌ Missing requirements:")
        for tool, description in missing:
            print(f"  - {description}")
        print("\nPlease install the missing tools and run this script again.")
        return False
    
    print("✅ All system requirements met!")
    return True

def install_vercel_cli():
    """Install or check Vercel CLI"""
    print("\n🔧 Setting up Vercel CLI...")
    
    try:
        result = subprocess.run(['vercel', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Vercel CLI already installed: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("📦 Installing Vercel CLI...")
    try:
        result = subprocess.run(['npm', 'install', '-g', 'vercel'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Vercel CLI installed successfully!")
            return True
        else:
            print(f"❌ Failed to install Vercel CLI: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error installing Vercel CLI: {e}")
        return False

def setup_google_api():
    """Guide user through Google API setup"""
    print("\n🤖 Setting up Google AI integration...")
    
    if os.getenv('GOOGLE_API_KEY'):
        print("✅ GOOGLE_API_KEY found in environment")
        return True
    
    print("""
To enable AI features, you need a Google Gemini API key:

1. Go to: https://makersuite.google.com/app/apikey
2. Create a new API key
3. Copy the key

You can either:
A) Set it now as environment variable
B) Add it later in Vercel dashboard (recommended for security)
""")
    
    choice = input("Do you want to set the API key now? (y/N): ").lower().strip()
    
    if choice == 'y':
        api_key = input("Enter your Google API key: ").strip()
        if api_key:
            os.environ['GOOGLE_API_KEY'] = api_key
            print("✅ API key set for this session")
            print("⚠️  Remember to add it to Vercel environment variables!")
            return True
    
    print("ℹ️  Skipping API key setup. You can add it later in Vercel dashboard.")
    return True

def login_to_vercel():
    """Login to Vercel"""
    print("\n🔐 Logging into Vercel...")
    
    try:
        # Check if already logged in
        result = subprocess.run(['vercel', 'whoami'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            username = result.stdout.strip()
            print(f"✅ Already logged in as: {username}")
            return True
    except:
        pass
    
    print("Please log in to Vercel...")
    try:
        result = subprocess.run(['vercel', 'login'], 
                              input='', text=True)
        if result.returncode == 0:
            print("✅ Successfully logged in to Vercel!")
            return True
        else:
            print("❌ Failed to log in to Vercel")
            return False
    except Exception as e:
        print(f"❌ Error logging in: {e}")
        return False

def deploy_project():
    """Deploy the project to Vercel"""
    print("\n🚀 Deploying to Vercel...")
    
    project_root = Path(__file__).parent
    
    try:
        # First deployment (preview)
        print("Deploying preview version...")
        result = subprocess.run(['vercel'], cwd=project_root, 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Preview deployment successful!")
            
            # Extract URL
            output_lines = result.stdout.strip().split('\n')
            preview_url = None
            for line in output_lines:
                if 'https://' in line and 'vercel.app' in line:
                    preview_url = line.strip()
                    break
            
            if preview_url:
                print(f"🔗 Preview URL: {preview_url}")
                
                # Ask about production deployment
                prod_choice = input("\nDeploy to production? (y/N): ").lower().strip()
                
                if prod_choice == 'y':
                    print("Deploying to production...")
                    result = subprocess.run(['vercel', '--prod'], 
                                          cwd=project_root, 
                                          capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        print("✅ Production deployment successful!")
                        
                        # Extract production URL
                        output_lines = result.stdout.strip().split('\n')
                        for line in output_lines:
                            if 'https://' in line and 'vercel.app' in line:
                                prod_url = line.strip()
                                print(f"🌐 Production URL: {prod_url}")
                                return prod_url
                    else:
                        print(f"❌ Production deployment failed: {result.stderr}")
                
                return preview_url
            
        else:
            print(f"❌ Deployment failed: {result.stderr}")
            return None
            
    except Exception as e:
        print(f"❌ Deployment error: {e}")
        return None

def setup_environment_variables():
    """Guide user through setting up environment variables"""
    print("\n🔧 Setting up environment variables...")
    
    if not os.getenv('GOOGLE_API_KEY'):
        print("""
⚠️  GOOGLE_API_KEY not detected!

To enable AI features, add your Google API key to Vercel:

1. Go to your Vercel dashboard
2. Open your project settings
3. Go to Environment Variables
4. Add: GOOGLE_API_KEY = your_api_key_here
5. Redeploy your project

Without this, the terminal will work but AI features will be disabled.
""")
    else:
        print("✅ Environment variables look good!")

def run_tests(url):
    """Run basic tests on the deployed app"""
    print(f"\n🧪 Testing deployment at {url}...")
    
    try:
        import requests
        
        # Simple health check
        response = requests.get(f"{url}/api/health", timeout=10)
        if response.status_code == 200:
            print("✅ Health check passed")
            
            # Test a simple command
            test_response = requests.post(f"{url}/api/execute", 
                                        json={"command": "echo 'Hello!'", "session_data": {}}, 
                                        timeout=15)
            
            if test_response.status_code == 200:
                print("✅ Command execution test passed")
                print("🎉 Your terminal is working perfectly!")
                return True
            else:
                print("⚠️  Command execution test failed")
        else:
            print("⚠️  Health check failed")
    except ImportError:
        print("ℹ️  Install 'requests' to run tests: pip install requests")
    except Exception as e:
        print(f"⚠️  Test error: {e}")
    
    print("ℹ️  Tests skipped, but you can manually test your terminal!")
    return False

def show_success_message(url):
    """Show final success message with instructions"""
    print(f"""

🎉 SUCCESS! Your Python Terminal is now live on Vercel!

🌐 URL: {url}

📋 What you can do now:
─────────────────────────
✅ Test the terminal in your browser
✅ Try these commands:
   • ls, cd, mkdir, touch, cat
   • ps, top, df, free, uptime
   • echo "hello world"
   • python --version
   • help (see all commands)

🤖 AI Features:
─────────────────
• Type natural language: "list all python files"
• Get command suggestions: "show me disk usage"
• AI explains what commands do

🔧 Next Steps:
─────────────────
1. Set GOOGLE_API_KEY in Vercel dashboard for AI features
2. Customize the terminal by modifying the code
3. Share your terminal with others!

📚 Documentation:
─────────────────
• README-Vercel.md - Complete deployment guide
• test_deployment.py - Run comprehensive tests
• deploy.py - Advanced deployment script

Happy coding! 🚀
""")

def main():
    """Main quick start process"""
    print_banner()
    
    # Step 1: System requirements
    if not check_system_requirements():
        sys.exit(1)
    
    # Step 2: Vercel CLI
    if not install_vercel_cli():
        print("\n❌ Could not set up Vercel CLI. Please install manually:")
        print("   npm install -g vercel")
        sys.exit(1)
    
    # Step 3: Google API setup
    setup_google_api()
    
    # Step 4: Vercel login
    if not login_to_vercel():
        print("\n❌ Could not log in to Vercel. Please try manually:")
        print("   vercel login")
        sys.exit(1)
    
    # Step 5: Deploy
    deployed_url = deploy_project()
    if not deployed_url:
        print("\n❌ Deployment failed. Please check the errors above.")
        sys.exit(1)
    
    # Step 6: Environment variables reminder
    setup_environment_variables()
    
    # Step 7: Test deployment
    run_tests(deployed_url)
    
    # Step 8: Success!
    show_success_message(deployed_url)

if __name__ == '__main__':
    main()
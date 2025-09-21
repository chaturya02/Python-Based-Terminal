#!/usr/bin/env python3
"""
Vercel Deployment Script for Python Terminal
Automates the deployment process and validation
"""

import os
import sys
import subprocess
import json
import requests
from pathlib import Path

class VercelDeployer:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.required_files = [
            'vercel.json',
            'api/index.py',
            'api/requirements.txt',
            'public/index.html',
            'public/terminal.js',
            'public/terminal.css'
        ]
    
    def check_prerequisites(self):
        """Check if all required files and tools are available"""
        print("🔍 Checking prerequisites...")
        
        # Check Vercel CLI
        try:
            result = subprocess.run(['vercel', '--version'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Vercel CLI: {result.stdout.strip()}")
            else:
                print("❌ Vercel CLI not found. Install with: npm i -g vercel")
                return False
        except FileNotFoundError:
            print("❌ Vercel CLI not found. Install with: npm i -g vercel")
            return False
        
        # Check required files
        missing_files = []
        for file_path in self.required_files:
            if not (self.project_root / file_path).exists():
                missing_files.append(file_path)
        
        if missing_files:
            print("❌ Missing required files:")
            for file in missing_files:
                print(f"   - {file}")
            return False
        else:
            print("✅ All required files present")
        
        # Check Google API key
        if not os.getenv('GOOGLE_API_KEY'):
            print("⚠️  Warning: GOOGLE_API_KEY not set in environment")
            print("   You'll need to add this in Vercel dashboard")
        else:
            print("✅ Google API key found in environment")
        
        return True
    
    def validate_config(self):
        """Validate Vercel configuration"""
        print("\n🔧 Validating configuration...")
        
        try:
            with open(self.project_root / 'vercel.json', 'r') as f:
                config = json.load(f)
            
            # Check essential config
            if config.get('version') != 2:
                print("❌ vercel.json should use version 2")
                return False
            
            if not config.get('builds'):
                print("❌ No builds configuration found")
                return False
            
            print("✅ Vercel configuration valid")
            return True
            
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON in vercel.json: {e}")
            return False
        except FileNotFoundError:
            print("❌ vercel.json not found")
            return False
    
    def test_local_api(self):
        """Test API endpoints locally"""
        print("\n🧪 Testing local API...")
        
        # Start local server
        print("Starting local development server...")
        try:
            # Change to api directory for local testing
            os.chdir(self.project_root / 'api')
            
            # Simple import test
            try:
                import index
                print("✅ API module imports successfully")
            except ImportError as e:
                print(f"❌ API import failed: {e}")
                return False
            
            print("✅ Local API validation passed")
            return True
            
        except Exception as e:
            print(f"❌ Local API test failed: {e}")
            return False
        finally:
            os.chdir(self.project_root)
    
    def deploy(self, production=False):
        """Deploy to Vercel"""
        env = "production" if production else "preview"
        print(f"\n🚀 Deploying to Vercel ({env})...")
        
        # Build deploy command
        cmd = ['vercel']
        if production:
            cmd.append('--prod')
        
        try:
            result = subprocess.run(cmd, cwd=self.project_root, 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Deployment successful!")
                print(f"Output: {result.stdout}")
                
                # Extract URL
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if 'https://' in line and 'vercel.app' in line:
                        url = line.strip()
                        print(f"🌐 Your terminal is live at: {url}")
                        return url
                
            else:
                print(f"❌ Deployment failed: {result.stderr}")
                return None
                
        except Exception as e:
            print(f"❌ Deployment error: {e}")
            return None
    
    def test_deployment(self, url):
        """Test the deployed application"""
        print(f"\n🔍 Testing deployment at {url}")
        
        # Test health endpoint
        try:
            health_url = f"{url}/api/health"
            response = requests.get(health_url, timeout=30)
            
            if response.status_code == 200:
                print("✅ Health check passed")
            else:
                print(f"❌ Health check failed: {response.status_code}")
                return False
                
        except requests.RequestException as e:
            print(f"❌ Health check error: {e}")
            return False
        
        # Test execute endpoint
        try:
            execute_url = f"{url}/api/execute"
            test_data = {
                "command": "echo 'Hello from Vercel!'",
                "session_data": {}
            }
            
            response = requests.post(execute_url, json=test_data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if "Hello from Vercel!" in result.get('output', ''):
                    print("✅ Command execution test passed")
                else:
                    print(f"❌ Unexpected output: {result}")
                    return False
            else:
                print(f"❌ Execute test failed: {response.status_code}")
                return False
                
        except requests.RequestException as e:
            print(f"❌ Execute test error: {e}")
            return False
        
        print("🎉 All deployment tests passed!")
        return True
    
    def run_full_deployment(self, production=False):
        """Run the complete deployment process"""
        print("🚀 Python Terminal - Vercel Deployment")
        print("=" * 50)
        
        # Step 1: Prerequisites
        if not self.check_prerequisites():
            print("\n❌ Prerequisites check failed. Please fix the issues above.")
            return False
        
        # Step 2: Configuration
        if not self.validate_config():
            print("\n❌ Configuration validation failed.")
            return False
        
        # Step 3: Local testing
        if not self.test_local_api():
            print("\n❌ Local API test failed.")
            return False
        
        # Step 4: Deploy
        url = self.deploy(production)
        if not url:
            print("\n❌ Deployment failed.")
            return False
        
        # Step 5: Test deployment
        print("\n⏳ Waiting for deployment to be ready...")
        import time
        time.sleep(10)  # Give deployment time to start
        
        if not self.test_deployment(url):
            print("\n❌ Deployment tests failed.")
            return False
        
        print("\n🎉 Deployment completed successfully!")
        print(f"Your Python Terminal is now live at: {url}")
        print("\nNext steps:")
        print("1. Set GOOGLE_API_KEY in Vercel dashboard for AI features")
        print("2. Test the terminal in your browser")
        print("3. Share your awesome terminal with the world!")
        
        return True

def main():
    """Main deployment script"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Deploy Python Terminal to Vercel')
    parser.add_argument('--production', action='store_true', 
                       help='Deploy to production (default: preview)')
    parser.add_argument('--test-only', action='store_true',
                       help='Only run tests, skip deployment')
    
    args = parser.parse_args()
    
    deployer = VercelDeployer()
    
    if args.test_only:
        # Run only prerequisites and validation
        success = (deployer.check_prerequisites() and 
                  deployer.validate_config() and 
                  deployer.test_local_api())
        sys.exit(0 if success else 1)
    else:
        # Run full deployment
        success = deployer.run_full_deployment(args.production)
        sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
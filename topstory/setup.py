#!/usr/bin/env python
"""
Setup script for Top Story Django application
"""

import os
import sys
import subprocess
import django
from django.core.management import execute_from_command_line

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def setup_django():
    """Setup Django environment"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'topstory.settings')
    django.setup()

def main():
    """Main setup function"""
    print("🚀 Setting up Top Story Django Application")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('manage.py'):
        print("❌ Error: manage.py not found. Please run this script from the topstory directory.")
        sys.exit(1)
    
    # Install requirements
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        print("❌ Failed to install dependencies. Please check your Python environment.")
        sys.exit(1)
    
    # Setup Django
    setup_django()
    
    # Make migrations
    if not run_command("python manage.py makemigrations", "Creating database migrations"):
        print("❌ Failed to create migrations.")
        sys.exit(1)
    
    # Run migrations
    if not run_command("python manage.py migrate", "Running database migrations"):
        print("❌ Failed to run migrations. Please check your database configuration.")
        sys.exit(1)
    
    # Load initial data
    if not run_command("python manage.py loaddata newsapp/fixtures/initial_data.json", "Loading initial data"):
        print("⚠️  Warning: Failed to load initial data. You can load it manually later.")
    
    print("\n🎉 Setup completed successfully!")
    print("\nNext steps:")
    print("1. Create a superuser: python manage.py createsuperuser")
    print("2. Start the development server: python manage.py runserver")
    print("3. Access the application at: http://127.0.0.1:8000/")
    print("4. Access the admin interface at: http://127.0.0.1:8000/admin/")
    print("5. Fetch initial news: python manage.py fetch_news")
    
    print("\n📚 For more information, see README.md")

if __name__ == "__main__":
    main()

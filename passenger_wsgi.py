import os
import sys

# cPanel configuration to find your app
sys.path.insert(0, os.path.dirname(__file__))

# Import the FastAPI application
# Ensure 'app.main' matches your project structure (app/main.py)
from app.main import app as application

import os
import sys

# Ensure backend directory is in sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

# Re-export app so 'main:app' or 'backend.app.main:app' works seamlessly
from app.main import app

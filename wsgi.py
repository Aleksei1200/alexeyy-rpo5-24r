import sys
import os

# Add your project directory to the path
project_home = '/home/yourusername/qaznews'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

os.chdir(project_home)

from app import app, init_db

# Initialize DB on first load
with app.app_context():
    init_db()

application = app

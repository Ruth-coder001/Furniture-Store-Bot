from dotenv import load_dotenv
import os

load_dotenv(override=True)

TOKEN = os.getenv('API_TOKEN')
ADMIN_ID = int(os.getenv("ID_ADMIN"))
DATABASE_URL = "sqlite+aiosqlite:///./database.db"
MANAGER_USERNAME = os.getenv('MANAGER_USERNAME', 'admin_username').strip().lstrip('@')

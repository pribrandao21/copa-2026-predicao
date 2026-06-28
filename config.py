import os

from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY_COPA")
DB_USER = os.getenv("USER_DB")
DB_PASSWORD = os.getenv("DB_SENHA")
DB_DSN = os.getenv("DB_DSN", "localhost:1521/xe")

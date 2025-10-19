# config.py
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('TOKEN', 'YOUR_BOT_TOKEN_HERE')

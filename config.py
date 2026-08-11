import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

basedir = Path(__file__).parent.absolute()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'shopnova-secret-key-change-this-later'
    
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://root:root%40123@localhost/shopnova_db'
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Product image uploads
    UPLOAD_FOLDER = os.path.join(basedir, 'app', 'static', 'uploads', 'products')
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
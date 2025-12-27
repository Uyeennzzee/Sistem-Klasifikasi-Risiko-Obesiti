import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'obesdb'),
    'port': int(os.getenv('DB_PORT', 3306))
}

TABLE_USERS = "tableuser"
TABLE_EVENT = "tableevent"
TABLE_RESULT = "tableresult"

COL_USERNAME = "username"
COL_EMAIL = "emel"
COL_PASSWORD = "password"
COL_PREDICTION_ID = "prediction_id"
COL_KEPUTUSAN = "keputusan_klasifikasi"

MODEL_PATH = "risk_prediction_model.pkl"
FEATURE_SCALER_PATH = "scaler.pkl"

SECRET_KEY = os.getenv('SECRET_KEY', 'rahasia-sangat-aman-12345-upnm')
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
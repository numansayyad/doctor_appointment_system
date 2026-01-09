import os

class Config:
    # Secret key for sessions & flash messages
    SECRET_KEY = os.environ.get("SECRET_KEY") or "supersecretkey"

    # MongoDB connection (change if using Mongo Atlas)
    MONGO_URI = os.environ.get("MONGO_URI") or "mongodb://localhost:27017/doctor appointment"

    # Common settings
    DEBUG = False
    SESSION_COOKIE_NAME = "doctor_appointment"

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
 DEBUG=False



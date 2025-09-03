from datetime import timedelta



import app


class Config:
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:prajwal@localhost/invoice'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Additional database configuration
    # SQLALCHEMY_ECHO = True  # Log SQL queries (set to False in production)
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,
        'pool_timeout': 30,
        'pool_recycle': 1800,  # Recycle connections after 30 minutes
    }


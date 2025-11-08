"""Database configuration management"""
import os


class Config:
    """Configuration manager for database settings"""

    def __init__(self):
        self.host = os.getenv('DB_HOST', 'localhost')
        self.port = os.getenv('DB_PORT', '3306')
        self.database = os.getenv('DB_NAME', 'testdb')
        self.username = os.getenv('DB_USER', 'root')
        self.password = os.getenv('DB_PASSWORD', '')

    def get_connection_string(self) -> str:
        """Generate MySQL connection string"""
        return f"mysql+pymysql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"

    def validate(self) -> bool:
        """Validate required configuration"""
        if not self.database or not self.username:
            return False
        return True
